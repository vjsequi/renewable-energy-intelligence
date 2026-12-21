from datetime import UTC, datetime, timedelta
from decimal import Decimal as D

import pytest

from clients.chat.questions import ask
from clients.dashboard.render import snapshot
from clients.mcp.tools import call
from services.calendar import STEP
from services.read.grants import Grants, Session
from services.read.maintenance import Schedule, Window
from services.read.requests import Admission

OP = "solar_investigations"
ALL = ["S01", "S02", "S03"]
END = datetime(2026, 12, 19, 10, tzinfo=UTC)


def service(db, clock, evidence):
    from services.read.pilot import Pilot

    clock.now = END
    grants = Grants(clock)
    users = []
    for name, scope in [("manager", ALL), ("operator", ALL[:2])]:
        grants.replace(
            name, {action: scope for action in (OP, "generation_overview", "generation_energy")}
        )
        users.append(Session(name, True, END + timedelta(days=1)))
    pilot = Pilot(db, grants, evidence.append, admission=Admission(2000))
    return pilot, *users


def channels(reader, user, **options):
    ref = reader.query(user, OP, path="direct", **options)
    for path in ["cache", "direct"]:
        for run in (ask, call):
            result = run(reader, user, OP, path=path, **options)
            assert result["value"] == ref["value"]
            assert result["version"] == ref["version"]
    return ref


def test_c57_scopes_pagination_and_history(dbt_hour, clock, evidence):
    db = dbt_hour
    db.execute("update raw.observations set radiation=800")
    for site, n, mw in zip(ALL, (9, 4, 3), ("4.76", "5.712", "2.992"), strict=True):
        db.execute(
            "update raw.attempts set power=case when slot_end>? then ? else 7 end where site=? and power>=0",
            [END - n * STEP, D(mw), site],
        )
    pilot, m, op = service(db, clock, evidence)
    reader = pilot.reader
    manager = channels(reader, m)
    assert [
        (r["site"], r["warnings"][0]["shortfall"], r["warnings"][0]["duration_minutes"])
        for r in manager["value"]
    ] == [("S03", D(".45"), 15), ("S01", D(".3"), 45), ("S02", D(".3"), 20)]
    page = channels(reader, op, page_size=1)
    assert page["total"] == 2 and page["value"][0]["site"] == "S01" and "S03" not in repr(page)
    assert (
        channels(reader, op, page_size=1, page_token=page["next_page"])["value"][0]["site"] == "S02"
    )
    tie = END - 4 * STEP
    db.execute(
        "update raw.attempts set power=7 where site='S01' and slot_end<=? and power>=0", [tie]
    )
    pilot.refresh()
    assert [r["site"] for r in channels(reader, m)["value"]] == ["S03", "S01", "S02"]
    db.execute(
        "update raw.attempts set power=4.76 where site='S01' and slot_end>?", [END - 9 * STEP]
    )
    pilot.refresh()
    # Reacquire the first page at the restored, identical revision.
    page = channels(reader, op, page_size=1)
    ref = manager["value"][0]["calculation"]["evidence"]
    with pytest.raises(PermissionError):
        reader.query(op, OP, sites=["S03"], evidence=ref)
    db.execute("update raw.attempts set power=5.7119 where site='S02' and slot_end=?", [END])
    pilot.refresh()
    assert [r["site"] for r in channels(reader, m)["value"]] == ["S03", "S02", "S01"]
    with pytest.raises(PermissionError):
        reader.query(op, OP, page_size=1, page_token=page["next_page"])
    minute = channels(reader, op, end=(END - STEP).isoformat())["value"][0]["calculation"]
    assert minute["slot_end"] == END - STEP
    older = reader.query(op, "generation_overview", end=END - STEP, technology="solar")
    assert older["value"]["end"] == END - STEP and older["value"]["reported"] == 2
    for grain in ("day", "hour"):
        energy = reader.query(
            op, "generation_energy", from_day="2026-12-19", to_day="2026-12-19", grain=grain
        )
        assert (
            energy["value"][0]["reported"] == 24 and energy["value"][0]["coverage_percent"] == 100
        )
    with pytest.raises(ValueError):
        reader.query(
            op, "generation_energy", from_day="2026-11-18", to_day="2026-12-19", grain="hour"
        )


