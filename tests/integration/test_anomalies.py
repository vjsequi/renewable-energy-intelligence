from datetime import timedelta
from decimal import Decimal as D

import pytest

from clients.chat.questions import ask
from clients.mcp.tools import call
from services.calendar import STEP
from services.config.publish import Publisher
from services.config.release import ReleaseGate, defaults
from services.read.grants import Grants, Session
from services.read.maintenance import Schedule, Window
from services.read.pilot import Pilot
from services.read.requests import Admission
from simulator.demo import rebuild


def load(db, start, powers, sun):
    for i, (power, radiation) in enumerate(zip(powers, sun, strict=True)):
        end = start + i * STEP
        db.execute(
            "update raw.attempts set power=? where site='S01' and slot_end=? and power>=0",
            [power, end],
        )
        db.execute(
            "update raw.observations set radiation=? where station='sim-S01' and measured=?",
            [radiation, end],
        )


def exercise(db, clock, evidence, start, *, plan=None, **settings):
    if settings:
        publisher = Publisher(evidence.append, gate=ReleaseGate({"peer"}, "publisher", db=db))
        publisher.publish(
            scope="S01",
            since=start - STEP,
            until=None,
            author="author",
            reviewer="peer",
            actor="publisher",
            settings=defaults("S01") | settings,
            reason="trial",
            impact="exercise independent detector settings",
            parent=None,
        )
    action = "solar_investigations"
    g = Grants(clock)
    g.replace("u", {action: ["S01"], "generation_energy": ["S01"]})
    user = Session("u", True, start + timedelta(days=1))
    pilot = Pilot(db, g, evidence.append, plan=plan, admission=Admission(2000))

    def at(i, delta=timedelta()):
        clock.now = start + i * STEP + delta
        reader = pilot.reader
        ref = reader.query(user, action, path="direct")
        for path in ("direct", "cache"):
            assert reader.query(user, action, path=path) == ref
            for channel in (ask, call):
                assert channel(reader, user, action, path=path) == ref
        with pytest.raises(PermissionError):
            reader.query(user, action, sites=["S02"])
        energy = reader.query(user, "generation_energy")["value"][0]
        return ref["value"][0], energy

    return at


def test_c36_c38_c39_c41_revised_confidence_and_history(dbt_hour, clock, evidence, start):
    db = dbt_hour
    # The writer processes the entire fixture. Stop this trial at the opening
    # so the next unrelated 6 MW sample cannot also resolve every scenario.
    db.execute("delete from raw.expected where site='S01' and slot_end>?", [start + 5 * STEP])
    for mw, expected in [
        ("10", "lower"),
        ("9.9999", "standard"),
        ("0", "lower"),
        ("4.2", "standard"),
    ]:
        load(db, start, [D(mw)] * 6, [400, 440, 480, 520, 560, 600])
        at = exercise(db, clock, evidence, start)
        row, energy = at(5)
        assert energy["reported"] == 6 and energy["energy_mwh"] == D(mw) / 2
        meter = row["warnings"][-1]
        assert meter["type"] == "frozen" and meter["confidence"] == expected
        rebuild(db)
        rebuild(db)
        assert (
            db.sql("""select sensor_confidence,rule_version from fct_anomaly_history
            where detector='frozen' and site='S01' order by sequence desc limit 1""").fetchone()
            == (expected, "v1")
        )
    assert db.sql(
        "select count(*) from fct_anomaly_history where detector='frozen' and site='S01'"
    ).fetchone() == (4,)
    db.execute(
        "update raw.attempts set power=4.32 where site='S01' and slot_end=?", [start + 2 * STEP]
    )
    rebuild(db)
    rebuild(db)
    rows = db.sql(
        "select state,revision,supersedes from fct_anomaly_history where detector='frozen' and site='S01' order by sequence"
    ).fetchall()
    assert [r[0] for r in rows] == ["active"] * 4 + ["withdrawn"]
    assert [r[2] for r in rows] == [None] + [r[1] for r in rows[:-1]]
    assert not exercise(db, clock, evidence, start)(5)[0]["warnings"]


