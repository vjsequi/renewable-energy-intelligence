"""Scoped estimates, primary accuracy and a like-for-like persistence comparison."""

import json
from datetime import timedelta

from services.calendar import MADRID, utc
from services.config.sites import SITES
from services.read.versions import version
from services.summary.deadlines import midnight
from services.summary.freeze import CASES, DAY, HOUR, clock, hours


def total(rows, case):
    available = [r for r in rows if r["central"] is not None]
    values = {k: sum(r[k] for r in available) if available else None for k in CASES}
    return {
        **values,
        "mwh": values[case],
        "eligible": len(available),
        "expected": len(rows),
        "status": "Unavailable"
        if not available
        else "Complete"
        if len(available) == len(rows)
        else "Partial",
        "warning": any(r.get("warning") for r in rows),
    }


def summary(days, column):
    values = [row[column] for row in days if row[column] is not None]
    n = len(values)
    return {
        "count": n,
        "mae": sum(map(abs, values)) / n if n else None,
        "bias": sum(values) / n if n else None,
        "status": "Scored" if n else "No comparable days",
    }


def shape(day):
    return [(t.astimezone(MADRID).hour, t.astimezone(MADRID).fold) for t in hours(day)]


class Outlook:
    def __init__(self, archive):
        self.book = archive

    def deadline(self, scope, at):
        at = utc(at)
        target = at.astimezone(MADRID).date() + DAY
        with self.book.lock:
            times = [midnight(at), clock(target)]
            for s in scope:
                for r in self.book.candidates(s, target):
                    times.extend(
                        [
                            r.available_at,
                            (r.issue or r.first_seen) + 6 * HOUR + timedelta(microseconds=1),
                        ]
                    )
                times.extend(
                    a["available"]
                    for (site, _), rows in self.book.actuals.items()
                    if site == s
                    for a in rows
                )
                times.extend(f.known for f in self.book.changes if f.site == s)
            times.extend(w.known for w in self.book.plan.records if w.site in scope)
            return min(t for t in times if t and t > at)

    def revision(self, scope, at, *, live=False):
        day = utc(at).astimezone(MADRID).date()
        b = self.book
        with b.lock, b.notices.lock:
            # Recheck source authority on cache hits and again immediately before disclosure.
            if live:
                for site in scope:
                    for run in b.candidates(site, day + DAY):
                        if not run.intact() or run.origin is not b.origin or run.model != b.model:
                            raise PermissionError
                        for proof in run.proofs.values():
                            b.origin.verify(proof)
            return version(
                ("forecast", day, self.deadline(scope, at)),
                [
                    (
                        s,
                        b.epoch[s],
                        b.notices.version(b.keys[s]),
                        [(r.id, r.available_at, r.disputed) for r in b.candidates(s, day + DAY)],
                    )
                    for s in scope
                ],
            )

    def read(self, action, scope, at, filters):
        today = utc(at).astimezone(MADRID).date()
        sites = tuple(
            s
            for s in scope
            if not filters.get("technology") or SITES[s]["tech"] == filters["technology"]
        )
        if not sites:
            raise PermissionError
        if action == "portfolio_outlook":
            return self.forecast(
                sites,
                filters.get("target", today + DAY),
                at,
                filters.get("kind", "frozen"),
                filters.get("case", "central"),
            )
        return self.accuracy(sites, filters.get("through", today - DAY), at)

    def forecast(self, scope, target, at, kind="frozen", case="central"):
        at = utc(at)
        tomorrow = at.astimezone(MADRID).date() + DAY
        if target > tomorrow or (kind == "latest" and target != tomorrow):
            raise ValueError("invalid delivery date")
        b = self.book
        due = clock(target)
        data = {
            "target": target.isoformat(),
            "kind": kind,
            "case": case,
            "cutoff": due,
            "notice": "Synthetic forecast · Input scenarios are illustrations without probabilities",
            "scope": list(scope),
            "runs": {},
            "hours": [],
            "missing": [],
            "by_site": {},
            "by_technology": {},
        }
        with b.lock, b.notices.lock:
            if kind == "latest":
                items = {s: b.snapshot(s, target, at) for s in scope}
                b.persist(target, kind, at, at, items)
                data["created"] = data["evaluated"] = at
            else:
                created = b.created.get(target)
                if not created or created > at:
                    return (
                        data
                        | total([], case)
                        | {"status": "Awaiting cutoff" if at < due else "Delayed"}
                    )
                items = b.frozen[target]
                data["created"] = created
                data["evaluated"] = due
                if not items:
                    return data | total([], case) | {"reason": "missing cutoff evidence"}
            rows = []
            for site in scope:
                item = items[site]
                run = item["run"]
                data["runs"][site] = (
                    None if not run else {k: v for k, v in run.items() if k != "parts"}
                )
                if run:
                    data["runs"][site]["age_minutes"] = (
                        data["evaluated"] - (run["issued"] or run["first_seen"])
                    ).total_seconds() / 60
                site_rows = []
                for slot in item["rows"]:
                    warning = bool(slot["source"] and b.notices.blocked([slot["source"]]))
                    row = {
                        "site": site,
                        "start": slot["start"],
                        "warning": warning,
                        "reason": slot["reason"],
                        **{k: slot[k] for k in CASES},
                    }
                    if row["reason"]:
                        data["missing"].append(
                            {"site": site, "start": slot["start"], "reason": row["reason"]}
                        )
                    site_rows.append(row)
                rows.extend(site_rows)
                data["by_site"][site] = total(site_rows, case) | {"evidence": item["evidence"]}
            for tech in sorted({SITES[s]["tech"] for s in scope}):
                data["by_technology"][tech] = total(
                    [r for r in rows if SITES[r["site"]]["tech"] == tech], case
                )
            for h in hours(target):
                selected = [r for r in rows if r["start"] == h]
                data["hours"].append(
                    {
                        "start": h,
                        **total(selected, case),
                        "by_site": {r["site"]: r for r in selected},
                        "by_technology": {
                            tech: total(
                                [r for r in selected if SITES[r["site"]]["tech"] == tech], case
                            )
                            for tech in data["by_technology"]
                        },
                    }
                )
            data.update(total(rows, case))
            if data["warning"] and kind == "frozen":
                data["notice"] = "Historical · integrity warning"
            return data

    def actual(self, scope, day, at):
        rows = [
            next(
                (r for r in reversed(self.book.actuals.get((s, day), ())) if r["available"] <= at),
                None,
            )
            for s in scope
        ]
        if any(not row or row["mwh"] is None for row in rows):
            return None, []
        return sum(row["mwh"] for row in rows), [r["key"] for r in rows]

    def _pair(self, scope, day, at, dates):
        b = self.book
        items = b.frozen.get(day) if b.created.get(day, at) <= at else None
        forecasts = [items[s] for s in scope] if items else []
        slots = [r for f in forecasts for r in f["rows"]]
        source_keys = [r["source"] for r in slots if r["source"]]
        frozen = total(slots, "central")
        forecast = frozen["mwh"] if frozen["status"] == "Complete" else None
        actual, actual_keys = self.actual(scope, day, at)
        exclusion = None
        if not forecasts:
            exclusion = "missing freeze"
        elif forecast is None:
            exclusion = "incomplete forecast"
        elif actual is None:
            exclusion = "incomplete actual"
        elif b.notices.blocked(source_keys + actual_keys):
            exclusion = "integrity warning"
        before = clock(day) - timedelta(microseconds=1)
        baseline_day = baseline = None
        keys = []
        for candidate in dates:
            if candidate >= day - DAY:
                continue
            value, refs = self.actual(scope, candidate, before)
            if value is not None:
                baseline_day, baseline, keys = candidate, value, refs
                break
        reason = exclusion
        if not reason:
            if baseline is None:
                reason = "no complete baseline"
            elif shape(day) != shape(baseline_day):
                reason = "clock mismatch"
            elif b.notices.blocked(keys):
                reason = "baseline integrity warning"
        row = {
            "day": day.isoformat(),
            "forecast_mwh": forecast,
            "actual_mwh": actual,
            "baseline_mwh": baseline,
            "forecast": version("freeze", [f["evidence"] for f in forecasts])
            if forecasts
            else None,
            "actual": version("actual", actual_keys) if actual_keys else None,
            "baseline_day": baseline_day.isoformat() if baseline_day else None,
            "persistence": version("baseline", keys) if keys else None,
            "exclusion": exclusion,
            "comparison_exclusion": reason,
            "notices": b.notices.version(source_keys + actual_keys + keys),
        }
        row["evidence"] = version(scope, row)
        return row

    def accuracy(self, scope, through, at):
        at = utc(at)
        if through >= at.astimezone(MADRID).date():
            raise ValueError("completed days only")
        b = self.book
        with b.lock, b.notices.lock:
            dates = sorted({d for site, d in b.actuals if site in scope}, reverse=True)
            rows = [self._pair(scope, through - i * DAY, at, dates) for i in range(30)]
            group = version("group", scope)
            b.db.execute(
                """insert into raw.score_revisions
                select value->>'evidence', ?, (value->>'day')::date, value
                from json_each(?::json) on conflict do nothing""",
                [group, json.dumps(rows, default=str)],
            )
            errors = b.db.execute(
                """select evidence,error_mwh,common_error_mwh,baseline_error_mwh from fct_scores
                where group_id=? and evidence in (select unnest(?))""",
                [group, [r["evidence"] for r in rows]],
            ).fetchall()
            by_id = {e: (primary, common, baseline) for e, primary, common, baseline in errors}
            if len(by_id) != 30:
                raise ConnectionError("incomplete score evidence")
            for r in rows:
                r["error"], r["common_error"], r["baseline_error"] = by_id[r["evidence"]]
            return {
                "scope": list(scope),
                "days": rows,
                "from": rows[-1]["day"],
                "through": rows[0]["day"],
                "primary": summary(rows, "error"),
                "common": summary(rows, "common_error"),
                "baseline": summary(rows, "baseline_error"),
            }
