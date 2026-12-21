"""One-way publication of the pilot's as-of forecasts and measured slot revisions."""

import itertools
import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from decimal import Decimal as D
from functools import lru_cache
from threading import RLock

from collectors.forecasts import Assembly, choose
from collectors.provenance import Origin
from services.calendar import STEP, day_ends, utc
from services.config.sites import SITES
from services.evidence.integrity import Notices
from services.read.maintenance import Schedule, elevation_at
from services.read.versions import version
from services.read.windows import WindBook
from services.summary.deadlines import cutoff

DAY = timedelta(days=1)
HOUR = timedelta(hours=1)
CASES = ("central", "lower", "higher")


def clock(target):
    return cutoff(target - DAY)


@lru_cache(maxsize=400)
def hours(target):
    return tuple(utc(t) - STEP for i, t in enumerate(day_ends(target)) if i % 12 == 0)


def active(site, t):
    cfg = SITES[site]
    return utc(cfg["since"]) <= t and (not cfg["until"] or t < utc(cfg["until"]))


def membership(site, day):
    return tuple(
        t + STEP * i for t in hours(day) for i in range(1, 13) if active(site, t + STEP * (i - 1))
    )


@dataclass(frozen=True)
class Factor:
    site: str
    start: datetime
    known: datetime
    value: D

    def __post_init__(self):
        if SITES[self.site]["tech"] != "solar" or not 0 < self.value <= 1:
            raise ValueError("invalid performance factor")
        for field in ("start", "known"):
            object.__setattr__(self, field, utc(getattr(self, field)))


@lru_cache(maxsize=32768)
def daylight(site, h):
    return any(elevation_at(site, h + STEP * i) > 0 for i in range(1, 13))


def project(site, h, value, at, plan=None, changes=()):
    """MWh by input case. Integrate the union of outages once per active segment."""
    if value is None:
        return None
    h, at = utc(h), utc(at)
    cfg = SITES[site]
    solar = cfg["tech"] == "solar"
    mw = D(cfg["rating_mw"])
    v = D(str(value))
    if not v.is_finite() or v < 0:
        raise ValueError("invalid hourly mean")
    start = max(utc(cfg["since"]), h)
    end = min(utc(cfg["until"]), h + HOUR) if cfg["until"] else h + HOUR
    if end <= start:
        return None
    factors = sorted(
        (f for f in changes if f.site == site and f.known <= at), key=lambda f: (f.start, f.known)
    )
    windows = plan.current((site,), at) if plan else ()
    edges = {start, end}
    for w in windows:
        edges.update(t for t in (w.start, w.end) if start < t < end)
    edges.update(f.start for f in factors if start < f.start < end)
    edges = sorted(edges)
    result = [D(0)] * 3
    for a, b in itertools.pairwise(edges):
        if any(w.start <= a < w.end for w in windows):
            continue
        duration = D(str((b - a).total_seconds())) / 3600
        if solar:
            factor = next(
                (f.value for f in reversed(factors) if f.start <= a), cfg["performance_factor"]
            )
            if factor is None:
                return None
            base = v * D(factor) / 1000 if daylight(site, h) else D(0)
            fractions = [min(1, base * k) for k in (1, D(".8"), D("1.2"))]
        else:

            def curve(speed):
                if speed < 3 or speed >= 25:
                    return D(0)
                return min(1, (speed**3 - 27) / 1701)

            fractions = [curve(v * k) for k in (1, D(".9"), D("1.1"))]
        for i, fraction in enumerate(fractions):
            result[i] += mw * fraction * duration
    return tuple(result)


