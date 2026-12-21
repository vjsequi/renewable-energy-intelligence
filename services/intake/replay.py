"""Eligibility filter for isolated, complete replay batches. Has no publication capability."""

from calendar import monthrange
from dataclasses import dataclass
from datetime import datetime

from services.calendar import utc
from services.intake.accept import SCHEMAS, Receipt
from services.intake.delivery import index_batch


@dataclass(frozen=True)
class Recovery:
    receipts: tuple[Receipt, ...]
    withheld: dict[str, str]


def _expires(at: datetime) -> datetime:
    # Thirteen calendar months at the original UTC clock, clamped to month end.
    year, month = divmod(at.month - 1 + 13, 12)
    year += at.year
    month += 1
    return at.replace(year=year, month=month, day=min(at.day, monthrange(year, month)[1]))


DECODERS = frozenset((kind, major) for kind, versions in SCHEMAS.items() for major in versions)


def restore(messages, now, source_limits: dict[str, datetime], *, decoders=DECODERS) -> Recovery:
    """Supply the complete original attempt history and current trusted source limits.

    The caller must establish membership independently before using the result.
    An isolated worker can supply its installed decoder set. Retiring a live
    input version never removes it from the historical replay requirements.
    Sorting here only orders the evidence. It never picks a winner for tied times.
    """
    now = utc(now)
    indexed = index_batch(messages)
    limits = {}
    unverified = set()
    for r in indexed.values():
        key = (r.producer, r.submission)
        expires = _expires(r.at)
        if r.id in source_limits:
            expires = min(expires, utc(source_limits[r.id]))
        elif r.kind != "generation":
            unverified.add(key)
        limits[key] = min(limits.get(key, expires), expires)

    allowed = []
    withheld = {}
    for r in sorted(indexed.values(), key=lambda row: row.at):
        key = (r.producer, r.submission)
        if key in unverified:
            withheld[r.id] = "rights unverified"
        elif now >= limits[key]:
            withheld[r.id] = "expired"
        elif r.at > now:
            withheld[r.id] = "future receipt"
        elif (r.kind, r.schema) not in decoders:
            raise ValueError("missing historical decoder")
        else:
            allowed.append(r)
    return Recovery(tuple(allowed), withheld)
