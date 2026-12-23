"""ST-10B. Run the pre-merge archive and syntax check with file-only Git."""

import hashlib
import os
import subprocess
from pathlib import Path

import pytest
import yaml

FLOW = Path(__file__).resolve().parents[2] / ".github/workflows/rei-pr.yml"
REPO = "vjsequi/renewable-energy-intelligence"
REMOTE = f"https://github.com/{REPO}.git"


def script():
    workflow = yaml.load(FLOW.read_text(), Loader=yaml.BaseLoader)
    assert workflow["on"] == {"pull_request": {"branches": ["main", "codex/001-portfolio-lld"]}}
    assert workflow["permissions"] == {}
    assert set(workflow) == {"name", "on", "permissions", "jobs"}
    assert set(workflow["jobs"]) == {"pr-build"}
    job = workflow["jobs"]["pr-build"]
    assert set(job) == {"runs-on", "timeout-minutes", "steps"}
    assert job["runs-on"] == "ubuntu-24.04"
    assert int(job["timeout-minutes"]) <= 5
    (step,) = job["steps"]
    assert set(step) == {"name", "run"}
    assert "${{" not in step["run"]
    assert REMOTE in step["run"]
    return step["run"]


@pytest.fixture
def check(tmp_path):
    source, runner = tmp_path / "source", tmp_path / "runner"
    source.mkdir()
    runner.mkdir()
    env = {
        "PATH": os.environ["PATH"],
        "HOME": str(tmp_path),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ALLOW_PROTOCOL": "file",
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": f"url.{source.as_uri()}.insteadOf",
        "GIT_CONFIG_VALUE_0": REMOTE,
        "GITHUB_REPOSITORY": REPO,
        "GITHUB_REF": "refs/pull/42/merge",
    }

    def git(*args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=ci@example.invalid", *args],
            cwd=source,
            env=env,
        )

    git("init", "-q")
    # Compiling these files must succeed without evaluating either statement.
    (source / "check.py").write_text("raise SystemExit(90)\n")
    (source / "check.js").write_text("export const result = process.exit(91)\n")
    (source / "test.mjs").write_text("process.exit(92)\n")

    def execute(**overrides):
        git("add", ".")
        git("commit", "-qm", "Proposed snapshot")
        sha = git("rev-parse", "HEAD").decode().strip()
        digest = hashlib.sha256(git("archive", "--format=tar", sha)).hexdigest()
        # The tip moves before the job starts.
        (source / "check.py").write_text("syntax error!\n")
        git("commit", "--allow-empty", "-qam", "Later tip")
        result = subprocess.run(
            ["bash", "--noprofile", "--norc", "-e"],
            cwd=runner,
            env=env | {"GITHUB_SHA": sha} | overrides,
            input=script(),
            check=False,
            text=True,
            capture_output=True,
            timeout=30,
        )
        assert "PRIVATE_MARKER" not in result.stdout + result.stderr
        assert not list(runner.rglob("check.py"))
        return result, digest

    return source, runner, execute


def test_pr_builds_event_archive_without_executing_code(check):
    _, _, execute = check
    result, digest = execute()
    assert result.returncode == 0, result.stderr
    assert (
        digest in result.stdout and "1 Python" in result.stdout and "2 JavaScript" in result.stdout
    )


@pytest.mark.parametrize("name", ["check.js", "test.mjs", "check.py"])
def test_syntax_error_blocks_without_exposing_source(check, name):
    source, _, execute = check
    (source / name).write_text("PRIVATE_MARKER ! !\n")
    result, digest = execute()
    assert result.returncode != 0 and digest not in result.stdout


def test_python_rejects_bytes_inconsistent_with_declared_encoding(check):
    source, _, execute = check
    (source / "check.py").write_bytes(b'# coding: ascii\nlabel = "PRIVATE_MARKER \xc3\xb1"\n')
    result, digest = execute()
    assert result.returncode != 0 and digest not in result.stdout
    assert "Python compilation failed" in result.stdout


def test_python_accepts_valid_declared_non_utf8_source(check):
    source, _, execute = check
    (source / "check.py").write_bytes(b'# coding: latin-1\nlabel = "PRIVATE_MARKER \xf1"\n')
    result, digest = execute()
    assert result.returncode == 0 and digest in result.stdout


@pytest.mark.parametrize("names", [("check.py",), ("test.mjs", "check.js")])
def test_no_empty_language_pass(check, names):
    source, _, execute = check
    for name in names:
        (source / name).unlink()
    result, _ = execute()
    assert result.returncode != 0


@pytest.mark.parametrize(
    "override",
    [
        {"GITHUB_REPOSITORY": "other/repo"},
        {"GITHUB_SHA": "HEAD"},
        {"GITHUB_REF": "refs/heads/main"},
        {"GITHUB_REF": "refs/pull/42/head"},
    ],
)
def test_wrong_event_stops_before_fetch(check, override):
    _, runner, execute = check
    result, _ = execute(**override)
    assert result.returncode != 0 and not list(runner.iterdir())


def test_symlink_is_never_followed(check):
    source, _, execute = check
    (source / "link.py").symlink_to("check.py")
    result, _ = execute()
    assert result.returncode != 0


def test_archive_warnings_cannot_expose_inputs(check):
    source, _, execute = check
    (source / ".gitattributes").write_text("* -!PRIVATE_MARKER\n")
    (source / "check.py").write_text("if 1 is 2: print('PRIVATE_MARKER')\n")
    result, _ = execute()
    assert result.returncode == 0


def test_nonexistent_event_fails_without_reporting_a_digest(check):
    _, _, execute = check
    result, _ = execute(GITHUB_SHA="0" * 40)
    assert result.returncode != 0 and "SHA-256" not in result.stdout