class Archive:
    """Trusted single writer. Inputs are local, retained independently of the read cache."""

    def __init__(self, db, *, notices=None, plan=None, changes=(), audit=None):
        self.db = db
        self.lock = RLock()
        self.origin = Origin("REI simulation", "forecast.invalid", "fixture-v1")
        self.model = "Iberia synthetic v1"
        self.plan = plan or Schedule()
        self.changes = tuple(changes)
        self.audit = audit or (lambda event: None)
        self.notices = notices or Notices(self.audit)
        self.runs = defaultdict(dict)
        self.manifests = {}
        self.frozen = {}
        self.created = {}
        self.actuals = defaultdict(list)
        self.keys = defaultdict(set)
        self.epoch = defaultdict(int)
        self._published = set()
        self._restore()

    def _restore(self):
        """Reopen trusted local evidence. Never hydrate current weather from historical runs."""
        for day, due, raw in self.db.execute("select * from raw.cutoff_manifests").fetchall():
            manifest = json.loads(raw)
            if set(manifest) != set(SITES) or utc(due) != clock(day):
                raise ValueError("invalid cutoff")
            for site, item in manifest.items():
                if (
                    item["site"] != site
                    or version(("outlook", day), {k: v for k, v in item.items() if k != "evidence"})
                    != item["evidence"]
                ):
                    raise ValueError("invalid cutoff evidence")
                item["at"] = utc(item["at"])
                if item["run"]:
                    for field in ("issued", "first_seen", "available"):
                        if item["run"][field]:
                            item["run"][field] = utc(item["run"][field])
                for row in item["rows"]:
                    row["start"] = utc(row["start"])
                    if row["source"]:
                        self.keys[site].add(row["source"])
                    for field in ("input", *CASES):
                        if row[field] is not None:
                            row[field] = D(row[field])
            self.manifests[day] = manifest
        for key, day, kind, evaluated, created, items in self.db.execute(
            "select * from raw.outlook_revisions"
        ).fetchall():
            self._published.add(key)
            if kind != "frozen":
                continue
            original = self.manifests.get(day, {})
            if (
                day in self.frozen
                or utc(evaluated) != clock(day)
                or created < evaluated
                or key
                != version(
                    (day, kind, utc(evaluated)), {s: r["evidence"] for s, r in original.items()}
                )
                or json.loads(items) != json.loads(json.dumps(list(original.values()), default=str))
            ):
                raise ValueError("conflicting freeze")
            self.frozen[day] = original
            self.created[day] = utc(created)
        for site, day, n, key, available, digest, total, raw in self.db.execute(
            "select * from raw.actual_revisions order by site,target,revision"
        ).fetchall():
            slots = [None if v is None else D(v) for v in json.loads(raw)]
            ends = membership(site, day)
            revisions = self.actuals[site, day]
            if (
                n != len(revisions) + 1
                or key != self.actual_key(site, day, n)
                or digest != version((site, day), list(zip(ends, slots, strict=True)))
                or total != (None if None in slots else (sum(slots) / 12).quantize(D("1e-12")))
            ):
                raise ValueError("invalid actual evidence")
            revisions.append(
                {"key": key, "available": utc(available), "digest": digest, "mwh": total}
            )
            self.keys[site].add(key)

    def publish(self, run):
        if (
            not isinstance(run, Assembly)
            or run.origin is not self.origin
            or run.model != self.model
            or not isinstance(run.id, str)
            or len(run.id) > 128
            or not run.intact()
        ):
            raise PermissionError
        with self.lock:
            for proof in run.proofs.values():
                self.origin.verify(proof)
            previous = self.runs[run.site].get(run.id)
            if previous is not None and previous is not run:
                raise ValueError("use a new run identity")
            self.runs[run.site][run.id] = run
            self.epoch[run.site] += 1
            var = "radiation" if SITES[run.site]["tech"] == "solar" else "hub_wind"
            self.keys[run.site].update(
                WindBook.input_key(run.site, run.id, t, var) for _, t in run.hours
            )

    def candidates(self, site, day):
        # A run missing a required variable still wins. Never patch its gaps from older runs.
        grid = hours(day)
        return [
            r for r in self.runs[site].values() if any(grid[0] <= t <= grid[-1] for _, t in r.hours)
        ]

    def snapshot(self, site, day, at):
        runs = self.candidates(site, day)
        if any(not r.intact() for r in runs):
            raise PermissionError
        run = choose(runs, at)
        cfg = SITES[site]
        var = "radiation" if cfg["tech"] == "solar" else "hub_wind"
        info = None
        if run:
            info = {
                "id": run.id,
                "provider": run.origin.provider,
                "model": run.model,
                "issued": run.issue,
                "first_seen": run.first_seen,
                "available": run.available_at,
                "inferred": run.inferred,
                "revision": run.revision,
                "registration": run.origin.revision,
                "parts": [p.digest for p in run.proofs.values()],
            }
        rows = []
        for t in hours(day):
            if not any(active(site, t + i * STEP) for i in range(12)):
                continue
            key = WindBook.input_key(site, run.id, t, var) if run else None
            value = run.hours.get((site, t), {}).get(var) if run else None
            reason = "no eligible run" if not run else "missing " + var if value is None else None
            if key and self.notices.blocked([key]):
                reason = "input disputed"
            estimates = None if reason else project(site, t, value, at, self.plan, self.changes)
            rows.append(
                {
                    "start": t,
                    "source": key,
                    "input": value,
                    "reason": reason or ("missing configuration" if estimates is None else None),
                    **dict(zip(CASES, estimates or (None,) * 3, strict=True)),
                }
            )
        snapshot = {
            "run": info,
            "rows": rows,
            "site": site,
            "config": cfg.copy(),
            "changes": [asdict(f) for f in self.changes if f.site == site and f.known <= at],
            "outages": [asdict(w) for w in self.plan.records if w.site == site and w.known <= at],
            "curve": "R36-v1",
            "at": at,
        }
        snapshot["evidence"] = version(("outlook", day), snapshot)
        return snapshot

    def capture(self, day, at):
        if utc(at) != clock(day):
            raise ValueError("manifest must be bound at cutoff")
        with self.lock, self.notices.lock:
            if day not in self.manifests:
                manifest = {s: self.snapshot(s, day, clock(day)) for s in SITES}
                self.db.execute(
                    "insert into raw.cutoff_manifests values (?,?,?)",
                    [day, clock(day), json.dumps(manifest, default=str)],
                )
                self.manifests[day] = manifest

    def persist(self, day, kind, at, created, items):
        key = version((day, kind, at), {s: r["evidence"] for s, r in items.items()})
        if key in self._published:
            return
        self.db.execute(
            "insert into raw.outlook_revisions values (?,?,?,?,?,?)",
            [key, day, kind, at, created, json.dumps(list(items.values()), default=str)],
        )
        self._published.add(key)

    def freeze(self, day, now):
        now = utc(now)
        due = clock(day)
        if now < due:
            raise ValueError("before cutoff")
        with self.lock, self.notices.lock:
            if day in self.frozen:
                return
            if now == due:
                self.capture(day, now)
            items = self.manifests.get(day, {})
            if day in self.manifests and set(items) != set(SITES):
                raise ValueError("incomplete manifest")
            for site, item in items.items():
                copy = {k: v for k, v in item.items() if k != "evidence"}
                expected = [
                    t for t in hours(day) if any(active(site, t + i * STEP) for i in range(12))
                ]
                if (
                    version(("outlook", day), copy) != item["evidence"]
                    or [r["start"] for r in item["rows"]] != expected
                ):
                    raise ValueError("invalid manifest")
            self.persist(day, "frozen", due, now, items)
            self.created[day] = now
            self.frozen[day] = items
            for site in SITES:
                self.epoch[site] += 1

    @staticmethod
    def actual_key(site, day, revision):
        return version("actual", (site, day, revision))

    def record(self, day, site, values, available):
        """One resolved power per expected five-minute end. A gap stays a gap."""
        available = utc(available)
        ends = membership(site, day)
        slots = {utc(t): D(str(v)) for t, v in values.items()}
        if (
            not ends
            or available < ends[-1]
            or not slots.keys() <= set(ends)
            or any(
                not v.is_finite() or not 0 <= v <= SITES[site]["rating_mw"] for v in slots.values()
            )
        ):
            raise ValueError("invalid actuals")
        with self.lock:
            revisions = self.actuals[site, day]
            digest = version((site, day), [(t, slots.get(t)) for t in ends])
            if revisions and revisions[-1]["digest"] == digest:
                return revisions[-1]["key"]
            if revisions and revisions[-1]["available"] >= available:
                raise ValueError("conflicting actual revision")
            n = len(revisions) + 1
            key = self.actual_key(site, day, n)
            total = (
                (sum(slots.values()) / 12).quantize(D("1e-12")) if len(slots) == len(ends) else None
            )
            row = {"key": key, "available": available, "digest": digest, "mwh": total}
            self.audit({"action": "actual revision", "scope": site, "revision": key})
            self.db.execute(
                "insert into raw.actual_revisions values (?,?,?,?,?,?,?,?)",
                [
                    site,
                    day,
                    n,
                    key,
                    available,
                    digest,
                    total,
                    json.dumps([str(slots[t]) if t in slots else None for t in ends]),
                ],
            )
            revisions.append(row)
            self.keys[site].add(key)
            self.epoch[site] += 1
            return key
