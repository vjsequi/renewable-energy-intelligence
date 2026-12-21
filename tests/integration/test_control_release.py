from datetime import timedelta
from decimal import Decimal as D

import pytest


def test_st04_c43_c44_approved_factor_and_atomic_rollback(dbt_hour, start, evidence):
    from services.config.publish import Publisher
    from services.config.release import ReleaseGate, defaults
    from services.read.warehouse import evaluate, records

    db = dbt_hour
    db.execute("update raw.observations set radiation=800")
    db.execute("update raw.attempts set power=5.44 where site='S01' and power>=0")
    since = start + timedelta(minutes=25)
    p = Publisher(evidence.append, gate=ReleaseGate({"peer"}, "publisher", db=db))

    def publish(parent, at, **patch):
        return p.publish(
            scope="S01",
            since=at,
            until=None,
            author="author",
            reviewer="peer",
            actor="publisher",
            settings=defaults("S01") | patch,
            reason="trial",
            impact="20% to 15%",
            parent=parent,
        )

    first = publish(None, since, factor="0.8", opening_readings=4)

    def results():
        return records(db, ["S01", "S02"])

    snapshot = results()
    rows = snapshot["S01"]
    assert rows[5]["expected_mw"] == D("6.8")
    assert rows[6]["expected_mw"] == D("6.4")
    assert rows[6]["rule_version"] == first and rows[6]["opening_readings"] == 4
    assert snapshot["S02"][6]["expected_mw"] == D("8.16")
    assert evaluate(rows[:3]).warnings[0]["shortfall"] == D(".2")
    assert not evaluate(rows[6:]).warnings
    with pytest.raises(ValueError):
        publish(first, since + timedelta(minutes=5), station="none")
    assert results() == snapshot
    rollback = publish(first, since + timedelta(minutes=15))
    rows = results()["S01"]
    assert rows[8]["rule_version"] == first and rows[9]["rule_version"] == rollback
    assert rows[9]["expected_mw"] == D("6.8")
    assert db.sql("select sum(reported) from fct_slots where site='S01'").fetchone() == (12,)
