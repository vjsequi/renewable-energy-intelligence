from simulator.demo import rebuild


def test_c66_disproved_opening_retains_original_and_retries_once(dbt_hour):
    db = dbt_hour
    db.execute("update raw.attempts set power=5.44 where site='S01' and power>=0")
    db.execute("update raw.observations set radiation=800 where station='sim-S01'")
    rebuild(db)
    rebuild(db)

    def states():
        return db.sql(
            "select state,case_id,revision from fct_anomaly_history where site='S01' order by state"
        ).fetchall()

    initial = states()
    assert len(initial) == 1 and initial[0][0] == "active"
    db.execute("update raw.observations set radiation=640 where station='sim-S01'")
    rebuild(db)
    rebuild(db)
    assert [r[0] for r in states()] == ["active", "withdrawn"]
    assert states()[1][1] == initial[0][1]
    assert db.sql(
        "select supersedes from fct_anomaly_history where state='withdrawn'"
    ).fetchone() == (initial[0][2],)
    db.execute("update raw.observations set radiation=800 where station='sim-S01'")
    rebuild(db)
    assert [r[0] for r in states()] == ["active", "active", "withdrawn"]
    db.execute(
        "update raw.attempts set power=5.45 where site='S01' and slot_end=(select max(slot_end) from raw.attempts)"
    )
    rebuild(db)
    assert len(states()) == 3


def test_c79_active_history_expires_even_when_cached(dbt_hour, clock, start, evidence):
    from datetime import timedelta

    import pytest

    from services.read.grants import Grants, Session
    from services.read.pilot import Pilot

    op = "solar_investigations"
    clock.now = start + timedelta(minutes=55)
    limit = clock.now + timedelta(seconds=3)
    g = Grants(clock)
    g.replace("u", {op: ["S01", "S02"]})
    user = Session("u", True, clock.now + timedelta(days=1))
    pilot = Pilot(dbt_hour, g, evidence.append, source_limits={"S01": limit})
    answer = pilot.reader.query(user, op, sites=["S01"])
    key = answer["value"][0]["calculation"]["evidence"]
    historical = pilot.reader.query(user, op, sites=["S01"], evidence=key)
    assert historical["next_change"] == limit
    clock.now = limit
    for route in ["direct", "cache"]:
        with pytest.raises(ConnectionError):
            pilot.reader.query(
                user,
                op,
                path=route,
                sites=["S01"],
                evidence=key,
                known_version=historical["version"],
            )
    assert pilot.reader.query(user, op, sites=["S02"])["value"][0]["site"] == "S02"
    assert ("S01", key) not in pilot.history
    pilot.close()
