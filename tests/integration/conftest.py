import os
import subprocess
from pathlib import Path
from shutil import copyfile

import pytest


@pytest.fixture(scope="session")
def built_hour(tmp_path_factory):
    """Build a closed warehouse template with real dbt views and synthetic rows."""
    tmp_path = tmp_path_factory.mktemp("dbt-template")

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
    return path


@pytest.fixture
def dbt_hour(tmp_path, built_hour):
    """Use a private copy so fixtures never share a mutable database."""
    import duckdb

    path = copyfile(built_hour, tmp_path / "case.duckdb")
    with duckdb.connect(str(path)) as db:
        db.execute("set TimeZone='UTC'")
        yield db
