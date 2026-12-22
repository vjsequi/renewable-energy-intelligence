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
    # The isolated child ignores PYTHONDONTWRITEBYTECODE and starts a fresh interpreter.
    assert args[1:5] == ["-I", "-B", "-c", "from dbt.cli.main import cli\ncli()"]
    assert args[5:8] == ["build", "--target", "offline"]
    assert opts["check"] and not opts.get("shell")
    assert opts["cwd"] == Path("analytics").resolve()
    env = opts["env"]
    expected = {
        "HOME",
        "TMPDIR",
        "REI_DB",
        "DBT_TARGET",
        "DBT_PROFILES_DIR",
        "DBT_SEND_ANONYMOUS_USAGE_STATS",
        "DBT_TARGET_PATH",
        "DBT_LOG_PATH",
    }
    if os.name == "nt":
        expected.update({"SYSTEMROOT", "TEMP", "TMP", "USERPROFILE"})
    assert set(env) == expected
    assert not Path(env["HOME"]).exists()
    assert env["REI_DB"] == str(db)
    assert env["DBT_PROFILES_DIR"] == str(opts["cwd"])
    assert env["DBT_SEND_ANONYMOUS_USAGE_STATS"] == "false"
    assert env["DBT_TARGET"] == "offline" and os.environ["DBT_TARGET"] == "other"


def test_st10_dbt_child_excludes_parent_environment_and_cleans_up_on_failure(tmp_path, monkeypatch):
    import subprocess

    import pytest

    from analytics import offline

    db = tmp_path / "isolated.duckdb"
    db.touch()
    parent = tmp_path / "unrelated"
    for key in ("HOME", "GOOGLE_APPLICATION_CREDENTIALS", "DBT_ENV_SECRET_TEST", "REI_EXTRA"):
        monkeypatch.setenv(key, str(parent))
    homes = []

    def fail(args, **kwargs):
        env = kwargs["env"]
        unexpected = {
            "GOOGLE_APPLICATION_CREDENTIALS",
            "DBT_ENV_SECRET_TEST",
            "REI_EXTRA",
        } & env.keys()
        assert not unexpected
        home = Path(env["HOME"])
        assert home.is_dir() and home != parent
        assert Path(env["TMPDIR"]) == home
        assert env["REI_DB"] == str(db.resolve())
        assert Path(env["DBT_LOG_PATH"]) == db.parent / "logs"
        assert Path(env["DBT_TARGET_PATH"]) == db.parent / "build"
        homes.append(home)
        raise subprocess.CalledProcessError(1, args)

    monkeypatch.setattr(offline.subprocess, "run", fail)
    with pytest.raises(subprocess.CalledProcessError):
        offline.build(db)
    assert len(homes) == 1 and not homes[0].exists()
    assert os.environ["HOME"] == str(parent)
