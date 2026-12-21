"""In-process refresh queue for a bounded simulation. All comparisons use UTC."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from threading import Lock

from services.calendar import MADRID, utc


def next_check(now, *deadlines):
    return min([now + timedelta(seconds=15), *(d for d in deadlines if d is not None)])


def weather_expiry(measured):
    return utc(measured) + timedelta(minutes=15, microseconds=1)


def midnight(now):
    tomorrow = utc(now).astimezone(MADRID).date() + timedelta(days=1)
    return utc(datetime.combine(tomorrow, time(), MADRID))


@dataclass(frozen=True)
class Batch:
    scope: str
    generation: int
    events: frozenset[str]
    at: datetime


class Schedule:
    """Group notices for at most five seconds, or less at an earlier deadline.

    A worker takes one due scope at a time. Only its current lease can consume
    the batch and replace the old timer. A retry or stale completion cannot
    erase newer work. The bounded exercise retains completed event identities.
    """

    def __init__(self):
        self._lock = Lock()
        self._seen = set()
        self._events = {}
        self._due = {}
        self._leases = {}
        self._serial = 0

    def notify(self, scope, identity, now, *, deadline=None):
        at = utc(now) + timedelta(seconds=5)
        if deadline is not None:
            at = min(at, utc(deadline))
        with self._lock:
            key = scope, identity
            if key in self._seen:
                return
            self._seen.add(key)
            self._events.setdefault(scope, set()).add(identity)
            self._due[scope] = min(at, self._due.get(scope, at))
            self._leases.pop(scope, None)

    def next_due(self):
        with self._lock:
            return min(self._due.values(), default=None)

    def claim(self, now):
        now = utc(now)
        with self._lock:
            scope = min(
                (s for s in self._due if s not in self._leases), key=self._due.get, default=None
            )
            if scope is None or self._due[scope] > now:
                return None
            self._serial += 1
            batch = Batch(scope, self._serial, frozenset(self._events.get(scope, ())), now)
            self._leases[scope] = batch
            return batch

    def complete(self, batch, next_at):
        at = utc(next_at) if next_at is not None else None
        with self._lock:
            if self._leases.get(batch.scope) != batch:
                return False
            if at is not None and at <= batch.at:
                raise ValueError("next deadline must advance")
            del self._leases[batch.scope]
            self._events.pop(batch.scope, None)
            del self._due[batch.scope]
            if at is not None:
                self._due[batch.scope] = at
            return True

    def retry(self, batch):
        with self._lock:
            if self._leases.get(batch.scope) == batch:
                del self._leases[batch.scope]


def cutoff(day):
    return utc(datetime.combine(day, time(16), MADRID))


class Cutoffs:
    """One local 16:00 obligation per date. A retry retains the original cutoff."""

    def __init__(self):
        self._lock = Lock()
        self._completed = set()

    def due(self, now):
        now = utc(now)
        day = now.astimezone(MADRID).date()
        with self._lock:
            if day not in self._completed and now >= cutoff(day):
                return cutoff(day)
        return None

    def complete(self, day, at):
        with self._lock:
            if utc(at) != cutoff(day) or day in self._completed:
                return False
            self._completed.add(day)
            return True
