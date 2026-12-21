from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from threading import Event

import pytest

from services.read.grants import Grants, Session
from services.read.query import Reader
from services.summary.publish import Cache


def test_c22_unchanged_response_is_scoped_and_expires(start, clock, evidence):
    grants = Grants(clock)
    op = "solar_investigations"
    grants.replace("operator", {op: ["S01"]})
    long_session = Session("operator", True, start + timedelta(minutes=5))
    short_session = Session("operator", True, start + timedelta(seconds=3))
    reader = Reader(grants, lambda a, s: list(s), Cache(), evidence.append)
    original = reader.query(long_session, op)
    clock.now += timedelta(seconds=1)
    unchanged = reader.query(short_session, op, known_version=original["version"])
    assert unchanged == {
        "version": original["version"],
        "unchanged": True,
        "evaluated_at": clock.now,
        "next_change": short_session.expires,
    }
    clock.now = short_session.expires
    with pytest.raises(PermissionError):
        reader.query(short_session, op, known_version=original["version"])
    grants.replace("operator", {op: ["S02"]})
    fresh = reader.query(long_session, op, known_version=original["version"])
    assert fresh["value"] == ["S02"] and "S01" not in repr(fresh)


def test_c21_reconnecting_clients_share_one_build(start, clock, evidence):
    grants = Grants(clock)
    op = "solar_investigations"
    user = Session("u", True, start + timedelta(days=1))
    grants.replace("u", {op: ["S01", "S02"]})
    entered, finish = Event(), Event()
    calls = []

    def select(_, scope):
        calls.append(scope)
        entered.set()
        assert finish.wait(5)
        return list(scope)

    reader = Reader(grants, select, Cache(max_builds=1), evidence.append)
    with ThreadPoolExecutor(max_workers=12) as pool:
        requests = [pool.submit(reader.query, user, op, sites=["S01"]) for _ in range(500)]
        try:
            assert entered.wait(5)
            with pytest.raises(ConnectionError):
                reader.query(user, op, sites=["S02"])
        finally:
            finish.set()
        answers = [r.result() for r in requests]
    assert calls == [("S01",)]
    assert len(answers) == 500 and all(x == answers[0] for x in answers)
    answers[0]["value"].clear()
    assert answers[1]["value"] == ["S01"]


def test_c21_discard_failed_build_and_recheck_integrity(start, clock, evidence):
    g = Grants(clock)
    op = "solar_investigations"
    g.replace("u", {op: ["S01"]})
    u = Session("u", True, start + timedelta(days=1))
    integrity = ["ok"]
    calls = []

    def selector(action, scope):
        calls.append(scope)
        if len(calls) == 1:
            integrity[0] = "hold"
        return integrity[0]

    r = Reader(g, selector, Cache(), evidence.append, lambda sites: integrity[0])
    with pytest.raises(ConnectionError):
        r.query(u, op)
    assert r.query(u, op)["value"] == "hold"
    assert len(calls) == 2


def test_c80_ordered_deadlines_burst_retry_and_race(start):
    from services.summary.deadlines import Schedule, midnight, weather_expiry

    queue = Schedule()
    queue.notify("first", "a", start)
    queue.notify("first", "b", start + timedelta(seconds=1))
    queue.notify("second", "c", start, deadline=start + timedelta(seconds=2))
    assert queue.claim(start) is None
    b = queue.claim(start + timedelta(seconds=2))
    assert b.scope == "second" and b.events == {"c"}
    assert queue.complete(b, None)
    a = queue.claim(start + timedelta(seconds=5))
    assert a.events == {"a", "b"}
    due = weather_expiry(start)
    assert due == start + timedelta(seconds=900, microseconds=1)
    assert queue.complete(a, due)
    queue.notify("first", "b", start + timedelta(seconds=6))
    assert queue.claim(due - timedelta(microseconds=1)) is None
    timer = queue.claim(due)
    assert not timer.events
    queue.notify("first", "correction", due, deadline=due)
    assert not queue.complete(timer, due + timedelta(seconds=20))
    fresh = queue.claim(due)
    assert fresh.events == {"correction"} and queue.complete(fresh, due + timedelta(minutes=5))
    assert not queue.complete(timer, None)
    assert queue.claim(due + timedelta(seconds=21)) is None
    assert midnight(datetime.fromisoformat("2026-03-29T00:00:00+01:00")) == datetime.fromisoformat(
        "2026-03-29T22:00:00Z"
    )
    assert midnight(datetime.fromisoformat("2026-10-25T00:00:00+02:00")) == datetime.fromisoformat(
        "2026-10-25T23:00:00Z"
    )


