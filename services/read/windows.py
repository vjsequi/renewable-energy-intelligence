"""One source and model for the offline wind pilot. Only the trusted writer publishes.
The query-local DuckDB binding carries measurements, never executable text.
"""

import json
from collections import Counter
from copy import deepcopy
from datetime import timedelta
from threading import RLock

from collectors.forecasts import Assembly, choose
from services.calendar import utc
from services.config.sites import SITES
from services.read.versions import version
from services.read.warehouse import local

HOUR = timedelta(hours=1)
TICK = timedelta(microseconds=1)
VARIABLES = ("wind10", "gust", "rain")
RULE = "ground-inspection-v1"
NOTICE = "Simulation only. No work authorization."


def calendar(at):
    at = utc(at)
    first = at.replace(minute=0, second=0, microsecond=0)
    if first < at:
        first += HOUR
    return [first + i * HOUR for i in range(48) if first + (i + 1) * HOUR <= at + 48 * HOUR]


def _windows(db, request):
    # A new cursor isolates even simultaneous reads. No mutation of raw data.
    with db.cursor() as conn:
        conn.execute("set variable wind_request = ?", [json.dumps(request, default=str)])
        rows = conn.execute("""
            select start_at,status,candidate_rank,peak_gust,wind_margin,gust_margin,
                   rain_margin,reasons
            from fct_windows order by candidate_rank nulls last,start_at
        """).fetchall()
    results = []
    for start, status, rank, peak, wind, gust, rain, checks in rows:
        for c in checks:
            c["hour"] = local(c.pop("hour_at"))
        breaches = [c for c in checks if c["breached"]]
        gaps = [c for c in checks if c["reason"]]
        results.append(
            {
                "start": local(start),
                "end": local(start + 3 * HOUR),
                "status": status,
                "rank": rank,
                "peak_gust": peak,
                "partial": bool(gaps),
                "margins": {"wind10": wind, "gust": gust, "rain": rain},
                "checks": checks,
                "breaches": breaches,
                "gaps": gaps,
                "first_breach": breaches[0] if breaches else None,
            }
        )
    if len(results) != len(request["hours"]) - 2:
        raise ConnectionError("incomplete comparison")
    return results


def _changes(rows, previous):
    before = {utc(w["start"]): w for w in previous["windows"]} if previous else {}
    for w in rows:
        old = before.pop(utc(w["start"]), None)
        w["new_start"] = bool(previous and not old)
        w["status_changed"] = bool(old and old["status"] != w["status"])
        changed = {}
        if old:
            for a, b in zip(old["checks"], w["checks"], strict=True):
                if (a["reading"], a["reason"]) != (b["reading"], b["reason"]):
                    changed[utc(b["hour"])] = b["hour"]
        w["changed_hours"] = list(changed.values())
    return [before[t]["start"] for t in sorted(before)]


