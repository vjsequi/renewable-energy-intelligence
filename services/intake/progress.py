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
            known = self._confirmed.get(epoch, ())
            if (
                last_sequence != self._required[epoch]
                or len(rows) != last_sequence
                or len(rows) < len(known)
                or len({a.attempt_id for a in rows}) != len(rows)
            ):
                return
            normalized = []
            for n, a in enumerate(rows, 1):
                if a.sequence != n or a.received is None or utc(a.received) > through:
                    return
                normalized.append(a._replace(end=utc(a.end), received=utc(a.received)))
            if tuple(normalized[: len(known)]) != known:
                return
            self._confirmed[epoch] = tuple(normalized)
            self._closed[epoch] = (through, True)

    def status(self, site, end, now):
        end, now = utc(end), utc(now)
        deadline = end + GRACE
        with self._lock:
            declared = {}
            disputed = self._conflict
            seen = set()
            for group in self._confirmed.values():
                for attempt in group:
                    if attempt.attempt_id in seen:
                        disputed = True
                    seen.add(attempt.attempt_id)
                    if attempt.site:
                        declared[attempt.attempt_id] = (attempt.site, attempt.end, attempt.received)
            # Known receipt is stronger evidence than an unrelated incomplete epoch.
            if any(
                s == site and t == end and received <= now
                for source in (declared, self._observed)
                for s, t, received in source.values()
            ):
                return "Processing"
            if now < deadline:
                return "Awaiting report"
            if (
                not self.epochs
                or self.epochs != self._closed.keys()
                or disputed
                or not all(ok and through >= deadline for through, ok in self._closed.values())
                or declared != self._observed
            ):
                return "Delayed"
            return "Unavailable"
