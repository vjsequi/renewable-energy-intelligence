"""Deterministic replay oracle for the isolated transport."""

from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from typing import NamedTuple

from services.calendar import aligned, utc
from services.config.sites import SITES


class Reading(NamedTuple):
    site: str
    end: datetime
    submission: str
    received: datetime
    schema: int
    power: Decimal

    @property
    def mw(self):
        if self.schema not in (1, 2):
            raise ValueError("missing decoder")
        return self.power if self.schema == 1 else self.power / 1000


class Result(NamedTuple):
    values: dict
    duplicates: int
    rejections: list
    delayed: set


def winners(rows):
    by_id = defaultdict(list)
    rejected = []
    delayed = set()
    retries = 0
    slots = defaultdict(list)
    for row in set(rows):
        by_id[row.site, row.submission].append(row)
    for group in by_id.values():
        group.sort(key=lambda r: r.received)
        first = group[0]
        if any(other.received == first.received and other != first for other in group):
            delayed.update((r.site, r.end) for r in group)
            rejected.extend((r, "identity conflict") for r in group)
            continue
        for other in group[1:]:
            if other._replace(received=first.received) == first:
                retries += 1
            else:
                rejected.append((other, "changed submission"))
        key = first.site, utc(first.end)
        if (
            first.site not in SITES
            or not aligned(key[1])
            or not first.power.is_finite()
            or not (0 <= first.mw <= SITES[first.site]["rating_mw"])
        ):
            rejected.append((first, "invalid reading"))
        else:
            slots[key].append(first)
    values = {}
    for key, group in slots.items():
        last = max(r.received for r in group)
        latest = [r for r in group if r.received == last]
        if len({r.mw for r in latest}) > 1:
            delayed.add(key)
            continue
        if key not in delayed:
            values[key] = min(latest, key=lambda r: r.submission)
    return Result(values, retries, rejected, delayed)
