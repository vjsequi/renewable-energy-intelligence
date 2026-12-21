import os
import subprocess
from pathlib import Path


def test_c01_dbt_metrics(tmp_path):
    import duckdb

    from analytics.fixture import prepare

    path = tmp_path / "case.duckdb"
    prepare(path)
    subprocess.run(
        ["dbt", "build", "--no-partial-parse", "--quiet"],
        cwd="analytics",
        env=dict(
            os.environ,
            REI_DB=str(path),
            DBT_PROFILES_DIR=str(Path("analytics").resolve()),
            DBT_SEND_ANONYMOUS_USAGE_STATS="false",
            DBT_TARGET_PATH=str(tmp_path / "build"),
            DBT_LOG_PATH=str(tmp_path / "logs"),
        ),
        check=True,
    )
    with duckdb.connect(str(path)) as db:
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
    db.execute("delete from raw.observations where station='m19027'")
    db.execute("""insert into raw.observations values
        ('m19027','2026-12-19 09:05','2026-12-19 09:05',300,'original-valid','first',1),
        ('m19027','2026-12-19 09:15','2026-12-19 09:15',800,'original-valid','second',1),
        ('m19027','2026-12-19 09:40','2026-12-19 09:40',1500,'original-valid','third',1)""")
    rows = db.sql("""select expected_mw,suspicious,exclusion from fct_assessments
        where site='S01' order by slot_end""").fetchall()
    assert rows[2] == (Decimal("6.8"), True, None)
    assert rows[3] == (Decimal("6.8"), False, None)
    assert rows[5][2] is None
    assert rows[6][2] == "outdated"
    assert rows[7] == (Decimal(10), False, None)
    db.execute("""insert into raw.observations values
        ('m19027','2026-12-19 09:15','2026-12-19 09:15',800,'invalid','withdrawal',2)""")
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
