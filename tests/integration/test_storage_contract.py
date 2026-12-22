"""Exercise reviewed settings and snapshot revisions against isolated DuckDB layouts."""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import duckdb
import pytest

from services.config.publish import Publisher
from services.config.release import ReleaseGate, defaults
from services.read.grants import Grants
from services.read.pilot import Pilot, energy


def test_st04a_named_settings_survive_reordered_counts(dbt_hour, start, evidence):
    db = dbt_hour
    db.execute("alter table raw.releases rename opening_readings to temp_count")
    db.execute("alter table raw.releases rename shortfall_recovery_readings to opening_readings")
    db.execute("alter table raw.releases rename temp_count to shortfall_recovery_readings")
    publisher = Publisher(evidence.append, gate=ReleaseGate({"peer"}, "publisher", db=db))
    settings = defaults("S01") | {"opening_readings": 4, "shortfall_recovery_readings": 2}
    revision = publisher.publish(
        scope="S01",
        since=start,
        until=None,
        author="author",
        reviewer="peer",
        actor="publisher",
        settings=settings,
        reason="fixture",
        impact="four to open, two to recover",
        parent=None,
    )
    assert db.execute(
        "select opening_readings, shortfall_recovery_readings from raw.releases where revision=?",
        [revision],
    ).fetchall() == [(4, 2)]
    assert db.execute(
        """select distinct opening_readings, shortfall_recovery_readings
           from int_anomalies where site='S01' and rule_version=?""",
        [revision],
    ).fetchall() == [(4, 2)]


def test_st06a_slot_order_does_not_change_revision(dbt_hour, start, clock, evidence):
    db = dbt_hour
    clock.now = start + timedelta(hours=1)
    pilot = Pilot(db, Grants(clock), evidence.append)
    try:
        scope = ("S01",)
        revision = pilot.revision(scope)
        original = pilot.select("generation_energy", scope)
        db.execute(
            "create temp table projected as select slot_end,* exclude(slot_end) from fct_slots"
        )
        db.execute("create temp view fct_slots as select * from projected")
        pilot.refresh()
        assert pilot.revision(scope) == revision
        assert pilot.select("generation_energy", scope) == original
    finally:
        pilot.close()


def test_st06c_incompatible_power_type_blocks_refresh(dbt_hour, clock, evidence):
    db = dbt_hour
    pilot = Pilot(db, Grants(clock), evidence.append)
    try:
        original = pilot.revision(("S01",))
        db.execute(
            "create temp table projected as select * replace(power_mw::double as power_mw) from fct_slots"
        )
        db.execute("create temp view fct_slots as select * from projected")
        with pytest.raises(ConnectionError, match="slot schema"):
            pilot.refresh()
        with pytest.raises(ConnectionError, match="unverified warehouse snapshot"):
            pilot.revision(("S01",))
        db.execute("drop view temp.fct_slots")
        pilot.refresh()
        assert pilot.revision(("S01",)) == original
    finally:
        pilot.close()


def test_st06a_hourly_energy_keeps_both_madrid_hours():
    with duckdb.connect(":memory:") as db:
        db.execute("""create table fct_slots as
            select 'S01' as site, t as slot_start, t + interval 5 minute as slot_end,
                   date '2026-10-25' as local_day, 12::decimal(28,12) as power_mw, 1 as reported
            from (values (timestamp '2026-10-25 00:00:00'),
                         (timestamp '2026-10-25 01:00:00')) slots(t)""")
        now = datetime(2026, 10, 25, 3, tzinfo=UTC)
        hours = energy(db, ["S01"], {"grain": "hour"}, now)
        assert [(r["start"].hour, r["start"].fold, r["energy_mwh"]) for r in hours] == [
            (2, 0, Decimal(1)),
            (2, 1, Decimal(1)),
        ]
        (day,) = energy(db, ["S01"], {}, now)
        assert day["start"] == date(2026, 10, 25) and day["energy_mwh"] == Decimal(2)