def test_c58_c61_c62_c66_all_channels(dbt_hour, clock, evidence):
    from simulator.portfolio import scenario

    plan = scenario(dbt_hour)
    pilot, m, op = service(dbt_hour, clock, evidence)
    pilot.refresh(plan)
    reader = pilot.reader
    result = channels(reader, m)
    assert [(x["site"], x["group"]) for x in result["value"]] == [
        ("S01", 1),
        ("S02", 2),
        ("S03", 3),
    ]
    both, meter, pending = result["value"]
    assert len(both["warnings"]) == 2 and meter["warnings"][0]["confidence"] == "lower"
    w = pending["warnings"][0]
    assert w["shortfall"] is None and w["last_shortfall_fraction"] is not None
    assert pending["calculation"]["actual_mw"] is not None
    html = snapshot(result)
    for word in (
        "Historical",
        "How was this calculated?",
        "Maintenance",
        "SIM-S01",
        "W/m²",
        "output limit",
        "Pending reassessment",
    ):
        assert word in html
    assert "S03" not in snapshot(channels(reader, op))
    original = both["calculation"]
    old = original["evidence"]
    new = Window("new", "S01", END + timedelta(minutes=2), END + 2 * STEP, END, 1)
    pilot.refresh(Schedule([*plan.records, new]))
    clock.now = new.start
    paused = channels(reader, op, sites=["S01"])["value"][0]
    assert all(
        w["state"] == "pending" and w["pending_since"] == new.start for w in paused["warnings"]
    )
    historical = channels(reader, op, sites=["S01"], evidence=old)["value"][0]
    assert historical["calculation"] == original and historical["historical"]
    reader.grants.replace("operator", {OP: ["S02"]})
    with pytest.raises(PermissionError):
        reader.query(op, OP, sites=["S01"], evidence=old)


def test_c65_c66_c67_c81_sample_versions_and_clear_details(dbt_hour, clock, evidence):
    db = dbt_hour
    db.execute("update raw.attempts set power=5.44 where site='S01' and power>=0")
    db.execute(
        "update raw.observations set radiation=case when measured=? then 300 else 800 end where station='sim-S01'",
        [END - 2 * STEP],
    )
    db.execute("delete from raw.observations where station='sim-S01' and measured=?", [END - STEP])
    pilot, _m, op = service(db, clock, evidence)

    def single():
        return channels(pilot.reader, op, sites=["S01"])["value"][0]

    card = single()
    assert card["integrity_notices"][0]["delta"] == 500
    assert card["calculation"]["shortfall_fraction"] == D(".2")
    old = card["calculation"]["evidence"]
    db.execute(
        """insert into raw.observations select station,measured,first_seen+interval '1 minute',640,quality,sample_id,2 from raw.observations where station='sim-S01' and measured=?""",
        [END],
    )
    clock.now += timedelta(minutes=1)
    pilot.refresh()
    corrected = single()
    assert corrected["calculation"]["expected_mw"] == D("5.44")
    assert corrected["calculation"]["evidence"] != old
    assert not corrected["integrity_notices"]
    db.execute("update raw.observations set quality='withdrawn' where revision=2")
    pilot.refresh()
    unavailable = single()
    assert unavailable["calculation"]["shortfall_fraction"] is None
    assert unavailable["calculation"]["exclusion"] == "invalid"
    assert unavailable["calculation"]["actual_mw"] == D("5.44")
    db.execute("update raw.observations set radiation=1200, quality='original-valid'")
    db.execute("update raw.attempts set power=8.1 where site='S01' and power>=0")
    pilot.refresh()
    clear = single()
    assert clear["group"] is None and clear["calculation"]["uncapped_mw"] == D("10.2")
    assert clear["calculation"]["expected_mw"] == 10
    assert clear["calculation"]["shortfall_fraction"] == D(".19")
    assert "Capped" in snapshot({"value": [clear]})


def test_dashboard_scoped_file_and_http_contract(dbt_hour):
    from simulator.portfolio import dashboard, prepare, response

    pilot, user = prepare(dbt_hour, "operator")
    try:
        page = dashboard(pilot, user)
        assert "S01" in page and "S02" in page and "S03" not in page
        assert "connect-src 'none'" in page and "unsafe-inline" not in page
        assert "Show all" in page and "How was this calculated?" in page
        for request, status in [
            (b'{"query":"solar_investigations"}', 200),
            (b'{"query":"solar_investigations","sites":["S03"]}', 403),
            (b'{"query":"generation_energy","sql":"test"}', 403),
            (b'{"query":"solar_investigations","query":"generation_energy"}', 400),
            (b"[]", 403),
            (b"{", 400),
            (b"x" * 16385, 413),
        ]:
            code, data = response(pilot, user, request)
            assert code == status and b"S03" not in data and b"Traceback" not in data
    finally:
        pilot.close()


