from datetime import timedelta
from decimal import Decimal

import duckdb
import pytest


@pytest.fixture
def warehouse(tmp_path):
    with duckdb.connect(str(tmp_path / "scoped.duckdb")) as db:
        db.execute("set TimeZone='UTC'")
        db.execute("""create table fct_slots(site varchar,slot_end timestamp,power_mw decimal(24,9),
                  disputed boolean, processing boolean, absence_proven boolean, assessed_at timestamp)""")
        db.execute("""create table stg_receipts(site varchar,slot_end timestamp,
                  attempt_id varchar,rejection varchar)""")
        yield db


def test_c02_no_data_zero_and_outdated_values(warehouse, start, clock, fixture):
    from services.read.overview import overview

    sites = fixture["sites"]
    due = start + timedelta(minutes=2)
    for site in sites:
        warehouse.execute(
            "insert into fct_slots values (?,?,null,false,false,true,?)", [site, start, due]
        )
    empty = overview(warehouse, sites)
    assert empty["status"] == "No data" and empty["mw"] is None
    assert empty["reported"] == 0 and empty["expected"] == 6
    assert empty["missing"] == sites
    assert empty["previous"] == {"label": "No previous reading", "mw": None, "end": None}

    earlier = start - timedelta(minutes=5)
    warehouse.execute(
        "insert into fct_slots values ('S01',?,4.2,false,false,false,?)", [earlier, earlier]
    )
    prior = overview(warehouse, sites)
    assert prior["mw"] is None and prior["previous"]["mw"] == Decimal("4.2")
    assert prior["previous"]["label"] == "Outdated"
    assert prior["previous"]["end"] == earlier
    assert prior["sites"][0]["previous"] == prior["previous"]
    assert overview(warehouse, ["S02"])["previous"] == empty["previous"]
    warehouse.execute("update fct_slots set power_mw=0 where slot_end=?", [start])
    zero = overview(warehouse, sites)
    assert zero["mw"] == 0 and zero["reported"] == 6 and zero["status"] == "Complete"
    assert zero["missing"] == [] and zero["previous"] is None


def test_c76_three_paths_and_cached_scope(dbt_hour, start, clock, tmp_path, fixture, evidence):
    from analytics.fixture import stage_generation
    from clients.chat.questions import ask
    from clients.dashboard.render import snapshot
    from clients.mcp.tools import call
    from services.intake.monitor import Monitor
    from services.read.grants import Grants, Session
    from services.read.overview import MonitoredOverview
    from services.read.query import Reader
    from services.summary.publish import Cache

    warehouse = dbt_hour

    path = tmp_path / "progress.sqlite"
    sites = fixture["sites"]
    delayed, payload = opening(path, warehouse, start, clock, sites)
    monitor = Monitor(path, clock)
    checked = monitor.check_grace()
    assert checked.states["S01"] == "Processing"
    assert checked.states["S02"] == "Unavailable"
    assert checked.states["W01"] == "Delayed"
    user = Session("operator", True, start + timedelta(days=1))
    grants = Grants(clock)
    grants.replace("operator", {"generation_overview": sites})
    release = [1]
    port = MonitoredOverview(warehouse, monitor, clock, lambda _: release[0])
    reader = Reader(grants, port.select, Cache(), evidence.append, port.revision, port.deadline)
    action = "generation_overview"

    def read():
        direct = reader.query(user, action, path="direct")
        assert direct == ask(reader, user, action) == call(reader, user, action)
        return direct

    initial = read()
    value = initial["value"]
    assert value["mw"] == 18 and value["reported"] == 3 and value["expected"] == 6
    assert value["status"] == "Partial"
    assert value["missing"] == ["S02"] and value["processing"] == ["S01"]
    assert value["delayed"] == ["W01"]
    page = snapshot({"overview": value, "value": [], "scope": sites})
    assert "Processing" in page and "Delayed" in page and "Unavailable" in page

    clock.now += timedelta(seconds=1)
    monitor.receive("instance-W01", delayed.close())
    changed = reader.query(user, action, known_version=initial["version"])
    assert changed["value"]["missing"] == ["S02", "W01"]
    assert changed["version"] != initial["version"]
    assert monitor.check_grace() == checked
    clock.now += timedelta(seconds=45)
    stage_generation(warehouse, payload)
    release[0] += 1
    current = read()
    assert current["value"]["mw"] == 22 and current["value"]["reported"] == 4
    assert not current["value"]["processing"]
    assert current["value"]["missing"] == ["S02", "W01"]
    for channel in ("dashboard", "chat", "mcp"):
        result = monitor.witness("S01", "a", channel)
        assert result.due == start + timedelta(seconds=165)
        assert result.missed and result.visible == start + timedelta(seconds=166)
    clock.now += timedelta(seconds=4)
    assert Monitor(path, clock).witness("S01", "a", "chat") == result

    grants.replace("operator", {"generation_overview": ["S01"]})
    private = read()
    assert private["value"]["mw"] == 4 and private["value"]["expected"] == 1
    assert all(s not in repr(private) for s in sites if s != "S01")
    with pytest.raises(PermissionError):
        reader.query(user, action, sites=["S02"])


