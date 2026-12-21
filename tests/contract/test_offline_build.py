import os
import sys
from pathlib import Path


def test_st10_build_pins_interpreter_and_target(tmp_path, monkeypatch):
    from analytics import offline

    calls = []

    def record(args, **kwargs):
        calls.append((args, kwargs))

    monkeypatch.setattr(offline.subprocess, "run", record)
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setenv("DBT_TARGET", "other")
    monkeypatch.setenv("DBT_SEND_ANONYMOUS_USAGE_STATS", "true")
    db = tmp_path / "case.duckdb"
    db.touch()
    offline.build(db)
    ((args, opts),) = calls
    assert Path(args[0]).is_absolute() and args[0] == sys.executable
    assert args[1:4] == ["-I", "-c", "from dbt.cli.main import cli\ncli()"]
    assert args[4:7] == ["build", "--target", "offline"]
    assert opts["check"] and not opts.get("shell")
    assert opts["cwd"] == Path("analytics").resolve()
    env = opts["env"]
    assert env["REI_DB"] == str(db)
    assert env["DBT_PROFILES_DIR"] == str(opts["cwd"])
    assert env["DBT_SEND_ANONYMOUS_USAGE_STATS"] == "false"
    assert env["DBT_TARGET"] == "offline" and os.environ["DBT_TARGET"] == "other"
