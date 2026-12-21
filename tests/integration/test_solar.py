import os
import subprocess
from decimal import Decimal as D
from pathlib import Path


def test_solar_demo(tmp_path):
    import duckdb

    from analytics.fixture import prepare
    from simulator.demo import portfolio, rebuild

    db = tmp_path / "solar.duckdb"
    prepare(db, scenario="solar")
    subprocess.run(
        ["dbt", "build", "--no-partial-parse", "--quiet"],
        cwd="analytics",
        env=dict(
            os.environ,
            REI_DB=str(db),
            DBT_PROFILES_DIR=str(Path("analytics").resolve()),
            DBT_SEND_ANONYMOUS_USAGE_STATS="false",
            DBT_TARGET_PATH=str(tmp_path / "build"),
            DBT_LOG_PATH=str(tmp_path / "logs"),
        ),
        check=True,
    )
    with duckdb.connect(str(db)) as conn:
        rebuild(conn)
        rebuild(conn)
        result = portfolio(conn, ["S01", "S02", "S03"])
        assert [x["site"] for x in result] == ["S01", "S02"]
        assert [w["type"] for w in result[0]["warnings"]] == ["shortfall", "frozen"]
        assert result[1]["calculation"]["expected_mw"] == D("8.16")
        assert result[1]["warnings"][0]["shortfall"] == D("0.20")
        assert portfolio(conn, ["S01"]) == result[:1]
        from simulator.demo import demonstrate

        summary = demonstrate(conn, "manager")
        assert summary["overview"]["end"].isoformat() == "2026-12-19T11:00:00+01:00"
        assert summary["energy"][0]["energy_mwh"] == D("32.928")
        assert demonstrate(conn, "operator")["value"] == result[:1]
        assert conn.sql("select count(*) from fct_anomaly_history").fetchone() == (3,)
        assert conn.sql("select energy_mwh from fct_daily where site='S01'").fetchone() == (2.4,)


def test_dashboard_renders_only_authorized_evidence():
    from clients.dashboard.render import snapshot

    result = snapshot(
        {
            "value": [
                {"site": "<script>fake</script>", "group": 1, "warnings": [], "calculation": {}}
            ]
        }
    )
    assert "<script>fake</script>" not in result
    assert "Simulation" in result and "Solar" in result
