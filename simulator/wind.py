"""Two deterministic, verified weather fixtures. No provider or network access."""

import json
from datetime import timedelta

from collectors.forecasts import Assembly
from collectors.provenance import Origin
from services.read.windows import WindBook

HOUR = timedelta(hours=1)


def forecasts(db):
    return WindBook(db, Origin("REI simulation", "forecast.invalid", "fixture-v1"), "Iberia demo")


def publish(book, site, at, revision):
    """Issue B changes the leading block and restores a missing later measurement."""
    offset = {"W01": 0, "W02": 2, "W03": 4}[site]
    second = revision == 2
    issued = at - timedelta(minutes=15 if second else 60)
    received = issued + timedelta(minutes=5)
    name = "B" if second else "A"
    run = Assembly(name, book.origin, book.model, site, received, issued, 1, revision=revision)
    rows = []
    for i in range(48):
        j = (i - offset) % 48
        wind = [6, 6.4, 5.1, 4.7, 5.6, 6.8, 7.2, 7.6, 8.2, 7.1, 6.5, 6.2][j % 12]
        gust = [11, 10, 8, 7, 8, 9, 10, 12, 13, 12, 11, 10][j % 12]
        rain = 0 if j % 12 < 6 else [0.2, 0.5, 0.7, 0.4, 0.2, 0.1][j % 6]
        if j > 11:
            gust += 1
        # Deliberately isolate two failure modes in the demonstration.
        # These are test patterns, not local measurements or climate estimates.
        if site == "W02" and 6 <= i < 14:
            wind, gust, rain = 8.6, 11.5, 0
        if site == "W03" and 8 <= i < 17:
            wind, gust, rain = 7.5, 14, 0
        if j in (13, 32) or (j == 21 and not second):
            wind = None
        if second and j == 3:
            gust = 13
        rows.append(
            {
                "site": site,
                "start": (at + i * HOUR).isoformat(),
                "wind10": wind,
                "gust": gust,
                "rain": rain,
            }
        )
    proof = book.origin.attest(
        ["https://forecast.invalid/simulation"],
        verified=True,
        body=json.dumps(rows).encode(),
        at=received,
    )
    run.add(1, site + name, rows, proof)
    book.publish(run)


def seed(pilot, user, sites):
    book = pilot.reader.wind
    pins = {}
    for site in sites:
        publish(book, site, pilot.clock(), 1)
        report = pilot.reader.query(user, "wind_windows", sites=[site])["value"]
        pins[site] = report["comparison_id"]
        publish(book, site, pilot.clock(), 2)
    return pins
