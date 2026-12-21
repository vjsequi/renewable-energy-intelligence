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
            "update raw.observations set radiation=? where station='m19027' and measured=?",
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

    def at(i):
        clock.now = start + i * STEP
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
