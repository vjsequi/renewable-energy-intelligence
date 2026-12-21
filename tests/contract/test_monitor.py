import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import timedelta
from threading import Event

import pytest

from services.intake.accept import Intake
from services.intake.identity import Bindings


def report(end, site="S01", submission="a"):
    return json.dumps(
        {
            "kind": "generation",
            "schema": 1,
            "submission": submission,
            "payload": {
                "site": site,
                "end": end.isoformat(),
                "scenario": "synthetic",
                "power_mw": 4,
            },
        }
    ).encode()


def test_st06d_restart_preserves_lost_instance_and_cutoff(tmp_path, start, clock):
    from services.intake.monitor import Monitor

    path = tmp_path / "monitor.sqlite"
    roster = {"S01": ["lost", "replacement"], "S02": ["other"]}
    monitor = Monitor.create(path, clock, start, roster)
    lost, replacement, other = (monitor.start(e) for e in ("lost", "replacement", "other"))
    with pytest.raises(PermissionError):
        monitor.start("foreign")
    with pytest.raises(FileExistsError):
        Monitor.create(path, clock, start, {"S01": ["replacement"]})
    clock.now += timedelta(seconds=119)
    assert monitor.snapshot().states == {"S01": "Awaiting report", "S02": "Awaiting report"}
    with pytest.raises(ValueError):
        monitor.check_grace()
    clock.now += timedelta(seconds=1)
    close = replacement.close()
    with pytest.raises(PermissionError):
        monitor.receive("replacement", close._replace(epoch="lost"))
    monitor.receive("replacement", close)
    monitor.receive("other", other.close())
    restarted = Monitor(path, clock)
    with pytest.raises(PermissionError):
        restarted.start("lost")
    expected = {"S01": "Delayed", "S02": "Unavailable"}
    assert restarted.snapshot().states == expected
    assert restarted.check_grace().states == expected
    clock.now += timedelta(seconds=2)
    restarted.receive("lost", lost.close())
    assert restarted.snapshot().states["S01"] == "Unavailable"
    assert Monitor(path, clock).check_grace().states == expected
    assert Monitor(path, clock).check_grace().at == start + timedelta(seconds=120)


def test_st01c_suspended_in_flight_at_boundary(tmp_path, start, clock, evidence):
    from services.intake.delivery import encode
    from services.intake.monitor import Monitor

    entered, finish = Event(), Event()
    receipts = []

    def paused(r):
        receipts.append(r)
        entered.set()
        assert finish.wait(timeout=5)
        return "published"

    policy = Bindings("test", {"old": ("S01", "generation"), "other": ("S02", "generation")})
    path = tmp_path / "flight.sqlite"
    monitor = Monitor.create(path, clock, start, {"S01": ["one"], "S02": ["two"]})
    window = monitor.start("one")
    intake = Intake(
        clock, lambda token: (token, "test"), policy, paused, evidence.append, window=window
    )
    clock.now += timedelta(seconds=105)
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(intake.accept, "old", report(start))
        try:
            assert entered.wait(timeout=5)
            clock.now += timedelta(seconds=1)
            policy.suspend("old")
            assert intake.accept("old", report(start))[0] == 403
            assert intake.accept("other", report(start, "S02"))[0] == 403
            clock.now += timedelta(seconds=14)
            monitor.receive("one", window.close())
            assert monitor.snapshot().states["S01"] == "Delayed"
            assert intake.accept("old", report(start))[0] == 503
        finally:
            finish.set()
        assert future.result(timeout=5)[0] == 202
    monitor.receive("one", window.close())
    assert len(receipts) == 1
    assert monitor.snapshot().states["S01"] == "Processing"
    data = encode(receipts[0])
    monitor.observe(data)
    monitor.observe(data)
    assert monitor.snapshot().deadlines["S01", "a"] == start + timedelta(seconds=165)
    assert monitor.snapshot().accepted["S01"] == {receipts[0].id}
    assert evidence[0]["authorization"] == receipts[0].authorization
    assert evidence[0]["at"] == start + timedelta(seconds=105)
    assert evidence[1]["status"] == 403 and evidence[1]["at"] == start + timedelta(seconds=106)
    assert b"power_mw" not in path.read_bytes()