@pytest.mark.parametrize("reason", ["night", "maintenance", "low_light"])
def test_c52_c53_c54_c55_c56_resume(dbt_hour, clock, evidence, start, reason):
    db = dbt_hour
    load(
        db,
        start,
        [2.4] * 6 + [6.2] + [0.96] * 3,
        [400, 440, 480, 520, 560, 600, 800, 124.99 if reason == "low_light" else 125, 125, 125],
    )
    end = start + 7 * STEP
    plan = None
    if reason == "night":
        db.execute("update raw.expected set sun_elevation=0 where site='S01' and slot_end=?", [end])
    if reason == "maintenance":
        plan = Schedule([Window("M", "S01", end - timedelta(seconds=1), end, start, 1)])
    at = exercise(db, clock, evidence, start, plan=plan, factor="0.8", meter_recovery_readings=2)
    open_cases = at(5)[0]["warnings"]
    assert len(open_cases) == 2
    assert [w["progress"] for w in at(6)[0]["warnings"]] == [1, 1]
    row, energy = at(7)
    assert row["calculation"]["exclusion"] == reason
    assert energy["reported"] == 8 and energy["energy_mwh"] == D("21.56") / 12
    assert [w["progress"] for w in row["warnings"]] == [0, 0]
    if reason == "low_light":
        assert row["calculation"]["expected_mw"] == D("0.99992")
    resumed, _ = at(8)
    assert resumed["calculation"]["expected_mw"] == 1
    assert [w["progress"] for w in resumed["warnings"]] == [1, 1]
    assert [w["case_id"] for w in resumed["warnings"]] == [w["case_id"] for w in open_cases]
    assert at(8)[0] == resumed
    assert at(9)[0]["warnings"] == []


def test_c42_c63_c64_strict_overrides(dbt_hour, clock, evidence, start):
    db = dbt_hour
    load(
        db,
        start,
        [2.4] * 6 + [6.46, 6.256] + [6.46] * 3,
        [400, 440, 480, 520, 560, 600] + [800] * 5,
    )
    at = exercise(
        db,
        clock,
        evidence,
        start,
        shortfall_recovery_readings=3,
        recovery_shortfall_fraction="0.08",
        meter_recovery_readings=2,
    )
    first, _ = at(6)
    assert [(w["progress"], w["required"]) for w in first["warnings"]] == [(1, 3), (1, 2)]
    assert first["warnings"][0]["shortfall"] == D("0.05")
    assert at(6)[0] == first
    second, _ = at(7)
    (short,) = second["warnings"]
    assert short["progress"] == 0 and short["shortfall"] == short["below"] == D("0.08")
    assert at(9)[0]["warnings"][0]["progress"] == 2
    assert not at(10)[0]["warnings"]


def test_c51_c53_maintenance_backfill_and_grain(dbt_hour, start, clock, evidence):
    db = dbt_hour
    load(db, start, [2.4] * 12, [400, 440, 480, 520, 560, 600] * 2)
    plan = Schedule([Window("planned", "S01", start - STEP, start + 5 * STEP, start - 2 * STEP, 1)])
    end = start + STEP
    db.execute(
        "create temp table late as select * from raw.attempts where site='S01' and slot_end=?",
        [end],
    )
    db.execute("delete from raw.attempts where site='S01' and slot_end=?", [end])
    db.execute(
        "update raw.expected set absence_proven=true, assessed_at=slot_end+interval '2 minutes' where site='S01' and slot_end=?",
        [end],
    )
    at = exercise(db, clock, evidence, start, plan=plan)
    pending, total = at(5)
    assert not pending["warnings"] and total["reported"] == 5 and total["energy_mwh"] == 1
    db.execute(
        "insert into raw.attempts select * replace (slot_end+interval '27 minutes' as received_at) from late"
    )
    db.execute(
        "insert into raw.attempts select * replace ('again' as attempt_id,slot_end+interval '28 minutes' as received_at) from late"
    )
    at = exercise(db, clock, evidence, start, plan=plan)
    pending, total = at(5)
    assert not pending["warnings"] and total["reported"] == 6 and total["energy_mwh"] == D("1.2")
    assert not at(7)[0]["warnings"]
    assert [w["type"] for w in at(8)[0]["warnings"]] == ["shortfall"]
    assert [w["type"] for w in at(11)[0]["warnings"]] == ["shortfall", "frozen"]
    partial = Schedule(
        [Window("part", "S01", start - 3 * STEP / 5, start + 7 * STEP / 5, start - STEP, 1)]
    )
    at = exercise(db, clock, evidence, start, plan=partial)
    assert [at(i)[0]["calculation"]["exclusion"] for i in range(4)] == ["maintenance"] * 3 + [None]
    assert not at(4)[0]["warnings"] and len(at(5)[0]["warnings"]) == 1