def test_c59_c60_group_ties_and_dispute(dbt_hour, clock, evidence):
    from services.evidence.integrity import Notices

    db = dbt_hour
    for site, station, n, mw in zip(
        ALL, ["sim-S01", "sim-S02", "sim-S03"], [6, 12, 8], [4.2, 12, 4], strict=True
    ):
        db.execute(
            "update raw.attempts set power=? where site=? and slot_end>? and power>=0",
            [mw, site, END - n * STEP],
        )
        db.execute(
            "update raw.observations set radiation=case when minute(measured)%10=0 then 600 else 400 end where station=?",
            [station],
        )
    pilot, m, op = service(db, clock, evidence)
    notices = pilot.notices = Notices(evidence.append)
    result = channels(pilot.reader, m)
    assert [r["site"] for r in result["value"]] == ["S03", "S01", "S02"]
    assert {r["group"] for r in result["value"]} == {2}
    db.execute("update raw.attempts set power=6 where site='S03' and slot_end<=?", [END - 6 * STEP])
    pilot.refresh()
    assert [r["site"] for r in channels(pilot.reader, m)["value"]] == ["S01", "S03", "S02"]
    ref = notices.set("S03", "disputed", "report")
    with pytest.raises(ConnectionError):
        pilot.reader.query(m, OP, known_version=result["version"])
    assert channels(pilot.reader, op)["total"] == 2
    notices.set("S03", "cleared", "independent", ref)
    assert channels(pilot.reader, m)["version"] != result["version"]
    # Start all three runs early enough to open the cases before maintenance.
    db.execute(
        "update raw.attempts set power=case when site='S01' then 4.2 when site='S02' then 12 else 4 end where power>=0"
    )
    pilot.refresh(
        Schedule(
            [
                Window(s, s, END - timedelta(minutes=n), END + STEP, END - 12 * STEP, 1)
                for s, n in zip(ALL, (2, 22, 10), strict=True)
            ]
        )
    )
    rows = channels(pilot.reader, m)["value"]
    assert [r["site"] for r in rows] == ["S02", "S03", "S01"]
    assert [r["warnings"][0]["pending_minutes"] for r in rows] == [22, 10, 2]
    assert [r["site"] for r in channels(pilot.reader, op)["value"]] == ["S02", "S01"]
    pilot.close()


def test_manager_file_uses_the_same_grant_revision_as_the_cli(dbt_hour):
    from pathlib import Path

    from simulator.portfolio import dashboard, prepare

    pilot, user = prepare(dbt_hour, "manager")
    try:
        stored = Path("examples/solar-investigations.html").read_text()
        assert dashboard(pilot, user) == stored
        pilot.reader.grants.replace("operator", {OP: ALL[:2]})
        assert dashboard(pilot, user) != stored
    finally:
        pilot.close()


def test_c58_group_changes_and_history(dbt_hour, clock, evidence, start):
    db = dbt_hour
    for site, station, mw in zip(
        ALL, ["sim-S01", "sim-S02", "sim-S03"], [2.4, 12, 3.2], strict=True
    ):
        db.execute("update raw.attempts set power=? where site=? and power>=0", [mw, site])
        for i in range(9):
            radiation = 800 if site == "S03" else 400 + i * 40 if i < 6 else 300
            db.execute(
                "update raw.observations set radiation=? where station=? and measured=?",
                [radiation, station, start + i * STEP],
            )
    db.execute(
        "update raw.attempts set power=2.55 where site='S01' and slot_end=?", [start + 8 * STEP]
    )
    db.execute(
        "insert into raw.attempts select * replace ('retry' as attempt_id) from raw.attempts where site='S01' and slot_end=?",
        [start + 6 * STEP],
    )
    pilot, m, op = service(db, clock, evidence)
    pilot.refresh(Schedule([Window("M", "S03", start + 3 * STEP, END, start, 1)]))

    def groups(n):
        clock.now = start + n * STEP
        rows = channels(pilot.reader, m)["value"]
        own = channels(pilot.reader, op)["value"]
        assert [x for x in rows if x["site"] != "S03"] == own
        page = channels(pilot.reader, op, page_size=1)
        assert page["value"] == own[:1]
        return rows

    initial = groups(5)
    assert [(r["site"], r["group"]) for r in initial] == [("S01", 1), ("S02", 2), ("S03", 3)]
    case = initial[0]["warnings"][1]["case_id"]
    assert pilot.reader.query(op, "generation_energy", sites=["S01"])["value"][0][
        "energy_mwh"
    ] == D("1.2")
    first = groups(6)[0]
    assert first["group"] == 1 and first["warnings"][0]["progress"] == 1
    assert groups(6)[0] == first
    recovered = groups(7)
    assert [(r["site"], r["group"]) for r in recovered] == [("S01", 2), ("S02", 2), ("S03", 3)]
    assert recovered[0]["warnings"][0]["case_id"] == case
    assert [r["site"] for r in groups(8)] == ["S02", "S03"]
    history = channels(pilot.reader, op, sites=["S01"])["value"][0]["history"]
    assert [(r["type"], r["at"]) for r in history if r["state"] == "resolved"] == [
        ("shortfall", start + 7 * STEP),
        ("frozen", start + 8 * STEP),
    ]
    pilot.close()


def test_dashboard_subset_restricts_energy_and_cards_together(dbt_hour):
    from simulator.portfolio import dashboard, prepare

    pilot, user = prepare(dbt_hour, "operator")
    try:
        # Wider grants on other queries must not change the overview population.
        pilot.reader.grants.replace(
            user.subject,
            {"generation_overview": ["S01"], "generation_energy": ALL[:2], OP: ALL[:2]},
        )
        html = dashboard(pilot, user)
        assert "S02" not in html and "Alcázar de San Juan" not in html
        assert "<strong>4.2 MWh</strong>" in html and "<strong>1 / 1</strong>" in html
        assert 'class="tech-filter"' not in html
    finally:
        pilot.close()