def test_c03_unknown_publish_survives_restart(tmp_path, start, clock, evidence):
    from services.intake.delivery import encode
    from services.intake.monitor import Monitor

    receipts = []

    def timeout(r):
        receipts.append(r)
        raise TimeoutError

    path = tmp_path / "late.sqlite"
    monitor = Monitor.create(path, clock, start, {"S01": ["old"]})
    window = monitor.start("old")
    intake = Intake(
        clock,
        lambda token: (token, "test"),
        Bindings("test", {"actor": ("S01", "generation")}),
        timeout,
        evidence.append,
        window=window,
    )
    clock.now = start + timedelta(minutes=2)
    assert intake.accept("actor", report(start))[0] == 503
    monitor.receive("old", window.close())
    assert monitor.check_grace().states == {"S01": "Delayed"}
    restarted = Monitor(path, clock)
    clock.now += timedelta(seconds=1)
    restarted.observe(encode(receipts[0]))
    assert restarted.snapshot().states == {"S01": "Processing"}
    assert restarted.snapshot().deadlines["S01", "a"] == start + timedelta(minutes=3)
    assert restarted.check_grace().states == {"S01": "Delayed"}
    with pytest.raises(ValueError):
        restarted.observe(encode(replace(receipts[0], authorization="changed")))
    with pytest.raises(PermissionError):
        restarted.observe(
            encode(replace(receipts[0], id="second", at=clock.now + timedelta(seconds=5)))
        )


def test_monitor_unavailable_cannot_be_silent(tmp_path, clock, start):
    from services.intake.monitor import Monitor

    path = tmp_path / "missing.sqlite"
    with pytest.raises(ConnectionError):
        Monitor(path, clock).snapshot()
    assert not path.exists()
    with pytest.raises(ValueError):
        Monitor.create(path, clock, start, {"S01": ["same"], "S02": ["same"]})
    with pytest.raises(ValueError):
        Monitor.create(path, clock, start, {"S01": []})


def test_first_confirmed_receipt_sets_deadline_without_change_message(
    tmp_path, start, clock, evidence
):
    from services.intake.delivery import encode
    from services.intake.monitor import Monitor

    path = tmp_path / "r7.sqlite"
    monitor = Monitor.create(path, clock, start, {"S01": ["one"]})
    window = monitor.start("one")
    deliveries = []

    def publish(receipt):
        deliveries.append(receipt)
        return "published"

    intake = Intake(
        clock,
        lambda principal: (principal, "test"),
        Bindings("test", {"actor": ("S01", "generation")}),
        publish,
        evidence.append,
        window=window,
    )
    clock.now += timedelta(seconds=105)
    assert intake.accept("actor", report(start))[0] == 202
    clock.now += timedelta(seconds=10)
    assert intake.accept("actor", report(start))[0] == 202
    monitor.observe(encode(deliveries[1]))
    clock.now += timedelta(seconds=5)
    monitor.receive("one", window.close())
    due = start + timedelta(seconds=165)
    assert monitor.snapshot().deadlines["S01", "a"] == due
    clock.now = due
    assert not monitor.witness("S01", "a", "dashboard").missed
    assert not monitor.visibility("S01", "a", "chat").missed
    clock.now += timedelta(microseconds=1)
    assert monitor.visibility("S01", "a", "chat").missed
    assert monitor.visibility("S01", "a", "chat").visible is None
    assert monitor.witness("S01", "a", "mcp").missed
    monitor.observe(encode(deliveries[0]))
    restarted = Monitor(path, clock)
    assert restarted.visibility("S01", "a", "dashboard").visible == due
    assert restarted.visibility("S01", "a", "chat").missed
    assert restarted.visibility("S01", "a", "mcp").due == due
    with pytest.raises(PermissionError):
        restarted.witness("S01", "a", "other")
    with pytest.raises(ValueError):
        restarted.witness("S01", "unverified", "dashboard")


def test_mixed_closure_keeps_verified_attempts_without_claiming_completeness(
    tmp_path, start, clock, evidence
):
    from services.intake.monitor import Monitor

    path = tmp_path / "overload.sqlite"
    monitor = Monitor.create(path, clock, start, {"S01": ["one"]})
    window = monitor.start("one")

    def dispatch(receipt):
        if receipt.submission == "uncertain":
            raise TimeoutError
        return "published"

    intake = Intake(
        clock,
        lambda principal: (principal, "test"),
        Bindings("test", {"actor": ("S01", "generation")}),
        dispatch,
        evidence.append,
        window=window,
    )
    assert intake.accept("actor", report(start, submission="uncertain"))[0] == 503
    status, ack = intake.accept("actor", report(start, submission="confirmed"))
    assert status == 202
    clock.now += timedelta(minutes=2)
    close = window.close()
    monitor.receive("one", close)
    restarted = Monitor(path, clock).snapshot()
    assert restarted.accepted["S01"] == {ack["attempt"]}
    assert restarted.states["S01"] == "Processing"
    assert restarted.deadlines == {("S01", "confirmed"): start + timedelta(seconds=60)}
    assert not restarted.reconciled
