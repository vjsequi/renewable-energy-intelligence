"""Offline developer assessment of the six fictional sites, using only fixture inputs."""

import json
from datetime import date
from decimal import Decimal as D

from services.calendar import MADRID
from services.config.sites import SITES
from services.read.maintenance import elevation_at
from services.read.outlook import Outlook, summary
from services.summary.freeze import DAY, HOUR, clock, hours, membership
from simulator.outlook import issue, season, weather

START = date(2026, 2, 1)
STOP = date(2026, 8, 1)
SEED = 42


def check_site(book, day, site, update, values, energy):
    """Check site-day identities as well as counts. Slots follow the archive's UTC order."""
    grid = hours(day)
    ends = membership(site, day)
    frozen = book.frozen[day][site]
    early = frozen["rows"]
    if (
        tuple(row["start"] for row in early) != grid
        or tuple(t for name, t in update.hours if name == site) != grid
        or len(ends) != len(grid) * 12
        or len(values) != len(ends)
    ):
        raise ValueError(f"unexpected membership for {site} on {day}")
    run = frozen["run"]
    due = clock(day)
    if (
        run["revision"] != 1
        or run["available"] > due
        or not due < update.available_at <= due + 2 * HOUR
    ):
        raise ValueError(f"incorrect run at cutoff for {site} on {day}")
    cfg = SITES[site]
    solar = cfg["tech"] == "solar"
    variable = "radiation" if solar else "hub_wind"
    inputs = [row["input"] for row in early if row["input"] is not None]
    revised = [r[variable] for r in update.hours.values() if r[variable] is not None]
    power = [D(v) if v is not None else None for v in values]
    valid = [v for v in power if v is not None]
    expected = (sum(valid) / 12).quantize(D("1e-12")) if len(valid) == len(ends) else None
    if energy != expected or any(not 0 <= v <= cfg["rating_mw"] for v in valid):
        raise ValueError(f"invalid power or energy for {site} on {day}")
    local = [t.astimezone(MADRID) for t in grid]
    return {
        "site": site,
        "day": day,
        "hours": len(grid),
        "two_am": [t.fold for t in local if t.hour == 2],
        "slots": len(valid),
        "energy": energy,
        "valid_early": len(inputs),
        "valid_update": len(revised),
        "early_sum": sum(inputs),
        "update_sum": sum(revised),
        "night_output": sum(
            bool(v) and elevation_at(site, end) <= 0 for v, end in zip(power, ends, strict=True)
        )
        if solar
        else 0,
    }


def simulate(book, start, days, seed):
    """Replay the generator's separate second vintage before creating any target actual."""
    if book.actuals or book.frozen or book.runs or not 1 <= days <= 366:
        raise ValueError("use an empty local simulation archive and 1 to 366 days")
    api = Outlook(book)
    latest = {}
    checks = []
    for i in range(days):
        day = start + i * DAY
        updates = {}
        for site in SITES:
            revised = [update for _, _, update, _ in weather(day, site, seed)]
            updates[site] = issue(book, day, site, 2, revised)
        latest[day] = api.forecast(tuple(SITES), day, clock(day) + 2 * HOUR, "latest")
        # season supplies r1, freezes under the normal availability rule and writes actuals.
        # r2 is present but its final part is ineligible at 16:00.
        season(book, day, 1, seed=seed)
        records = book.db.execute(
            "select site, slots, mwh from raw.actual_revisions where target=? order by site",
            [day],
        ).fetchall()
        if [row[0] for row in records] != sorted(SITES):
            raise ValueError(f"missing or repeated site-day for {day}")
        for site, raw, energy in records:
            checks.append(check_site(book, day, site, updates[site], json.loads(raw), energy))
    return latest, checks


def common_dates(rows):
    return [
        r
        for r in rows
        if r["error"] is not None
        and r["latest_error"] is not None
        and r["baseline_error"] is not None
    ]


def metrics(rows):
    comparable = common_dates(rows)
    return {
        "primary": summary(rows, "error"),
        "frozen": summary(comparable, "error"),
        "latest": summary(comparable, "latest_error"),
        "persistence": summary(comparable, "baseline_error"),
    }


def daily_scores(api, scope, latest):
    """Keep R38 primary and persistence decisions. Pair Latest only on complete targets."""
    end = max(latest)
    at = clock(end + 2 * DAY)
    rows = []
    for offset in range(0, (end - min(latest)).days + 1, 30):
        result = api.accuracy(scope, end - offset * DAY, at)
        for row in result["days"]:
            day = date.fromisoformat(row["day"])
            if day not in latest:
                continue
            update = latest[day]
            if update["target"] != row["day"] or update["evaluated"] != clock(day) + 2 * HOUR:
                raise ValueError("wrong latest target or assessment clock")
            sites = [update["by_site"][site] for site in scope]
            available = all(s["status"] == "Complete" and not s["warning"] for s in sites)
            amount = sum(s["mwh"] for s in sites) if available else None
            error = amount - row["actual_mwh"] if available and row["error"] is not None else None
            rows.append(row | {"latest_error": error, "latest_mwh": amount})
    return rows
