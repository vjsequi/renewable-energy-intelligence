"""Closure evidence for a bounded set of intake epochs, including retired ones."""

from datetime import datetime
from threading import RLock
from typing import NamedTuple

from services.calendar import GRACE, utc


class Attempt(NamedTuple):
    sequence: int
    site: str | None
    end: datetime
    received: datetime | None
    attempt_id: str
    submission: str | None = None


class Progress:
    """Use one monitor per bounded interval. Register the full eligible epoch set first.

    A cumulative close includes resolved attempts in local sequence order.
    A missing receipt instant means an unresolved publish. A resolved refusal
    has a receipt instant and no site. Only a published attempt needs a match
    on the independent change stream.
    """

    def __init__(self, epochs):
        self.epochs = frozenset(epochs)
        self._closed = {}
        self._confirmed = {}
        self._required = {}
        self._identities = {}
        self._observed = {}
        self._conflict = False
        self._lock = RLock()

    def observe(self, attempt_id, site, end, received):
        with self._lock:
            key = (site, utc(end), utc(received))
            if not attempt_id or not site or self._observed.setdefault(attempt_id, key) != key:
                self._conflict = True

    def close(self, epoch, through, attempts, last_sequence):
        if epoch not in self.epochs:
            raise PermissionError
        through = utc(through)
        with self._lock:
            previous = self._closed.get(epoch)
            if previous and previous[0] > through:
                return
            # Mark a bad closure uncertain without erasing any proven attempts.
            self._closed[epoch] = (through, False)
            rows = [Attempt(*a) for a in attempts]
            # Even an incomplete close attests that these sequence positions exist.
            # A later heartbeat must resolve them, never skip or substitute them.
            self._required[epoch] = max(
                self._required.get(epoch, 0),
                last_sequence,
                max((a.sequence for a in rows), default=0),
            )
            for a in rows:
                if not a.attempt_id or a.sequence < 1:
                    return
                key = (epoch, a.sequence)
                if self._identities.setdefault(key, a.attempt_id) != a.attempt_id:
                    return
            if (
                last_sequence != self._required[epoch]
                or len(rows) != last_sequence
                or len({a.attempt_id for a in rows}) != len(rows)
            ):
                return
            # One uncertain handoff must not hide a different confirmed receipt.
            resolved = {}
            for n, a in enumerate(rows, 1):
                if a.sequence != n:
                    return
                if a.received is not None:
                    if utc(a.received) > through:
                        return
                    resolved[n] = a._replace(end=utc(a.end), received=utc(a.received))
            if any(resolved.get(n) != a for n, a in self._confirmed.get(epoch, {}).items()):
                return
            self._confirmed[epoch] = resolved
            self._closed[epoch] = (through, len(resolved) == last_sequence)

    def reconciled(self, end):
        deadline = utc(end) + GRACE
        with self._lock:
            declared = {}
            disputed = self._conflict
            seen = set()
            for group in self._confirmed.values():
                for attempt in group.values():
                    if attempt.attempt_id in seen:
                        disputed = True
                    seen.add(attempt.attempt_id)
                    if attempt.site:
                        declared[attempt.attempt_id] = (attempt.site, attempt.end, attempt.received)
            return bool(
                self.epochs
                and self.epochs == self._closed.keys()
                and not disputed
                and all(ok and through >= deadline for through, ok in self._closed.values())
                and declared == self._observed
            )

    def status(self, site, end, now):
        end, now = utc(end), utc(now)
        with self._lock:
            if self.receipts(site, end, now):
                return "Processing"
            if now < end + GRACE:
                return "Awaiting report"
            return "Unavailable" if self.reconciled(end) else "Delayed"

    def confirmed(self):
        with self._lock:
            return tuple(
                row for group in self._confirmed.values() for row in group.values() if row.site
            )

    def receipts(self, site, end, now):
        """Return confirmed attempts from either independent path, even before closure."""
        end, now = utc(end), utc(now)
        with self._lock:
            ids = {
                key
                for key, (s, t, at) in self._observed.items()
                if s == site and t == end and at <= now
            }
            ids.update(
                row.attempt_id
                for row in self.confirmed()
                if row.site == site and row.end == end and row.received <= now
            )
            return frozenset(ids)


class Closure(NamedTuple):
    epoch: str
    through: datetime
    attempts: tuple[Attempt, ...]
    last_sequence: int


class IntakeWindow:
    """One registered site/interval lane, with no synchronous store on the intake path.

    A close stops further admission in this lane. In-flight handoffs can finish.
    Later reports must be routed to another lane by the trusted transport.
    """

    def __init__(self, epoch, site, end, clock):
        self.epoch, self.site, self.end, self.clock = epoch, site, utc(end), clock
        self._lock = RLock()
        self._entered = {}
        self._attempts = {}
        self._sealed = False

    def begin(self, attempt):
        with self._lock:
            if self._sealed:
                return None
            at = utc(self.clock())
            self._entered[attempt] = at
            self._attempts[attempt] = Attempt(
                len(self._attempts) + 1, self.site, self.end, None, attempt
            )
            return at

    def permits(self, kind, site, payload):
        return kind == "generation" and site == self.site and utc(payload["end"]) == self.end

    def resolve(self, attempt, *, published, submission=None):
        with self._lock:
            self._attempts[attempt] = self._attempts[attempt]._replace(
                site=self.site if published else None,
                received=self._entered.pop(attempt),
                submission=submission,
            )

    def close(self):
        with self._lock:
            self._sealed = True
            return Closure(
                self.epoch, utc(self.clock()), tuple(self._attempts.values()), len(self._attempts)
            )