def test_c54_midpoint_zeros(dbt_hour, start, clock, evidence):
    db = dbt_hour
    load(db, start, [0] * 12, [600, 600, 0, 0, 0, 124.99, 125, 165, 205, 245, 285, 325])
    db.execute(
        "update raw.expected set sun_elevation=-0.001 where site='S01' and slot_end between ? and ?",
        [start + 2 * STEP, start + 4 * STEP],
    )
    at = exercise(db, clock, evidence, start, factor="0.80")
    assert not at(5)[0]["warnings"] and not at(7)[0]["warnings"]
    assert len(at(8)[0]["warnings"]) == 1
    final, energy = at(11)
    assert final["warnings"][1]["confidence"] == "lower"
    assert energy["energy_mwh"] == 0 and energy["reported"] == 12


def test_c65_reviewed_factor_and_clamp(dbt_hour, start, clock, evidence):
    for power, kwh, count in [(8.1, 2025, 0), (8, 2000, 1)]:
        load(dbt_hour, start, [power] * 3, [1200] * 3)
        row, energy = exercise(dbt_hour, clock, evidence, start)(2)
        assert energy["reported"] == 3 and energy["energy_mwh"] * 1000 == kwh
        assert row["calculation"]["uncapped_mw"] == D("10.2")
        assert row["calculation"]["expected_mw"] == 10
        assert len(row["warnings"]) == count
    load(dbt_hour, start, [8] * 3, [1200, 1200, 1250])
    at = exercise(dbt_hour, clock, evidence, start, factor="0.80")
    assert at(1)[0]["calculation"]["expected_mw"] == D("9.6")
    assert at(2)[0]["calculation"]["expected_mw"] == 10


def test_c67_switch_and_withdrawal(dbt_hour, start, clock, evidence):
    db = dbt_hour
    load(db, start, [2.4] * 6, [400] * 3 + [600] * 3)
    Publisher(evidence.append, gate=ReleaseGate({"peer"}, "publisher", db=db)).publish(
        scope="S01",
        since=start + 2 * STEP,
        until=None,
        author="author",
        reviewer="peer",
        actor="publisher",
        settings=defaults("S01") | {"station": "sim-S02"},
        reason="station trial",
        impact="break both windows",
        parent=None,
    )
    at = exercise(db, clock, evidence, start)
    row, total = at(5)
    assert total["energy_mwh"] == D("1.2") and total["reported"] == 6
    assert [w["type"] for w in row["warnings"]] == ["shortfall"]
    assert [h["state"] for h in row["history"]] == ["active", "pending", "active"]
    assert len({h["case_id"] for h in row["history"]}) == 1
    db.execute(
        "insert into raw.observations select * replace ('invalid' as quality,2 as revision) from raw.observations where station='sim-S01' and measured=?",
        [start + 2 * STEP],
    )
    db.execute(
        "insert into raw.observations select * from raw.observations where station='sim-S01' and measured=? and revision=1",
        [start + 2 * STEP],
    )
    revised = exercise(db, clock, evidence, start)
    assert not revised(2)[0]["warnings"]
    assert revised(5)[1] == total


@pytest.mark.parametrize(
    ("patch", "first"),
    [
        ({}, 2),
        ({"min_expected_fraction": "0.11"}, None),
        ({"opening_shortfall_fraction": "0.21"}, None),
        ({"opening_readings": 4}, 3),
    ],
)
def test_c45_c46_opening_switches(dbt_hour, start, clock, evidence, patch, first):
    db = dbt_hour
    load(db, start, [0.8] * 4, [125] * 4)
    db.execute(
        "insert into raw.attempts select * replace ('again' as attempt_id) from raw.attempts where site='S01' and slot_end=?",
        [start + STEP],
    )
    at = exercise(db, clock, evidence, start, factor="0.8", **patch)
    assert not at(1)[0]["warnings"]
    for i in (2, 3):
        row, _ = at(i)
        assert bool(row["warnings"]) == (first is not None and i >= first)
        if row["warnings"]:
            assert row["warnings"][0]["shortfall"] == D("0.2")
    if not patch:
        for middle, sun in [(0.79, 124.99), (0.8001, 125)]:
            load(db, start, [0.8, middle, 0.8], [125, sun, 125])
            assert not exercise(db, clock, evidence, start)(2)[0]["warnings"]


