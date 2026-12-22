from datetime import date, timedelta

import pytest

from collectors.provenance import qualification
from collectors.stations import observation
from services.calendar import STEP, day_ends, utc
from services.config.sites import SITES, primary
from services.evidence.journal import Journal, expiry
from services.read.maintenance import elevation_at
from services.summary.freeze import hours


def test_c75_do_not_round_or_merge_sites():
    first = date(2026, 6, 1)

    def report(observed, forecasts):
        return qualification(
            {
                first + timedelta(days=i): (
                    [j + i * 100 < observed for j in range(100)],
                    [j + i * 24 < forecasts for j in range(24)],
                )
                for i in range(7)
            }
        )

    assert report(420, 160)["targets_met"]
    assert not report(419, 160)["targets_met"]
    assert not report(420, 159)["targets_met"]


@pytest.mark.parametrize("site", list(SITES))
@pytest.mark.parametrize("first,elapsed", [(date(2026, 3, 24), 167), (date(2026, 10, 20), 169)])
def test_c25_calendar_counts_missing_checks_and_flags(site, first, elapsed):
    from ops.qualification import scheduled

    dates = [first + timedelta(days=i) for i in range(7)]
    forecast = {t: True for d in dates for t in hours(d)}
    assert len(forecast) == elapsed
    daylight = [utc(end) for day in dates for end in day_ends(day) if elevation_at(site, end) > 0]
    solar = SITES[site]["tech"] == "solar"
    checks = {}
    for i, t in enumerate(daylight):
        station = primary(site, t)
        if solar:
            rows = [observation(station, t, 900 if i == 0 else 300, "W/m2", "original-valid")]
        else:
            rows = [
                observation(station, t, 6, "m/s", "original-valid", variable=v)
                for v in ("wind10", "gust")
            ]
        checks[t] = rows
    baseline = scheduled(site, first, checks, forecast)
    assert baseline["targets_met"] and not baseline["authorized"]
    assert baseline["radiation_flags"] == int(solar)
    assert baseline["station"] == baseline["forecast"] == 1
    del checks[daylight[5]]
    checks[daylight[6]] = [] if solar else checks[daylight[6]][:1]
    checks[daylight[7]] = checks[daylight[3]]
    checks[daylight[8]] = checks[daylight[9]]
    del forecast[min(forecast)]
    changed = scheduled(site, first, checks, forecast)
    assert changed["station_failures"] == changed["station_longest_gap"] == 4
    assert changed["forecast_failures"] == 1
    assert changed["forecast"] == (elapsed - 1) / elapsed
    assert changed["station"] == (len(daylight) - 4) / len(daylight)
    assert not scheduled(site, first, {}, forecast)["targets_met"]


def test_c26_alerts_do_not_cap_charges():
    from ops.qualification import crossed

    assert crossed(0, 499) == []
    assert crossed(499, 500) == [500]
    assert crossed(500, 1200) == [800, 1000]
    assert crossed(1000, 1300) == []
    for invalid in (-1, True, 0.5):
        with pytest.raises(ValueError):
            crossed(invalid, 20)


def test_c79_st09d_restore_obeys_earliest_expiry(tmp_path, start, clock):
    def journal(name):
        return Journal(
            tmp_path / name,
            clock,
            writer="writer",
            reader="reviewer",
            expiry="expiry",
            release="fixture-build",
        )

    live = journal("live")
    restored = journal("isolated")
    try:
        until = start + STEP
        for action in ("source", "archive", "derived", "cache", "backup"):
            live.append("writer", {"action": action}, kind="business", provider_until=until)
        live.append("writer", {"action": "log"})
        live.append("writer", {"action": "result"}, kind="business")
        backup = live.review("reviewer")
        assert len(backup) == 7
        with pytest.raises(PermissionError):
            live.append("client", {"action": "result"})
        for at, deleted, remaining in [
            (until, 5, 2),
            (start + timedelta(days=30), 1, 1),
            (expiry(start, "business"), 1, 0),
        ]:
            clock.now = at
            assert live.expire("expiry") == deleted
            restored.expire("expiry")
            restored.restore("expiry", backup)
            assert len(restored.review("reviewer")) == remaining
            assert live.review("reviewer") == restored.review("reviewer")
    finally:
        live.close()
        restored.close()
