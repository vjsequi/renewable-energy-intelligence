from pathlib import Path


def test_c01_dbt_metrics(dbt_hour):
    db = dbt_hour
    assert db.sql("select count(*),sum(power_mw)/12 from fct_slots").fetchone() == (72, 36)
    assert db.sql(
        "select sum(power_mw) from fct_slots where slot_end=(select max(slot_end) from fct_slots)"
    ).fetchone() == (36,)
    assert db.sql("select count(*) from fct_assessments").fetchone() == (36,)
    assert db.sql("select count(*) from stg_rejections").fetchone()[0] >= 1
    assert db.sql("select count(*) from fct_daily").fetchone() == (6,)
    assert db.sql("select count(*) from int_anomalies where qualifies").fetchone() == (0,)
    exercise_weather_and_grace(db)


def test_fixture_utc_independent_of_host(tmp_path):
    import duckdb

    from analytics.fixture import prepare

    path = tmp_path / "time.duckdb"
    prepare(path)
    with duckdb.connect(str(path), read_only=True) as db:
        assert (
            db.sql("select min(slot_end) from raw.expected").fetchone()[0].isoformat()
            == "2026-12-19T09:05:00"
        )


def exercise_weather_and_grace(db):
    from decimal import Decimal

    # Change the source samples independently of plant power.
    db.execute("delete from raw.observations where station='sim-S01'")
    db.execute("""insert into raw.observations values
        ('sim-S01','2026-12-19 09:05','2026-12-19 09:05',300,'original-valid','first',1),
        ('sim-S01','2026-12-19 09:15','2026-12-19 09:15',800,'original-valid','second',1),
        ('sim-S01','2026-12-19 09:40','2026-12-19 09:40',1500,'original-valid','third',1)""")
    rows = db.sql("""select expected_mw,suspicious,exclusion from fct_assessments
        where site='S01' order by slot_end""").fetchall()
    assert rows[2] == (Decimal("6.8"), True, None)
    assert rows[3] == (Decimal("6.8"), False, None)
    assert rows[5][2] is None
    assert rows[6][2] == "outdated"
    assert rows[7] == (Decimal(10), False, None)
    db.execute("""insert into raw.observations values
        ('sim-S01','2026-12-19 09:15','2026-12-19 09:15',800,'invalid','withdrawal',2)""")
    assert db.sql("""select exclusion from fct_assessments where site='S01'
        and slot_end='2026-12-19 09:15'""").fetchone() == ("invalid",)
    db.execute("delete from raw.attempts where site='S01' and slot_end='2026-12-19 09:05'")
    q = "select exclusion from fct_assessments where site='S01' and slot_end='2026-12-19 09:05'"
    assert db.sql(q).fetchone() == ("awaiting",)
    db.execute("update raw.expected set assessed_at=slot_end+interval '2 minutes'")
    assert db.sql(q).fetchone() == ("delayed",)
    db.execute("update raw.expected set processing=true")
    assert db.sql(q).fetchone() == ("processing",)
    db.execute("update raw.expected set processing=false")
    db.execute("update raw.expected set absence_proven=true")
    assert db.sql(q).fetchone() == ("missing",)


def test_native_export_survives_duplicate_delivery(tmp_path):
    import duckdb
    import yaml

    from analytics.fixture import prepare
    from services.intake.delivery import decode

    path = tmp_path / "export.duckdb"
    report = prepare(path)
    config = yaml.safe_load(Path("ops/delivery.yaml").read_text())["warehouse"]
    assert report.complete
    with duckdb.connect(str(path), read_only=True) as db:
        fields = db.sql("describe raw.receipt_export").fetchall()
        local_types = {"STRING": "VARCHAR", "TIMESTAMP": "TIMESTAMP", "BYTES": "BLOB"}
        assert [(f[0], f[1]) for f in fields] == [
            (c["name"], local_types[c["type"]]) for c in config["columns"]
        ]
        rows = db.sql("select message_id, publish_time, data from raw.receipt_export").fetchall()
        assert len(rows) == 75
        assert len({message for message, _, _ in rows}) == 74
        decoded = {decode(data).id: decode(data) for _, _, data in rows}
        assert len(decoded) == 74
        assert all(decode(data).at.replace(tzinfo=None) < at for _, at, data in rows)
        staged = db.sql(
            "select attempt_id, received_at, authorization_id from raw.attempts"
        ).fetchall()
        assert len(staged) == 75
        assert {k for k, _, _ in staged} == set(decoded)
        for key, at, auth in staged:
            assert decoded[key].at.replace(tzinfo=None) == at
            assert decoded[key].authorization == auth


