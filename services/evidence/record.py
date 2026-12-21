"""Restricted, in-memory technical audit for the local exercise."""

from copy import deepcopy
from datetime import timedelta

FIELDS = frozenset(
    [
        "action",
        "decision",
        "policy",
        "revision",
        "principal",
        "scope",
        "attempt",
        "authorization",
        "kind",
        "status",
        "at",
        "reason",
        "reviewer",
        "subject",
        "reference",
        "release",
        "previous",
        "author",
        "since",
        "until",
        "impact",
        "owner_approval",
    ]
)


class Ledger:
    def __init__(self, clock):
        self.clock = clock
        self._events = []

    def append(self, event):
        if not event.get("action") or not set(event) <= FIELDS:
            raise ValueError("unsupported audit fields")
        self._events.append(deepcopy(event) | {"at": self.clock()})

    def recent(self):
        cutoff = self.clock() - timedelta(days=30)
        self._events = [r for r in self._events if r["at"] > cutoff]
        return deepcopy(self._events)
