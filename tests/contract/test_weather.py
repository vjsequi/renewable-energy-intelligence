from datetime import timedelta

import pytest


def test_c10_c81_station(start):
    from collectors.stations import flagged, observation

    obs = observation("m19027", start, 300, "W/m2", "original-valid")
    assert obs.current(start + timedelta(seconds=900))
    assert not obs.current(start + timedelta(seconds=900, microseconds=1))
    for value, minutes, expected in [(799, 10, False), (800, 10, True), (800, 20, False)]:
        b = observation(
            "m19027", start + timedelta(minutes=minutes), value, "W/m2", "original-valid"
        )
        assert flagged(obs, b, daylight=True) == expected
    for station, unit in [("other", "W/m2"), ("m19027", "kW")]:
        with pytest.raises(ValueError):
            observation(station, start, 300, unit, "original-valid")


def test_c68_complete_run_and_age(start):
    from collectors.forecasts import Run

    run = Run("r1", start, None, 2)
    run.add(1, start, "part-a")
    assert not run.usable(start)
    run.add(2, start + timedelta(minutes=1), "part-b")
    assert not run.usable(start)
    assert run.usable(start + timedelta(hours=6))
    run.add(1, start + timedelta(hours=7), "part-a")
    assert not run.usable(start + timedelta(hours=6, microseconds=1))
    with pytest.raises(ValueError):
        run.add(1, start, "altered")
    assert not run.usable(start + timedelta(minutes=2))