@pytest.mark.parametrize(
    ("patch", "values", "last"),
    [
        ({}, [6.46, 6.12, 6.1201, 6.46], 4),
        ({}, [6.46, 6.46, 6.8, 6.8], 2),
        ({"recovery_shortfall_fraction": "0.05"}, [6.46, 6.46, 6.8, 6.8], 4),
        ({"shortfall_recovery_readings": 3}, [6.46, 6.46, 6.8, 6.8], 3),
    ],
)
def test_c47_c48_recovery_switches(dbt_hour, start, clock, evidence, patch, values, last):
    load(dbt_hour, start, [5.44] * 3 + values, [800] * 7)
    at = exercise(dbt_hour, clock, evidence, start, **patch)
    for i in range(1, 5):
        row, _ = at(2 + i)
        assert bool(row["warnings"]) == (i < last)
    assert [t["at"] for t in row["history"] if t["state"] == "resolved"] == [
        start + (2 + last) * STEP
    ]


def test_c43_c44_review_and_replay(dbt_hour, start, clock, evidence):
    db = dbt_hour
    load(db, start, [5.44] * 12, [800] * 12)
    at = exercise(db, clock, evidence, start)
    row, total = at(2)
    assert row["warnings"][0]["shortfall"] == D("0.20")
    assert row["calculation"]["expected_mw"] == D("6.8")
    at = exercise(db, clock, evidence, start, factor="0.80")
    revised, total_after = at(2)
    assert total == total_after and total["energy_mwh"] == D("1.36")
    assert revised["calculation"]["expected_mw"] == D("6.4")
    assert revised["calculation"]["shortfall_fraction"] == D("0.15")
    assert not revised["warnings"]


def test_c61_c63_expiry_and_late_assessment(dbt_hour, start, clock, evidence):
    db = dbt_hour
    load(db, start, [4.624] * 3 + [6.46] * 2, [800] * 5)
    expired = start + 3 * STEP
    db.execute(
        "delete from raw.observations where station='sim-S01' and measured>? and measured<=?",
        [start, expired],
    )
    db.execute(
        "update raw.expected set assessed_at=slot_end+interval '1 second' where site='S01' and slot_end=?",
        [expired],
    )
    at = exercise(db, clock, evidence, start)
    old = at(2)[0]["warnings"][0]
    assert old["shortfall"] == D("0.32")
    state = at(3, timedelta(seconds=1))[0]
    assert state["calculation"]["actual_mw"] == D("6.46")
    pending = state["warnings"][0]
    assert pending["case_id"] == old["case_id"] and pending["shortfall"] is None
    assert pending["pending_since"] == expired + timedelta(microseconds=1)
    assert pending["last_valid_assessment_at"] == expired - STEP
    assert pending["last_shortfall_fraction"] == D("0.32")
    assert at(3, timedelta(seconds=1))[0] == state
    db.execute(
        "insert into raw.observations values ('sim-S01',?,?,800,'original-valid','late',1)",
        [expired, expired + timedelta(minutes=1)],
    )
    db.execute(
        "update raw.expected set assessed_at=slot_end+interval '1 minute' where site='S01' and slot_end=?",
        [expired],
    )
    revised = exercise(db, clock, evidence, start)
    new = revised(3, timedelta(minutes=1))[0]["warnings"][0]
    assert new["pending_since"] == pending["pending_since"]
    assert new["progress"] == 1 and new["shortfall"] == D("0.05")
    assert new["next_assessment_at"] == expired + STEP
    assert not revised(4)[0]["warnings"]


def test_c62_coexisting_pending_reasons(dbt_hour, start, clock, evidence):
    db = dbt_hour
    load(db, start, [2.4] * 8 + [5.1], [400, 440, 480, 520, 560, 600, 600, 600, 600])
    base = start + 5 * STEP
    since = base + timedelta(minutes=2)
    plan = Schedule([Window("M", "S01", since, base + 2 * STEP, start, 1)])
    db.execute("delete from raw.attempts where site='S01' and slot_end=?", [base + STEP])
    at = exercise(db, clock, evidence, start, plan=plan)
    assert len(at(5)[0]["warnings"]) == 2
    db.execute(
        "update raw.expected set absence_proven=true,assessed_at=slot_end+interval '2 minutes' where site='S01' and slot_end=?",
        [base + STEP],
    )
    at = exercise(db, clock, evidence, start, plan=plan)
    a, b = at(6, timedelta(minutes=2))[0]["warnings"]
    for w in (a, b):
        assert w["pending_since"] == since and w["last_valid_assessment_at"] == base
        assert set(w["reasons"]) == {"maintenance", "missing"}
        assert w["next_assessment_at"] == base + 3 * STEP
    assert a["last_shortfall_fraction"] == D("2.7") / D("5.1")
    assert "last_shortfall_fraction" not in b and b["frozen_mw"] == D("2.4")
    assert len(at(7)[0]["warnings"]) == 2
    (short,) = at(8)[0]["warnings"]
    assert short["pending_since"] == since and short["shortfall"] == 0 and short["progress"] == 1


