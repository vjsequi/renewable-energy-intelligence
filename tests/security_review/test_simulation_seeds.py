"""C27 and R39. Seeded weather and power replay independently of site order."""

import random
from datetime import UTC, date, datetime

from simulator.gateways import generate
from simulator.outlook import weather

SITES = ("S01", "W01")


def test_weather_repeats_by_site_without_consuming_global_randomness():
    day = date(2026, 6, 18)
    before = random.getstate()
    first = {site: list(weather(day, site, 42)) for site in SITES}
    changed = {site: list(weather(day, site, 43)) for site in SITES}
    replay = {site: list(weather(day, site, 42)) for site in reversed(SITES)}

    assert random.getstate() == before
    assert replay == first
    for site in SITES:
        assert len(first[site]) == len(changed[site]) == 24
        assert [row[0] for row in first[site]] == [row[0] for row in changed[site]]
        assert first[site] != changed[site]


def test_gateway_repeats_by_site_without_consuming_global_randomness():
    end = datetime(2026, 6, 18, 10, 5, tzinfo=UTC)

    def reports(sites, seed):
        return {site: generate(site, end, seed, driver=[0.6] * 5) for site in sites}

    before = random.getstate()
    first = reports(SITES, 42)
    changed = reports(SITES, 43)
    replay = reports(reversed(SITES), 42)

    assert random.getstate() == before
    assert replay == first
    for site in SITES:
        # A different submission reference alone cannot prove the simulated power changed.
        assert first[site][0]["payload"]["power_mw"] != changed[site][0]["payload"]["power_mw"]
