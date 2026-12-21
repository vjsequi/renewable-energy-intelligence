def test_c68_staging(dbt_hour, start):
    import json
    from datetime import timedelta

    from collectors.forecasts import Assembly
    from collectors.provenance import Origin

    db = dbt_hour
    origin = Origin("Open-Meteo", "fixture.invalid", "r1")
    run = Assembly("a", origin, "model", "W01", start, None, 2)
    for i in [1, 2]:
        seen = start + timedelta(minutes=i)
        rows = [
            {
                "site": "W01",
                "start": (start + timedelta(hours=i)).replace(minute=0).isoformat(),
                "hub_wind": 5,
                "wind10": 3,
                "gust": None,
                "rain": 1,
                "radiation": None,
            }
        ]
        proof = origin.attest(
            ["https://fixture.invalid/test"], verified=True, body=json.dumps(rows).encode(), at=seen
        )
        run.add(i, f"submission-{i}", rows, proof)
        run.stage(db)
        run.stage(db)
        record = db.sql("select complete,received,available_at from stg_runs").fetchone()
        assert record == (i == 2, i, seen.replace(tzinfo=None) if i == 2 else None)
    db.execute(
        "insert into raw.run_parts select * replace ('invalid' as content_id) from raw.run_parts where part=1"
    )
    assert db.sql("select complete,available_at from stg_runs").fetchone() == (False, None)


def test_c34_c35_isolation_and_rejection_history(dbt_hour, start):
    from datetime import timedelta

    from services.read.overview import overview

    db = dbt_hour
    end = start + timedelta(minutes=10)
    db.execute("delete from raw.attempts where site='S01' and slot_end=?", [end])

    def submit(name, mw, delay):
        db.execute(
            """insert into raw.attempts values (?,'S01','S01',?,?,1,?,?,?,'fixture')""",
            [f"{name}-{delay}", name, end + timedelta(seconds=delay), name, end, mw],
        )

    submit("bad-2", 150, 1)
    submit("bad-2", 150, 2)
    db.execute(
        "update raw.expected set assessed_at=slot_end+interval '2 minutes' where slot_end=?", [end]
    )
    check = overview(db, ["S01", "S02"], target=end)
    assert check["mw"] == 6 and check["missing"] == ["S01"]
    assert check["sites"][0]["reason"] == "invalid power"

    def events():
        return db.sql(
            "select state,changed,correction from quarantine where submission='bad-2' order by changed"
        ).fetchall()

    assert events() == [("open", (end + timedelta(seconds=1)).replace(tzinfo=None), None)]
    submit("valid-2", 4.2, 125)
    submit("bad-2", 150, 130)
    assert len(events()) == 2 and events()[1][2] == "valid-2"
    assert overview(db, ["S01"], target=end)["reported"] == 1
    submit("zero", 0, 131)
    submit("negative", -3, 132)
    assert overview(db, ["S01"], target=end)["mw"] == 0 and len(events()) == 2


def test_c30_long_weather_grain_and_mapping(dbt_hour, start):
    db = dbt_hour
    db.execute(
        """insert into raw.weather_items values
        ('MeteoGalicia','19027','temperature',-1,'C',?,?,1,'original-valid','t','v1'),
        ('MeteoGalicia','unknown','radiation',800,'W/m2',?,?,1,'original-valid','ignored','v1'),
        ('MeteoGalicia','19027','radiation',50,'W/m2',?,?,3,'original-valid','distant','v1'),
        ('REI simulation','SIM-S01','radiation',799,'W/m2',?,?,2,'original-valid','new','v1')""",
        [start] * 8,
    )
    assert db.sql(
        "select station,variable,value from stg_weather where sample_id='t'"
    ).fetchone() == ("m19027", "temperature", -1)
    assert db.sql("select reason from stg_weather where sample_id='ignored'").fetchone() == (
        "unknown station",
    )
    assert db.execute(
        "select radiation from int_site_weather where site='S01' and slot_end=?", [start]
    ).fetchone() == (799,)
    assert db.sql("select count(*) from fct_slots").fetchone() == (72,)


