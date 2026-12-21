import os
import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def dbt_hour(tmp_path):
    """Fresh, function-local warehouse with real dbt views and disposable synthetic rows."""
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
        db.execute("set TimeZone='UTC'")
        yield db
