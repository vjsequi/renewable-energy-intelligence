"""Generate reproducible synthetic weather vintages and five-minute site reports."""

import json
from datetime import timedelta
from math import cos, pi, radians, sin
from random import Random

from collectors.forecasts import Assembly
from services.calendar import STEP
from services.config.sites import SITES
from services.read.maintenance import elevation_at
from services.summary.freeze import DAY, active, clock, hours
from simulator.gateways import generate, minute_fractions
from simulator.site_replay import wind_fraction

MIN = timedelta(minutes=1)


def issue(book, target, site, revision, values, *, inferred=False, age=60):
    """The second issue is split. Neither retries nor a provider timestamp imply receipt."""
    grid = hours(target)
    due = clock(target)
    revised = revision == 2
    issued = due - (5 if revised else age) * MIN
    seen = due - 2 * MIN if revised else issued + (0 if inferred else 5) * MIN
    name = f"{target}-{site}-r{revision}"
    run = Assembly(
        name,
        book.origin,
        book.model,
        site,
        seen,
        None if inferred else issued,
        2 if revised else 1,
        revision=revision,
    )
    var = "radiation" if SITES[site]["tech"] == "solar" else "hub_wind"
    rows = [
        {"site": site, "start": t.isoformat(), var: v} for t, v in zip(grid, values, strict=True)
    ]
    batches = [(seen, rows)] if not revised else [(seen, rows[:12]), (due + MIN, rows[12:])]
    for i, (at, batch) in enumerate(batches, 1):
        proof = book.origin.attest(
            ["https://forecast.invalid/simulation"],
            verified=True,
            body=json.dumps(batch).encode(),
            at=at,
        )
        run.add(i, name + str(i), batch, proof)
    book.publish(run)
    return run


def weather(day, site, seed):
    """Shared synoptic signal plus site and vintage noise. No generation enters a run."""
    sky = Random(f"sky/{seed}/{day}")
    place = Random(f"site/{seed}/{day}/{site}")
    winter = cos(2 * pi * (day.timetuple().tm_yday - 15) / 365.25)
    front = sky.gauss(0, 1)
    local = place.gauss(0, 1)
    wind = SITES[site]["tech"] == "wind"
    for h in hours(day):
        front = 0.93 * front + sky.gauss(0, 0.37)
        local = 0.91 * local + place.gauss(0, 0.4)
        angles = (
            []
            if wind
            else [max(0, sin(radians(elevation_at(site, h + i * STEP)))) for i in range(1, 13)]
        )
        if wind:
            mean = {"W01": 8.4, "W02": 7.6, "W03": 9.2}[site] + winter + 1.6 * front + 1.5 * local
        else:
            mean = (
                {"S01": 0.76, "S02": 0.73, "S03": 0.83}[site]
                - 0.08 * winter
                - 0.12 * front
                + 0.09 * local
            )

        def sample(noise, mean=mean):
            value = mean + place.gauss(0, noise) * (1 if wind else 0.1)
            return max(0, value) if wind else max(0.03, min(1, value)) * 1120

        early, update, observed = sample(1.35), sample(0.94), sample(0.73)
        scale = 1 if wind else sum(angles) / 12
        drivers = (
            [wind_fraction(observed)] * 12
            if wind
            else [
                min(1, a * observed * float(SITES[site]["performance_factor"]) / 1000)
                for a in angles
            ]
        )
        yield h, round(early * scale, 3), round(update * scale, 3), drivers


def season(book, start, days, *, seed=42):
    """Close each Madrid day with one winning gateway report for every active slot."""
    if type(days) is not int or not 1 <= days <= 366 or start.year < 2026:
        raise ValueError("select 1 to 366 active days")
    for i in range(days):
        day = start + DAY * i
        inputs = {site: list(weather(day, site, seed)) for site in SITES}
        for site, samples in inputs.items():
            issue(book, day, site, 1, [row[1] for row in samples])
        book.freeze(day, clock(day))
        for site, samples in inputs.items():
            readings = {}
            for hour, _, _, drivers in samples:
                for j, driver in enumerate(drivers, 1):
                    end = hour + j * STEP
                    if not active(site, end - STEP):
                        continue
                    availability = (
                        minute_fractions(book.plan, site, end) if book.plan.records else None
                    )
                    event, _ = generate(
                        site, end, seed, driver=[driver] * 5, availability=availability
                    )
                    readings[end] = event["payload"]["power_mw"]
            book.record(day, site, readings, end + MIN)


