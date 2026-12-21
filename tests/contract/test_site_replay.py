"""Private hourly inputs, six virtual senders, one authenticated local receiver."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

CSV = Path("tests/fixtures/synthetic_hours.csv")
START = datetime(2026, 6, 18, 10, tzinfo=UTC)


def test_driver_replays_past_hours_without_leaking_weather(tmp_path):
    from simulator.site_replay import slots

    frames = list(slots(CSV, START, tmp_path, seed=7))
    assert len(frames) == 24
    assert frames[0][0] == START + timedelta(minutes=5)
    assert frames[-1][0] == START + timedelta(hours=2)
    assert len({r["submission"] for _, batch in frames for r in batch}) == 144
    assert frames == list(slots(CSV, START, tmp_path, seed=7))
    for _, batch in frames:
        assert [r["payload"]["site"] for r in batch] == ["S01", "S02", "S03", "W01", "W02", "W03"]
        assert all(set(r["payload"]) == {"site", "power_mw", "end", "scenario"} for r in batch)
    truth = json.loads((tmp_path / "20260618T1005Z.json").read_text())
    assert "2024-06-18T10:00" in truth["sites"]["S01"]["driver"]
    assert frames[0][1][0]["payload"]["power_mw"] > 5
    assert frames[-1][1][0]["payload"]["power_mw"] < 3
    assert frames[0][1][-1]["payload"]["power_mw"] == 0  # high-wind cut-out
    assert frames[-1][1][-1]["payload"]["power_mw"] > 12


def test_history_units_daylight_and_missing_input(tmp_path):
    from simulator.site_replay import drivers, wind_fraction

    assert [wind_fraction(v) for v in (2, 3, 12, 24, 25)] == [0, 0, 1, 1, 0]
    assert wind_fraction(6) == pytest.approx((216 - 27) / (1728 - 27))
    assert drivers("S01", START, 800) == pytest.approx([0.68] * 60, rel=0.15)
    assert sum(drivers("S01", START, 800)) == pytest.approx(60 * 0.68)
    assert drivers("S01", START.replace(hour=0), 800) == [0] * 60
    assert drivers("W02", START, 0) == [0] * 60


@pytest.mark.parametrize(
    "defect",
    ["duplicate", "bad unit", "nan", "wrong field", "naive", "shift", "gap", "unknown", "negative"],
)
def test_bad_archive_rejected_before_delivery(tmp_path, defect):
    from simulator.site_replay import slots

    text = CSV.read_text()
    first = text.splitlines()[1]
    bad = {
        "duplicate": text.rstrip() + "\n" + first,
        "bad unit": text.replace("wind_100m_m_s", "wind_10m_km_h"),
        "nan": text.replace(",800,", ",NaN,", 1),
        "wrong field": text.replace(",800,", ",,8", 1),
        "naive": text.replace("Z,", ",", 1),
        "shift": text.replace("T10:", "T09:"),
        "gap": text.replace("T11:", "T12:"),
        "unknown": text.replace("S01", "S07"),
        "negative": text.replace(",800,", ",-1,", 1),
    }[defect]
    path = tmp_path / "archive.csv"
    path.write_text(bad)
    with pytest.raises(ValueError):
        next(slots(path, START, tmp_path, seed=9))
    assert not list(tmp_path.glob("*.json"))


def test_gap_in_one_feed_is_private_and_never_uses_the_future(tmp_path):
    from simulator.site_replay import slots

    path = tmp_path / "gap.csv"
    path.write_text(
        "\n".join(line for line in CSV.read_text().splitlines() if "10:00:00Z,S01" not in line)
    )
    first = next(slots(path, START, tmp_path, seed=9))[1][0]
    truth = json.loads((tmp_path / "20260618T1005Z.json").read_text())
    assert "independent" in truth["sites"]["S01"]["driver"]
    assert "independent" not in str(first)


def test_sender_retries_only_temporary_failures_and_reuses_body():
    from simulator.site_sender import deliver

    calls = []

    def post(data):
        calls.append(data)
        return (
            (503, {}, None)
            if len(calls) == 1
            else (202, {"submission": "one", "publication": "1", "attempt": "x"}, None)
        )

    assert deliver(post, b'{"submission":"one"}', sleep=lambda _: None) == 2
    assert calls == [b'{"submission":"one"}'] * 2
    for status in (400, 401, 403, 413, 422, 301, 202):
        calls.clear()
        with pytest.raises(ValueError):
            deliver(
                lambda d, status=status: (calls.append(d) or status, {}, None),
                b'{"submission":"one"}',
            )
        assert len(calls) == 1


@pytest.mark.allow_hosts(["127.0.0.1"])
def test_six_site_https_replay_reconciles_a_lost_ack(tmp_path):
    from simulator.site_replay import run

    result = run(CSV, START, tmp_path / "private", speed=0, lose_first_ack=True)
    assert result["reports"] == 144 and result["attempts"] == 145
    assert result["retries"] == 1 and len(result["energy_mwh"]) == 6
    assert result["simulation"] is True
    assert all(v >= 0 for v in result["energy_mwh"].values())
    assert "BEGIN" not in repr(result)
    assert not list(tmp_path.rglob("*.pem"))


@pytest.mark.allow_hosts(["127.0.0.1"])
def test_https_binds_site_and_checks_suspension_for_every_attempt(tmp_path):
    import ssl

    from simulator.gateways import generate
    from simulator.site_receiver import receiver
    from simulator.site_sender import post

    raw = json.dumps(generate("S01", START, 1)[0]).encode()
    with receiver(lambda: START) as service:
        ctx = ssl.create_default_context(cadata=service.certificate)

        def submit(token):
            return post(service.port, ctx, token, raw)[0]

        with pytest.raises(ssl.SSLCertVerificationError):
            post(service.port, ssl.create_default_context(), "invalid", raw)
        assert submit("invalid") == 401
        assert submit(service.token("S02")) == 403
        token = service.token("S01")
        assert submit(token) == 202
        service.bindings.suspend("sender-s01")
        assert submit(token) == 403
        assert len(service.broker.changes) == 1
        assert token not in repr(service.audit)


def test_retry_budget_and_guidance():
    from simulator.site_sender import deliver

    delays = []
    with pytest.raises(ConnectionError):
        deliver(lambda _: (429, {}, "2"), b'{"submission":"one"}', sleep=delays.append)
    assert delays == [2, 2]
    with pytest.raises(ValueError):
        deliver(lambda _: (429, {}, "60"), b'{"submission":"one"}', sleep=delays.append)
    assert delays == [2, 2]


@pytest.mark.allow_hosts(["127.0.0.1"])
def test_delivery_is_visible_at_each_tick_without_fault_or_archive_data(tmp_path, monkeypatch):
    from services.config.sites import SITES
    from services.intake.delivery import decode
    from simulator import site_replay

    path = tmp_path / "inbox"
    snapshots = []

    def paced(_):
        messages = (path / "receipts.jsonl").read_bytes().splitlines()
        snapshots.append(len(messages))
        assert b"Bearer" not in b"".join(messages)
        if messages:
            receipt = decode(messages[-1])
            assert receipt.producer in SITES
            assert json.loads(receipt.body)["payload"]["end"].startswith("2026-")
            assert b"driver" not in receipt.body and b"forecast" not in receipt.body

    monkeypatch.setattr(site_replay, "sleep", paced)
    summary = site_replay.run(CSV, START, path, speed=60)
    assert snapshots == list(range(0, 144, 6))
    assert summary["reports"] == 144 and summary["retries"] == 0
    assert summary["fallback_site_hours"] == 0
    assert summary["input"] == "synthetic example"
