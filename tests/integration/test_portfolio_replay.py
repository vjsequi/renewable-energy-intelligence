from datetime import timedelta
from decimal import Decimal
from pathlib import Path

import pytest

from services.calendar import MADRID, STEP, utc
from services.config.sites import SITES


@pytest.fixture(scope="module")
def day(tmp_path_factory):
    from simulator.portfolio_day import build

    return build(tmp_path_factory.mktemp("portfolio-day"))


@pytest.mark.allow_hosts(["127.0.0.1"])
def test_full_day_reads_the_six_senders_once_per_interval(day):
    from simulator.portfolio_day import START

    assert len(day) == 288
    energy = dict.fromkeys(SITES, Decimal(0))
    for index, frame in enumerate(day, 1):
        assert utc(frame["at"]) == START + index * STEP
        assert set(frame["sites"]) == set(SITES)
        for site, sample in frame["sites"].items():
            assert 0 <= sample["mw"] <= SITES[site]["rating_mw"]
            energy[site] += sample["mw"]
            assert sample["energy"] == energy[site] / 12
            if site.startswith("W"):
                assert "expected" not in sample and "warnings" not in sample
    assert day[-1]["at"].astimezone(MADRID).hour == 0
    assert day[0]["sites"]["S01"]["mw"] == 0
    assert day[0]["sites"]["S01"]["reason"] == "night"


@pytest.mark.allow_hosts(["127.0.0.1"])
def test_open_pending_and_recovery_follow_detector_evidence(day):
    by_clock = {f["at"].astimezone(MADRID).strftime("%H:%M"): f["sites"] for f in day}

    def warnings(time, site):
        return by_clock[time][site]["warnings"]

    assert not warnings("10:05", "S01")
    assert warnings("10:10", "S01")[0]["type"] == "shortfall"
    assert warnings("10:45", "S01")[0]["progress"] == 1
    assert not warnings("10:50", "S01")
    assert not warnings("12:05", "S02")
    meter = warnings("12:10", "S02")[0]
    assert meter["type"] == "frozen" and meter["radiation_range"] >= 200
    assert not warnings("12:25", "S02")
    assert warnings("15:20", "S03")[0]["state"] == "active"
    paused = warnings("15:45", "S03")[0]
    assert paused["state"] == "pending"
    assert paused["last_valid_assessment_at"].astimezone(MADRID).strftime("%H:%M") == "15:40"
    assert paused["pending_since"].astimezone(MADRID).strftime("%H:%M") == "15:45"
    assert paused["last_shortfall_fraction"] > Decimal(".2")
    assert paused["below"] == Decimal(".1")
    assert paused["next_assessment_at"] is None
    assert meter["frozen_mw"] == by_clock["12:10"]["S02"]["mw"]
    assert by_clock["15:45"]["S03"]["reason"] == "outdated"
    assert by_clock["15:45"]["S03"]["expected"] is None
    assert not warnings("16:05", "S03")
    assert all(not row.get("warnings") for row in day[-1]["sites"].values())


@pytest.mark.allow_hosts(["127.0.0.1"])
def test_portable_and_scoped_exports(day):
    from clients.dashboard.day import page
    from simulator.portfolio_day import Feed

    feed = Feed("portfolio")
    feed.append(day)
    html = feed.page()
    assert html == Path("examples/portfolio-replay.html").read_text()
    assert "connect-src 'none'" in html and "unsafe-inline" not in html
    assert "Bearer" not in html and "hourly-v1" not in html and "submission" not in html
    assert html.count('class="tech-filter"') == 2
    op = Feed("operator")
    op.append(day)
    limited = op.page()
    assert "S01" in limited and "S02" in limited
    assert "W01" not in limited and "S03" not in limited and "Tabernas" not in limited
    assert 'class="tech-filter"' not in limited
    assert list(op.read(286)["frames"][0]["sites"]) == ["S01", "S02"]
    with pytest.raises(PermissionError):
        page(("S01",), day, day=day[0]["at"].date())
    op.grants.replace("operator", {})
    with pytest.raises(PermissionError):
        op.read(287)
    with pytest.raises(PermissionError):
        op.page()


def test_cursor_is_bounded_and_stops_on_failure():
    from simulator.portfolio_day import Feed

    feed = Feed("planner")
    assert feed.read(0)["frames"] == []
    for n in (-1, 1):
        with pytest.raises(ValueError):
            feed.read(n)
    feed.fail()
    with pytest.raises(ConnectionError):
        feed.read(0)