def add_months(start, months):
    from datetime import date

    if start.day != 1 or not 1 <= months <= 12:
        raise ValueError("use a month start and 1 to 12 months")
    year, month = divmod(start.month - 1 + months, 12)
    return date(start.year + year, month + 1, 1)


def report(book, start, today, seed, scope):
    """Populate tomorrow, then export only scoped reader results at 18:00 Madrid."""
    from clients.dashboard.site_map import nearby_places
    from services.read.grants import Grants, Session
    from services.read.outlook import Outlook
    from services.read.query import Reader
    from services.summary.publish import Cache

    if not scope or not set(scope) <= SITES.keys() or not 1 <= (today - start).days <= 366:
        raise ValueError("invalid scope or period")
    target = today + DAY
    now = clock(target) + timedelta(hours=2)
    for site in SITES:
        samples = list(weather(target, site, seed))
        for revision in (1, 2):
            issue(book, target, site, revision, [r[revision] for r in samples])
    book.freeze(target, clock(target))
    grants = Grants(lambda: now)
    grants.replace("manager", {"portfolio_outlook": scope, "forecast_accuracy": scope})
    user = Session("manager", True, now + timedelta(hours=1))
    reader = Reader(grants, None, Cache(), book.audit, outlook=Outlook(book))

    def read(action, **filters):
        return reader.query(user, action, page_size=50, **filters)["value"]

    result = {kind: read("portfolio_outlook", kind=kind) for kind in ("frozen", "latest")}
    names = nearby_places(scope, {"sites": [{"site": s} for s in scope]})
    data = {s: {"name": names[s], "tech": SITES[s]["tech"]} for s in scope}
    groups = {"all": scope}
    for tech in ("solar", "wind"):
        selected = [s for s in scope if data[s]["tech"] == tech]
        if selected:
            groups[tech] = selected
    groups.update({s: [s] for s in scope})
    series = {}
    for name, sites in groups.items():
        history = []
        for i in range(0, (today - start).days, 30):
            end = today - DAY * (1 + i)
            scores = read("forecast_accuracy", through=end.isoformat(), sites=sites)
            if not i:
                series[name] = {
                    key: scores[key] for key in ("primary", "baseline", "common", "from", "through")
                }
            for row in scores["days"]:
                if row["day"] >= start.isoformat():
                    history.append(
                        {
                            k: row[k]
                            for k in (
                                "day",
                                "forecast_mwh",
                                "actual_mwh",
                                "baseline_mwh",
                                "baseline_day",
                                "error",
                                "exclusion",
                                "comparison_exclusion",
                            )
                        }
                    )
        series[name]["history"] = history
    return result | {"sites": data, "series": series, "asof": now, "seed": seed}


def main():
    import argparse
    from datetime import date
    from pathlib import Path
    from tempfile import TemporaryDirectory

    import duckdb

    from clients.dashboard.outlook import page
    from services.evidence.record import Ledger
    from services.summary.freeze import Archive
    from simulator.live import build_views

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=date.fromisoformat, default=date(2026, 2, 1))
    parser.add_argument("--months", type=int, default=6)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--site", choices=sorted(SITES), action="append")
    parser.add_argument(
        "--warehouse", type=Path, help="Retain the complete six-site private evidence database"
    )
    args = parser.parse_args()
    today = add_months(args.start, args.months)
    if args.html.exists() or (
        args.warehouse
        and (args.warehouse.exists() or args.warehouse.resolve() == args.html.resolve())
    ):
        parser.error("select distinct new output files")
    if args.warehouse and args.site:
        parser.error("the private warehouse includes all sites")
    with TemporaryDirectory() as tmp:
        path = build_views(
            Path(tmp), filename=args.warehouse.name if args.warehouse else "outlook.duckdb"
        )
        with duckdb.connect(str(path)) as db:
            ledger = Ledger(lambda: clock(today + DAY) + timedelta(hours=2))
            book = Archive(db, audit=ledger.append)
            season(book, args.start, (today - args.start).days, seed=args.seed)
            data = report(book, args.start, today, args.seed, sorted(set(args.site or SITES)))
            document = page(data)
        if args.warehouse:
            from shutil import copyfileobj

            with path.open("rb") as source, args.warehouse.open("xb") as dest:
                copyfileobj(source, dest)
        with args.html.open("x", encoding="utf-8") as f:
            f.write(document)
    print(
        "Delivery",
        data["frozen"]["target"],
        "· Frozen",
        round(data["frozen"]["mwh"], 2),
        "MWh · Latest",
        round(data["latest"]["mwh"], 2),
        "MWh",
    )


if __name__ == "__main__":
    main()