def test_c49_c50_c80_scheduled_replay(tmp_path, clock):
    from decimal import Decimal
    from hashlib import sha256
    from pathlib import Path

    from clients.chat.questions import ask
    from clients.dashboard.playback import page
    from clients.mcp.tools import call
    from simulator.live import Feed, compile_replay

    frames = compile_replay(tmp_path)
    example = Path("examples/solar-replay.html")
    assert sha256(example.read_bytes()).digest() == sha256(page(frames).encode()).digest()
    by_time = {f["at"].strftime("%H:%M"): f for f in frames}
    assert [f["at"] for f in frames] == sorted({f["at"] for f in frames})
    assert not by_time["09:45"]["warnings"]
    assert by_time["09:50"]["warnings"][0]["type"] == "shortfall"
    assert [w["type"] for w in by_time["10:05"]["warnings"]] == ["shortfall", "frozen"]
    first = by_time["10:15"]["warnings"][0]
    assert first["progress"] == 1
    expiry = by_time["10:17"]
    assert expiry["at"].microsecond == 1
    assert expiry["cause"] == "Weather expired"
    assert expiry["overview"]["mw"] == Decimal("6.2")
    assert expiry["warnings"][0]["state"] == "pending"
    assert expiry["warnings"][0]["case_id"] == first["case_id"]
    assert expiry["warnings"][0]["progress"] == 0
    assert expiry["warnings"][0]["last_valid_assessment_at"] == by_time["10:15"]["at"]
    assert expiry["weather"]["status"] == "Outdated"
    assert by_time["10:20"]["weather"]["status"] == "Outdated"
    assert by_time["10:20"]["overview"]["mw"] == Decimal("6.2")
    assert by_time["10:21"]["warnings"][0]["progress"] == 1
    assert by_time["10:21"]["warnings"][0]["next_assessment_at"] == by_time["10:25"]["at"]
    assert by_time["10:25"]["overview"]["mw"] == Decimal("6.2")
    assert not by_time["10:25"]["warnings"]

    assert by_time["10:45"]["warnings"][0]["progress"] == 1
    assert by_time["10:50"]["overview"]["status"] == "Awaiting report"
    assert by_time["10:50"]["warnings"][0]["progress"] == 1
    missing = by_time["10:52"]
    assert missing["overview"]["missing"] == ["S01"]
    assert missing["overview"]["previous"]["mw"] == Decimal("6.2")
    assert missing["warnings"][0]["pending_since"] == missing["at"]
    assert missing["warnings"][0]["progress"] == 0
    after = by_time["10:55"]
    assert after["warnings"][0]["progress"] == 1
    revised = by_time["10:58"]
    assert revised["overview"]["mw"] == Decimal("6.46")
    assert revised["overview"]["end"] == after["at"]
    assert revised["energy"] - after["energy"] == Decimal("0.525")
    assert not revised["warnings"]
    assert revised["history"][-1]["state"] == "resolved"
    assert revised["history"][-1]["at"] == by_time["10:50"]["at"]
    assert sum(t["state"] == "pending" for t in revised["history"]) == 1
    assert revised["version"] != after["version"]
    assert len({f["version"] for f in frames}) == len(frames)
    assert all("S02" not in repr(f) for f in frames)
    assert revised["late"]["energy_delta"] == Decimal("0.525")
    assert revised["late"]["end"] == by_time["10:50"]["at"]

    feed = Feed(frames, clock)
    for frame in frames:
        clock.now = frame["at"]
        direct = feed.read(path="direct")
        assert direct == feed.read()
        for channel in (ask, call):
            for path in ("cache", "direct"):
                assert channel(feed.reader, feed.user, feed.action, path=path) == direct
        assert direct["value"] == frame
        assert feed.read(direct["version"])["unchanged"]
    clock.now = expiry["at"] - timedelta(microseconds=1)
    before = feed.read()
    assert before["next_change"] == expiry["at"]
    assert before["value"]["warnings"][0]["progress"] == 1
    clock.now += timedelta(microseconds=1)
    assert feed.read(before["version"])["value"] == expiry

    import duckdb

    with duckdb.connect(str(tmp_path / "solar.duckdb"), read_only=True) as db:
        assert db.sql(
            "select count(*) from raw.attempts where slot_end='2026-12-19 09:50'"
        ).fetchone() == (2,)
        assert db.sql(
            "select count(*) from fct_slots where slot_end='2026-12-19 09:50'"
        ).fetchone() == (1,)
        assert db.sql(
            "select count(*) from fct_anomaly_history where state='pending'"
        ).fetchone() == (2,)


def test_replay_transport_conditional_read_rechecks_grants(start, clock):
    from simulator.live import Feed

    expiry = start + timedelta(seconds=7)
    frames = [
        {"site": "S01", "at": start, "version": "v1", "warnings": []},
        {"site": "S01", "at": expiry, "version": "v2", "warnings": [{"state": "pending"}]},
    ]
    service = Feed(frames, clock)
    first = service.read()
    assert first["next_change"] == expiry
    assert service.read(first["version"])["unchanged"]
    clock.now = expiry
    fresh = service.read(first["version"])
    assert fresh["value"]["warnings"][0]["state"] == "pending"
    direct = service.read(path="direct")
    assert direct == fresh
    direct["value"]["warnings"].clear()
    assert service.read(path="direct") == fresh
    service.grants.replace("operator", {})
    with pytest.raises(PermissionError):
        service.read(fresh["version"])
    with pytest.raises(PermissionError):
        Feed([frames[0] | {"site": "S02"}], clock)


def test_portable_report_restricts_content_and_network(start):
    from clients.dashboard.playback import page

    html = page([{"site": "S01", "at": start, "version": "one", "cause": "</script><img src=x>"}])
    assert "</script><img" not in html
    assert "connect-src 'none'" in html
    assert "unsafe-eval" not in html and "unsafe-inline" not in html
    assert 'aria-live="polite"' in html
    assert "connect-src 'self'" in page(None)
    with pytest.raises(PermissionError):
        page([{"site": "S02", "at": start, "version": "one"}])


def test_c03_report_at_exact_grace_deadline(dbt_hour, tmp_path, monkeypatch):
    from simulator import live

    for table in ("expected", "attempts", "observations", "receipt_export"):
        dbt_hour.execute(f"delete from raw.{table}")
    end = live.instant("09:15")
    events = [
        (end, live.Event("weather", end, 800)),
        (end + timedelta(minutes=2), live.Event("generation", end, 6.2)),
    ]
    monkeypatch.setattr(live, "scenario", lambda: events)
    frames = live.Exercise(dbt_hour, tmp_path).run()
    assert frames[0]["overview"]["status"] == "Awaiting report"
    assert frames[-1]["overview"]["status"] == "Complete"
    assert frames[-1]["cause"] == "Generation received"
    assert dbt_hour.sql("select absence_proven from raw.expected").fetchone() == (False,)
