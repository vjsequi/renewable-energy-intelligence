from datetime import timedelta

import pytest


def test_c28_single_primary(start):
    from services.config.sites import ASSIGNMENTS, primary

    assert primary("S01", start) == "sim-S01"
    with pytest.raises(ValueError):
        primary("S01", start, ASSIGNMENTS * 2)
    with pytest.raises(ValueError):
        primary("other", start)
    closed = ASSIGNMENTS[0] | {"until": start.isoformat()}
    rows = [
        closed,
        ASSIGNMENTS[0] | {"since": start.isoformat(), "station": "sim-S03", "revision": "a2"},
    ]
    assert primary("S01", start - timedelta(minutes=1), rows) == "sim-S01"
    assert primary("S01", start, rows) == "sim-S03"


def test_c29_check_complete_timeline(start):
    from services.config.sites import ASSIGNMENTS, validate_assignments

    first = ASSIGNMENTS[0]
    later = first | {"since": start.isoformat(), "revision": "a2"}
    closed = first | {"until": start.isoformat()}
    assert validate_assignments([closed, later, *ASSIGNMENTS[1:]])
    for offset in (-5, 2, 5):
        with pytest.raises(ValueError):
            validate_assignments(
                [
                    closed,
                    later | {"since": (start + timedelta(minutes=offset)).isoformat()},
                    *ASSIGNMENTS[1:],
                ]
            )
    for defect in [{"priority": 2}, {"station": "other"}]:
        with pytest.raises(ValueError):
            validate_assignments([first | defect, *ASSIGNMENTS[1:]])


def test_national_fixture_uses_only_local_simulated_stations(start):
    from clients.dashboard.site_map import PLACES, distance_km
    from services.config.sites import SITES, STATIONS, primary

    towns = {
        "S01": "Mérida",
        "S02": "Alcázar de San Juan",
        "S03": "Tabernas",
        "W01": "As Pontes",
        "W02": "La Muela",
        "W03": "Tarifa",
    }
    assert set(SITES) == set(towns)
    assert len({primary(site, start) for site in towns}) == 6
    for site, town in towns.items():
        station = STATIONS[primary(site, start)]
        assert station["provider"] == "REI simulation"
        assert station["external_id"] == "SIM-" + site
        point = SITES[site]["location"]
        assert [station["latitude"], station["longitude"]] == point
        assert 1 < distance_km(point, PLACES[town]) < 10


def test_site_screen_separates_geometry_from_feed_delivery():
    from datetime import date

    from simulator.site_screen import screen

    # December on mainland Spain. A ten-minute observation delayed 12 minutes
    # is 15 minutes old at one check and 20 minutes old at the next.
    north = screen("W01", date(2026, 12, 18))
    south = screen("S03", date(2026, 12, 18))
    assert 7 * 8 * 12 < north["daylight"] < south["daylight"] < 7 * 11 * 12
    assert 0.49 < south["delay_12"] < 0.51
    assert south["delay_9"] == 1
    assert south["elevation"] > north["elevation"]
    assert north["forecast_checks"] == 168
    assert screen("S03", date(2026, 3, 25))["forecast_checks"] == 167
    assert screen("S03", date(2026, 10, 21))["forecast_checks"] == 169