def test_c03_stale_cache_crossing_grace(warehouse, clock, start, tmp_path, evidence):
    from services.intake.monitor import Monitor
    from services.read.grants import Grants, Session
    from services.read.overview import MonitoredOverview
    from services.read.query import Reader
    from services.summary.publish import Cache

    monitor = Monitor.create(tmp_path / "check.sqlite", clock, start, {"S01": ["one"]})
    window = monitor.start("one")
    warehouse.execute(
        "insert into fct_slots values ('S01',?,null,false,false,false,?)", [start, start]
    )
    clock.now += timedelta(seconds=119)
    grants = Grants(clock)
    user = Session("u", True, start + timedelta(hours=1))
    grants.replace("u", {"generation_overview": ["S01"]})
    service = MonitoredOverview(warehouse, monitor, clock, lambda _: "same")
    reader = Reader(
        grants, service.select, Cache(), evidence.append, service.revision, service.deadline
    )
    args = user, "generation_overview"
    pending = reader.query(*args)
    assert pending["value"]["status"] == "Awaiting report"
    assert pending["next_change"] == start + timedelta(minutes=2)
    clock.now = pending["next_change"]
    unknown = reader.query(*args, known_version=pending["version"])
    assert unknown["value"]["status"] == "Delayed"
    monitor.receive("one", window.close())
    assert reader.query(*args, known_version=unknown["version"])["value"]["status"] == "No data"


def opening(path, db, start, clock, sites):
    """Replace just the first slot in the isolated dbt fixture with a controlled race."""
    import json

    from analytics.fixture import stage_generation
    from services.intake.accept import Intake
    from services.intake.delivery import Publisher
    from services.intake.identity import Bindings
    from services.intake.monitor import Monitor
    from simulator.delivery import TOPIC, FixtureBroker

    db.execute("delete from raw.attempts where slot_end=?", [start])
    roster = {s: ["instance-" + s] for s in sites}
    monitor = Monitor.create(path, clock, start, roster)
    windows = {s: monitor.start("instance-" + s) for s in sites}
    broker = FixtureBroker(clock)
    senders = Bindings("test", {s: (s, "generation") for s in sites})
    evidence = []
    for site in ("S03", "W02", "W03", "S01"):
        intake = Intake(
            clock,
            lambda principal: (principal, "test"),
            senders,
            Publisher(broker, TOPIC),
            evidence.append,
            window=windows[site],
        )
        if site == "S01":
            clock.now += timedelta(seconds=105)
        raw = json.dumps(
            {
                "kind": "generation",
                "schema": 1,
                "submission": "a",
                "payload": {
                    "site": site,
                    "scenario": "race",
                    "end": start.isoformat(),
                    "power_mw": 4 if site == "S01" else 6,
                },
            }
        ).encode()
        assert intake.accept(site, raw)[0] == 202
        monitor.observe(broker.changes[-1])
        if site != "S01":
            stage_generation(db, broker.warehouse[-1][3])
    clock.now = start + timedelta(minutes=2)
    for site, window in windows.items():
        if site != "W01":
            monitor.receive("instance-" + site, window.close())
    return windows["W01"], broker.warehouse[-1][3]


