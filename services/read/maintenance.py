"""Site-scoped schedule revisions. All intervals are half-open in UTC."""

from dataclasses import dataclass, replace
from datetime import datetime
from math import isfinite

from astral import Observer
from astral.sun import elevation

from services.calendar import STEP, aligned, utc
from services.config.sites import SITES
from services.read.solar import assess


def elevation_at(site, end, calculate=elevation):
    end = utc(end)
    if not aligned(end):
        raise ValueError("invalid interval")
    return calculate(Observer(*SITES[site]["location"]), end - STEP / 2, with_refraction=False)


def eligibility(angle, expected, minimum):
    if angle is None or not isfinite(angle):
        return "unknown_daylight"
    if angle <= 0:
        return "night"
    if expected is None:
        return "invalid"
    return "low_light" if expected < minimum else None


@dataclass(frozen=True)
class Window:
    identity: str
    site: str
    start: datetime
    end: datetime
    known: datetime
    revision: int
    cancelled: bool = False

    def __post_init__(self):
        for key in ("start", "end", "known"):
            object.__setattr__(self, key, utc(getattr(self, key)))
        if (
            not self.identity
            or self.site not in SITES
            or self.start >= self.end
            or type(self.revision) is not int
            or self.revision < 1
            or type(self.cancelled) is not bool
        ):
            raise ValueError("invalid maintenance record")


class Schedule:
    def __init__(self, windows=()):
        records = {}
        for w in windows:
            if records.setdefault((w.site, w.identity, w.revision), w) != w:
                raise ValueError("conflicting schedule revisions")
        self.records = tuple(records[k] for k in sorted(records))

    def current(self, sites, at=None):
        active = {}
        for w in self.records:
            if w.site in sites and (at is None or w.known <= utc(at)):
                active[w.site, w.identity] = w
        return tuple(w for w in active.values() if not w.cancelled)

    def deadline(self, sites, now):
        now = utc(now)
        times = [w.known for w in self.records if w.site in sites and w.known > now]
        times.extend(t for w in self.current(sites, now) for t in (w.start, w.end) if t > now)
        return min(times, default=None)

    def overlaps(self, site, end, at=None):
        end = utc(end)
        return any(w.start < end and w.end > end - STEP for w in self.current((site,), at))

    def next_eligible(self, site, now):
        now = utc(now)
        floor = now.replace(minute=now.minute // 5 * 5, second=0, microsecond=0)
        end = floor + STEP
        for w in sorted(self.current((site,), now), key=lambda w: w.start):
            if w.start < end and w.end > end - STEP:
                end = floor + ((w.end - floor - STEP.resolution) // STEP + 2) * STEP
        return end

    def evaluate(self, site, slots, now, *, interruptions=()):
        now = utc(now)
        windows = self.current((site,), now)

        def slot(s):
            if not self.overlaps(site, s.end, now):
                return s
            reasons = tuple(dict.fromkeys(("maintenance", *s.reasons)))
            return replace(s, reasons=reasons)

        timers = [(w.start, ("maintenance",)) for w in windows if w.start <= now]
        timers.extend((utc(t), r) for t, r in interruptions if utc(t) <= now)
        result = assess([slot(s) for s in slots if utc(s.end) <= now], interruptions=timers)
        for w in result.warnings:
            if "maintenance" in w["reasons"]:
                w["next_assessment_at"] = (
                    self.next_eligible(site, now) if "outdated" not in w["reasons"] else None
                )
                w["next_action"] = (
                    "Automatically reassess on the first eligible report after maintenance"
                )
        return result