class WindBook:
    def __init__(self, db, origin, model, *, notices=None):
        self.db, self.origin, self.model, self.notices = db, origin, model, notices
        self.runs = {}
        self.history = {}
        self.lock = RLock()

    @staticmethod
    def input_key(site, run, hour, var):
        return version("forecast input", (site, run, utc(hour), var))

    def publish(self, run):
        """Accept only registered assemblies. A conflicting run stays disputed."""
        if (
            not isinstance(run, Assembly)
            or run.origin is not self.origin
            or run.model != self.model
            or SITES[run.site]["tech"] != "wind"
            or not isinstance(run.id, str)
            or len(run.id) > 128
        ):
            raise PermissionError
        with self.lock:
            key = run.site, run.id
            old = self.runs.get(key)
            if old is not None and old is not run:
                raise ValueError("use a distinct run for a correction")
            for proof in run.proofs.values():
                self.origin.verify(proof)
            self.runs[key] = run

    def _runs(self, site):
        return [r for (s, _), r in self.runs.items() if s == site]

    def _flags(self, run):
        if not self.notices:
            return ()
        return self.notices.version(
            [self.input_key(run.site, run.id, t, v) for _, t in run.hours for v in VARIABLES]
        )

    def _trusted(self, run):
        try:
            for proof in run.proofs.values():
                self.origin.verify(proof)
            return not run.disputed and run.intact()
        except (ConnectionError, PermissionError):
            return False

    def revision(self, site, at):
        # Check integrity, availability and time transitions even on cache hits.
        at = utc(at)
        with self.lock:
            inputs = [
                (
                    r.id,
                    r.revision,
                    r.parts,
                    r.available_at,
                    r.first_seen <= at,
                    bool(r.available_at and r.available_at <= at),
                    (r.issue or r.first_seen) + 6 * HOUR < at,
                    self._trusted(r),
                    self._flags(r),
                )
                for r in self._runs(site)
            ]
            return version((RULE, calendar(at)[0]), inputs)

    def deadline(self, site, at):
        now = utc(at)
        limits = [calendar(now)[0] + TICK]
        with self.lock:
            for r in self._runs(site):
                limits.extend(
                    [r.first_seen, r.available_at, (r.issue or r.first_seen) + 6 * HOUR + TICK]
                )
        return min(t for t in limits if t and t > now)

    def _select(self, site, at):
        seen = [r for r in self._runs(site) if r.first_seen <= at]
        trusted = [r for r in seen if self._trusted(r)]
        delayed = any(not r.available_at or r.available_at > at for r in trusted)
        try:
            run = choose(trusted, at)
        except (ConnectionError, PermissionError):
            return None, "unverified_forecast", delayed
        if run:
            return run, None, delayed
        if len(trusted) < len(seen):
            return None, "unverified_forecast", delayed
        if any((r.issue or r.first_seen) + 6 * HOUR < at for r in trusted):
            return None, "expired_forecast", delayed
        return None, "incomplete_forecast" if delayed else "no_forecast", delayed

    def _sample(self, run, hour, reason):
        sample = {}
        for var in VARIABLES:
            gap = reason
            if run:
                value = run.hours.get((run.site, hour), {}).get(var)
                key = self.input_key(run.site, run.id, hour, var)
                if self.notices and self.notices.blocked([key]):
                    gap = "input_disputed"
                elif value is None:
                    gap = (
                        "invalid"
                        if any(t == hour and v == var for _, t, v in run.rejected)
                        else "missing"
                    )
                elif value >= 10**16 or value.as_tuple().exponent < -16:
                    gap = "unsupported_precision"
                else:
                    sample[var] = str(value)
            if gap:
                sample[var + "_gap"] = gap
        return sample

    def _compare(self, owner, site, at, run, reason, prior):
        hours = calendar(at)
        data = [self._sample(run, t, reason) for t in hours]
        source = None
        if run:
            source = {
                "id": run.id,
                "provider": run.origin.provider,
                "model": run.model,
                "registered": run.origin.revision,
                "revision": run.revision,
                "issued": run.issue,
                "first_seen": run.first_seen,
                "inferred": run.inferred,
                "available_at": run.available_at,
            }
        evidence = version(
            (site, RULE, source, data), [run.parts, self._flags(run)] if run else reason
        )
        previous = prior["comparison_id"] if prior else None
        ref = version((owner, site, at, previous), evidence)
        if ref not in self.history:
            windows = _windows(
                self.db,
                {
                    "comparison": ref,
                    "site": site,
                    "run": run.id if run else None,
                    "evidence": evidence,
                    "first": hours[0],
                    "until": at + 48 * HOUR,
                    "hours": data,
                },
            )
            counts = Counter(w["status"] for w in windows)
            elapsed = _changes(windows, prior)
            report = {
                "comparison_id": ref,
                "previous_id": previous,
                "site": site,
                "rule": RULE,
                "task": "Ground inspection",
                "notice": NOTICE,
                "run": source,
                "reason": reason,
                "evidence": evidence,
                "compared_at": at,
                "horizon_end": at + 48 * HOUR,
                "windows": windows,
                "elapsed": elapsed,
                "limits": {c["variable"]: c["threshold"] for c in windows[0]["checks"][:3]},
                "totals": {s: counts[s] for s in ("Candidate", "Failed", "Unknown")},
            }
            self.history[ref] = (owner, report)
        return self.history[ref][1]

    def read(self, owner, site, at, filters):
        at = utc(at)
        with self.lock:
            prior = None
            if "comparison_id" in filters:
                subject, prior = self.history.get(filters["comparison_id"], (None, None))
                if subject != owner or prior["site"] != site or at < prior["compared_at"]:
                    raise PermissionError
            run, reason, delayed = self._select(site, at)
            pinned = prior is not None and not filters.get("refresh")
            original = prior if pinned else self._compare(owner, site, at, run, reason, prior)
            report = deepcopy(original)
            source = report["run"]
            age = None
            warning = False
            newer = None
            if source:
                age = at - (source["issued"] or source["first_seen"])
                saved = self.runs[site, source["id"]]
                warning = not self._trusted(saved) or reason == "unverified_forecast"
                if pinned and not warning and self.notices:
                    warning = any(
                        self.notices.blocked(
                            [self.input_key(site, saved.id, c["hour"], c["variable"])]
                        )
                        != (c["reason"] == "input_disputed")
                        for w in report["windows"]
                        for c in w["checks"]
                    )
            if run and (not source or run.id != source["id"]):
                newer = run.id
            expired = bool(age and age > 6 * HOUR)
            historical = bool(newer or expired or warning or at > report["horizon_end"])
            report.update(
                age_seconds=age.total_seconds() if age is not None else None,
                newer_version=newer,
                expired=expired,
                integrity_warning=warning,
                delayed=delayed,
                historical=historical,
            )
            for w in report["windows"]:
                w["elapsed"] = utc(w["start"]) < at
                w["current"] = not historical and not w["elapsed"] and w["status"] == "Candidate"
            return report