def test_dashboard_distinguishes_previous_and_pending_corrections(start):
    from clients.dashboard.render import snapshot

    def render(previous):
        return snapshot(
            {
                "value": [],
                "overview": {
                    "end": start,
                    "status": "Partial",
                    "sites": [
                        {"site": "S01", "status": "Unavailable", "mw": None, "previous": previous},
                        {"site": "S02", "status": "Reported", "mw": 0, "pending_revision": True},
                    ],
                },
            }
        )

    page = render({"label": "Outdated", "mw": 4.2, "end": start - timedelta(minutes=5)})
    assert "Outdated" in page and "4.2 MW" in page and "10:00 +0100" in page
    assert "0 MW" in page and "Revision pending" in page
    assert "No previous reading" in render(
        {"label": "No previous reading", "mw": None, "end": None}
    )


def test_confirmed_rejection_pending_correction_and_ambiguous_order(warehouse, start):
    from services.intake.monitor import Snapshot
    from services.read.overview import overview

    due = start + timedelta(seconds=120)
    warehouse.execute(
        "insert into fct_slots values ('S01',?,4.2,false,false,false,?)", [start, due]
    )
    state = Snapshot(
        start, {"S01": "Processing"}, {"S01": frozenset({"correction"})}, {}, frozenset({"S01"})
    )
    result = overview(warehouse, ["S01"], state)
    assert result["mw"] == Decimal("4.2") and result["sites"][0]["pending_revision"]
    warehouse.execute(
        "insert into stg_receipts values ('S01',?,'correction','invalid power')", [start]
    )
    assert not overview(warehouse, ["S01"], state)["sites"][0]["pending_revision"]
    warehouse.execute("update fct_slots set power_mw=null")
    assert overview(warehouse, ["S01"], state)["missing"] == ["S01"]
    warehouse.execute("update stg_receipts set rejection='ambiguous identity'")
    assert overview(warehouse, ["S01"], state)["status"] == "Delayed"
    warehouse.execute("update stg_receipts set rejection=null")
    warehouse.execute("update fct_slots set disputed=true")
    assert overview(warehouse, ["S01"], state)["status"] == "Delayed"


def test_c02_c03_c80_grace_deadline_without_warehouse_update(dbt_hour, start, clock, evidence):
    from services.read.grants import Grants, Session
    from services.read.pilot import Pilot

    db = dbt_hour
    target = start + timedelta(minutes=55)
    clock.now = target + timedelta(seconds=119)
    db.execute("delete from raw.attempts where site='S01' and slot_end=?", [target])
    grants = Grants(clock)
    user = Session("me", True, target + timedelta(hours=1))
    actions = ("generation_overview", "solar_investigations")
    grants.replace("me", {a: ["S01"] for a in actions})
    service = Pilot(db, grants, evidence.append)

    def read():
        result, item = [service.reader.query(user, a) for a in actions]
        for a, b in zip(actions, (result, item), strict=True):
            assert b == service.reader.query(user, a, path="direct")
        assert item["value"][0]["interval_status"] == result["value"]["sites"][0]
        return result, item["value"][0]["calculation"]["exclusion"]

    before, why = read()
    assert why == "awaiting" and before["next_change"] == target + timedelta(minutes=2)
    clock.now = before["next_change"]
    delayed, why = read()
    assert delayed["value"]["status"] == "Delayed" and why == "delayed"
    assert delayed["version"] != before["version"]
    db.execute(
        "update raw.expected set absence_proven=true where site='S01' and slot_end=?", [target]
    )
    service.refresh()
    missing, why = read()
    assert why == "missing" and missing["value"]["missing"] == ["S01"]
    assert missing["value"]["previous"]["mw"] == 6
    service.close()