def test_c07_semantic_coverage_ratio_contract():
    import yaml

    metrics = yaml.safe_load(Path("analytics/semantic/generation.yml").read_text())["metrics"]
    ratio = next(m for m in metrics if m["name"] == "coverage_fraction")
    assert ratio["type"] == "ratio"
    assert ratio["type_params"] == {"numerator": "reported_slots", "denominator": "expected_slots"}


def test_c08_prior_day_closing_slot_correction(dbt_hour):
    from datetime import date

    from services.calendar import day_ends, utc

    db = dbt_hour
    day = date(2026, 3, 29)
    boundaries = list(day_ends(day))
    closing = utc(boundaries[-1]).replace(tzinfo=None)
    # Six complete site grids, zero is reported. Exactly 420 available
    # readings at 12 MW contribute one MWh each, independently of dbt.
    db.execute(
        """insert into raw.expected
        select site,t,t-interval '5 minutes',?,rating_mw,factor,technology,10,false,t,false,false
        from (select distinct site,rating_mw,factor,technology from raw.expected)
        cross join generate_series(?::timestamp,?::timestamp,interval '5 minutes') series(t)
        """,
        [day, utc(boundaries[0]).replace(tzinfo=None), closing],
    )
    db.execute(
        """create temp table spring as
        select site,slot_end,site||cast(slot_end as varchar) as id,
           case when site='S02' and slot_end=? then 12
                when site in ('W01','W02') and row_number() over (partition by site order by slot_end)<=210 then 12
                else 0 end as power
        from raw.expected where local_day=?""",
        [closing, day],
    )

    def insert(repair):
        db.execute(
            """insert into raw.attempts
            select id,site,site,id,slot_end,1,id,slot_end,power,'test'
            from spring where (site='S02' and slot_end=?)=?""",
            [closing, repair],
        )

    def daily():
        return db.execute(
            "select sum(energy_mwh),sum(reported),sum(expected) from fct_daily where local_day=?",
            [day],
        ).fetchone()

    insert(False)
    assert daily() == (420, 1655, 1656)
    insert(True)
    insert(True)
    assert daily() == (421, 1656, 1656)


def test_c05_c06_reverse_storage_and_tied_delivery(dbt_hour, start):
    from datetime import timedelta
    from decimal import Decimal

    db = dbt_hour
    db.execute("delete from raw.attempts where site='S01' and slot_end=?", [start])

    def submit(attempt, submission, sec, mw):
        db.execute(
            "insert into raw.attempts values (?,'S01','S01',?,?,1,?,?,?,'test')",
            [attempt, submission, start + timedelta(seconds=sec), submission, start, mw],
        )

    def winner():
        return db.execute(
            "select power_mw,disputed,reported from fct_slots where site='S01' and slot_end=?",
            [start],
        ).fetchone()

    submit("a2", "a", 9, 4.2)
    submit("b1", "b", 5, 3.9)
    submit("a1", "a", 2, 4.2)
    submit("a1", "a", 2, 4.2)
    assert winner() == (Decimal("3.9"), False, 1)
    assert db.sql(
        "select count(*) from stg_receipts where attempt_id in ('a1','a2')"
    ).fetchone() == (2,)
    submit("c1", "c", 10, 4.2)
    assert winner() == (Decimal("4.2"), False, 1)
    submit("d1", "d", 10, 3.9)
    assert winner() == (None, True, 0)