@pytest.mark.parametrize(("settings", "until"), [({}, 6), ({"meter_recovery_readings": 2}, 7)])
def test_c38_c42_meter_clearance(dbt_hour, start, clock, evidence, settings, until):
    load(dbt_hour, start, [2.4] * 6 + [5.1] * 2, [400, 440, 480, 520, 560, 600, 600, 600])
    at = exercise(dbt_hour, clock, evidence, start, **settings)
    assert len(at(5)[0]["warnings"]) == 2
    first = at(6)[0]
    assert len(first["warnings"]) == (1 if until == 6 else 2) and at(6)[0] == first
    final = at(7)[0]
    assert not final["warnings"]
    assert {t["type"]: t["at"] for t in final["history"] if t["state"] == "resolved"} == {
        "shortfall": start + 7 * STEP,
        "frozen": start + until * STEP,
    }


@pytest.mark.parametrize(
    "change", ["night", "missing", "maintenance", "quality", "flat", "increment", "range", "count"]
)
def test_c36_c37_c40_window_false_alarms(dbt_hour, start, clock, evidence, change):
    db = dbt_hour
    load(
        db, start, [4.2] * 7, [400] * 7 if change == "flat" else [400, 440, 480, 520, 560, 600, 400]
    )
    middle = start + 2 * STEP
    settings = {}
    if change == "night":
        db.execute(
            "update raw.expected set sun_elevation=-0.001 where site='S01' and slot_end=?", [middle]
        )
    if change == "missing":
        db.execute("delete from raw.attempts where site='S01' and slot_end=?", [middle])
        db.execute(
            "update raw.expected set absence_proven=true,assessed_at=slot_end+interval '2 minutes' where site='S01' and slot_end=?",
            [middle],
        )
    if change == "maintenance":
        settings["plan"] = Schedule([Window("M", "S01", middle - STEP, middle, start, 1)])
    if change == "quality":
        db.execute(
            "update raw.observations set quality='invalid' where station='sim-S01' and measured=?",
            [middle],
        )
    if change == "increment":
        db.execute("update raw.attempts set power=4.2001 where site='S01' and slot_end=?", [middle])
    if change == "range":
        settings["min_radiation_range_w_m2"] = 201
    if change == "count":
        settings["consecutive_readings"] = 7
    at = exercise(db, clock, evidence, start, **settings)
    assert not at(5)[0]["warnings"]
    assert bool(at(6)[0]["warnings"]) == (change == "count")


def test_c13_c56_late_reading_keeps_its_daylight_and_weather(dbt_hour, start, clock, evidence):
    db = dbt_hour
    load(db, start, [2.4] * 6, [800, 400, 600] * 2)
    for i, angle in enumerate([-0.001, 0, 0.001, 0.001, 0, -0.001]):
        end = start + i * STEP
        db.execute(
            "update raw.expected set sun_elevation=?,assessed_at=? where site='S01' and slot_end=?",
            [angle, end + timedelta(minutes=13), end],
        )
        db.execute(
            "update raw.attempts set received_at=? where site='S01' and slot_end=?",
            [end + timedelta(minutes=13), end],
        )
    g = Grants(clock)
    op = "solar_investigations"
    g.replace("u", {op: ["S01"]})
    user = Session("u", True, start + timedelta(days=1))
    clock.now = start + 10 * STEP
    pilot = Pilot(db, g, evidence.append, admission=Admission(2000))
    for i, eligible in enumerate([False, False, True, True, False, False]):
        end = start + i * STEP
        result = pilot.reader.query(user, op, end=end, path="direct")
        for adapter in (ask, call):
            assert result == adapter(pilot.reader, user, op, end=end)
        detail = result["value"][0]["calculation"]
        assert detail["observed_at"] == end
        assert detail["radiation_w_m2"] == [800, 400, 600][i % 3]
        assert detail["daylight"] == eligible
        assert detail["assessed_at"] == end + timedelta(minutes=13)
        assert detail["exclusion"] == (None if eligible else "night")
    pilot.close()