def test_an_incomplete_delivery_cannot_advance_the_clock(dbt_hour):
    from simulator.portfolio_day import START, stage

    with pytest.raises(ValueError):
        stage(dbt_hour, START + timedelta(minutes=5), [])


@pytest.mark.allow_hosts(["127.0.0.1"])
def test_loopback_day_rejects_foreign_requests_and_checks_scope_each_time():
    import json
    from http.client import HTTPConnection
    from threading import Thread

    from simulator.portfolio_day import ENDS, Feed, server

    feed = Feed("planner")
    with server(feed, 0) as listener:

        def get(path="/api/day?after=0", **headers):
            conn = HTTPConnection("127.0.0.1", listener.server_port, timeout=4)
            try:
                conn.request("GET", path, headers=headers)
                response = conn.getresponse()
                assert response.getheader("Cache-Control") == "no-store"
                assert not response.getheader("Access-Control-Allow-Origin")
                return response.status, response.read()
            finally:
                conn.close()

        thread = Thread(target=listener.serve_forever)
        thread.start()
        try:
            code, page = get("/")
            assert code == 200 and b"connect-src 'self'" in page and b"S01" not in page
            assert get(Host="other.invalid")[0] == 403
            assert get(Origin="https://other.invalid")[0] == 403
            assert get(**{"Sec-Fetch-Site": "cross-site"})[0] == 403
            assert get("/api/day?after=0&role=portfolio")[0] == 404
            assert get("/api/day?after=1")[0] == 400
            assert json.loads(get()[1]) == {"frames": [], "done": False}
            feed.append([{"at": ENDS[0], "sites": {"W01": {"mw": 0}, "S02": {"mw": 5}}}])
            assert json.loads(get()[1])["frames"][0]["sites"] == {"W01": {"mw": 0}}
            assert not json.loads(get("/api/day?after=1")[1])["frames"]
            feed.fail()
            assert get()[0] == 503
            feed.grants.replace("planner", {})
            assert get("/")[0] == get()[0] == 403
        finally:
            listener.shutdown()
            thread.join()


def test_madrid_light_boundaries_use_the_replay_date():
    from datetime import date

    from clients.dashboard.day import light_times

    times = light_times(date(2026, 6, 18))
    assert [t.strftime("%H:%M %z") for t in times] == [
        "06:11 +0200",
        "06:49 +0200",
        "07:25 +0200",
        "21:06 +0200",
        "21:42 +0200",
        "22:20 +0200",
    ]
    assert light_times(date(2026, 12, 18))[0].utcoffset() == timedelta(hours=1)


def test_display_weather_is_repeatable_and_isolated():
    from simulator.portfolio_day import ENDS, map_weather

    for site, cfg in SITES.items():
        samples = [map_weather(site, end) for end in ENDS]
        assert samples == [map_weather(site, end) for end in ENDS]
        if cfg["tech"] == "wind":
            assert all(set(w) == {"wind_ms", "toward_deg"} for w in samples)
            assert all(0 <= w["toward_deg"] < 360 and w["wind_ms"] > 0 for w in samples)
            assert len({w["wind_ms"] for w in samples}) > 24
        else:
            assert all(set(w) == {"cloud_pct"} and 0 <= w["cloud_pct"] <= 100 for w in samples)
    assert map_weather("S02", ENDS[144])["cloud_pct"] > 60
    assert map_weather("S02", ENDS[143])["cloud_pct"] < 40


def test_site_context_is_not_a_persistent_map_layer():
    from simulator.portfolio_day import Feed

    html = Feed("portfolio").page(live=True)
    pins = html.split('<div class="pins">', 1)[1].split('<div class="map-popover"', 1)[0]
    assert pins.count('class="marker"') == 6 and pins.count('class="rotor"') == 3
    assert 'class="trend"' not in pins and 'class="weather-badge"' not in pins
    assert 'id="layer-weather"' not in html and 'id="layer-trends"' not in html
    assert 'id="layer-motion"' in html and 'id="layer-events"' in html
    assert 'id="event-track"' in html and 'id="site-tip"' in html
    preview = html.split('<template id="site-context">', 1)[1].split("</template>", 1)[0]
    assert 'class="trend"' in preview and 'class="weather-badge"' in preview