def test_c01_c04_c07_c83_scoped_partial_and_corrected(dbt_hour, clock, start, evidence):
    from datetime import timedelta
    from decimal import Decimal

    import pytest

    from clients.chat.questions import ask
    from clients.mcp.tools import call
    from services.config.sites import SITES
    from services.read.grants import Grants, Session
    from services.read.pilot import Pilot

    db = dbt_hour
    clock.now = start + timedelta(minutes=55)
    g = Grants(clock)
    op = Session("op", True, clock.now + timedelta(hours=1))
    scope = list(SITES)
    g.replace("op", {"generation_overview": scope, "generation_energy": scope})
    pilot = Pilot(db, g, evidence.append)

    def read(action, **kw):
        ans = pilot.reader.query(op, action, path="direct", **kw)
        assert ans == ask(pilot.reader, op, action, **kw) == call(pilot.reader, op, action, **kw)
        return ans["value"]

    def hour(**kw):
        return read(
            "generation_energy", from_day="2026-12-19", to_day="2026-12-19", grain="hour", **kw
        )[0]

    assert read("generation_overview")["mw"] == 36
    assert hour()["energy_mwh"] == 36 and hour()["expected"] == 72
    with pytest.raises(PermissionError):
        read("generation_overview", grain="hour")
    db.execute("update raw.attempts set power=12 where site='S02'")
    db.execute("delete from raw.attempts where site='S02' and slot_end=?", [start])
    pilot.refresh()
    partial = hour(sites=["S02"])
    assert partial["energy_mwh"] == 11 and partial["status"] == "Partial"
    assert round(partial["coverage_percent"], 2) == Decimal("91.67")
    db.execute("delete from raw.attempts where site='S02'")
    pilot.refresh()
    none = hour(sites=["S02"])
    assert none["energy_mwh"] is None and none["status"] == "No data"
    for site, mw in zip(("S01", "S02", "W01", "W02", "W03"), (6, 7, 8, 10, 11.5), strict=True):
        db.execute(
            "insert into raw.attempts values (?,?,?,'v2',?,1,'revised',?,?,'test')",
            [site, site, site, start + timedelta(seconds=30), start, mw],
        )
    db.execute("delete from raw.attempts where site='S03' and slot_end=?", [start])
    db.execute(
        "update raw.expected set absence_proven=true,assessed_at=slot_end+interval '2 minutes' where slot_end=?",
        [start],
    )
    pilot.refresh()
    assert read("generation_overview", end=start)["mw"] == Decimal("42.5")
    db.execute(
        "insert into raw.attempts values ('C','S03','S03','late',?,1,'extra',?,5,'test')",
        [start + timedelta(minutes=7), start],
    )
    pilot.refresh()
    assert read("generation_overview", end=start)["mw"] == Decimal("47.5")
    assert read("generation_overview")["end"] == clock.now

    user = Session("limited", True, op.expires)
    action = "generation_overview"
    g.replace(user.subject, {action: ["S01", "S02"], "solar_investigations": ["S02"]})

    def page(**options):
        return pilot.reader.query(user, action, end=start, page_size=1, **options)

    original = page()
    assert original["value"]["mw"] == 13 and original["total"] == 2
    token = original["next_page"]
    ref = pilot.reader.query(user, "solar_investigations")["value"][0]["calculation"]["evidence"]

    def revoke(event):
        evidence.append(event)
        if event.get("action") == action:
            g.replace(user.subject, {action: ["S01"]})

    pilot.reader.audit = revoke
    with pytest.raises(PermissionError):
        page(page_token=token)
    pilot.reader.audit = evidence.append
    with pytest.raises(PermissionError):
        page(page_token=token)
    with pytest.raises(PermissionError):
        pilot.reader.query(user, "solar_investigations", sites=["S02"], evidence=ref)
    fresh = page(known_version=original["version"])
    assert fresh["value"]["mw"] == 6 and fresh["total"] == 1 and "S02" not in repr(fresh)
    g.available = False
    with pytest.raises(ConnectionError):
        page(known_version=fresh["version"])
    pilot.close()
