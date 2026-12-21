"""One fixed dbt entry point for synthetic warehouses and their tests."""

import os
import subprocess
import sys
from pathlib import Path


def build(database):
    project = Path(__file__).resolve().parent
    database = Path(database).resolve(strict=True)
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            "from dbt.cli.main import cli\ncli()",
            "build",
            "--target",
            "offline",
            "--no-partial-parse",
            "--quiet",
        ],
        cwd=project,
        check=True,
        env=dict(
            os.environ,
            REI_DB=str(database),
            DBT_TARGET="offline",
            DBT_PROFILES_DIR=str(project),
            DBT_SEND_ANONYMOUS_USAGE_STATS="false",
            DBT_TARGET_PATH=str(database.parent / "build"),
            DBT_LOG_PATH=str(database.parent / "logs"),
        ),
    )
