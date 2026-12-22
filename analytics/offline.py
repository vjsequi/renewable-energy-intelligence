"""One fixed dbt entry point for synthetic warehouses and their tests."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def build(database):
    project = Path(__file__).resolve().parent
    database = Path(database).resolve(strict=True)
    # Keep ambient credentials and the caller's dbt configuration out of the worker.
    with TemporaryDirectory(dir=database.parent, prefix=".dbt-home-") as home:
        env = {
            "HOME": home,
            "TMPDIR": home,
            "REI_DB": str(database),
            "DBT_TARGET": "offline",
            "DBT_PROFILES_DIR": str(project),
            "DBT_SEND_ANONYMOUS_USAGE_STATS": "false",
            "DBT_TARGET_PATH": str(database.parent / "build"),
            "DBT_LOG_PATH": str(database.parent / "logs"),
        }
        if os.name == "nt":
            # Windows needs SystemRoot to load side-by-side assemblies.
            env.update(SYSTEMROOT=os.environ["SYSTEMROOT"], USERPROFILE=home, TEMP=home, TMP=home)
        subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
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
            env=env,
        )
