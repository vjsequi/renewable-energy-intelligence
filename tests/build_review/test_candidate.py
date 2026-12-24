"""ST-10. Verify the isolated candidate build and its GitHub Actions entry point."""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
FLOW = ROOT / ".github/workflows/rei-ci.yml"
# The parent's -B does not propagate. Even rejected builds import ci.replay.
CANDIDATE = (sys.executable, "-I", "-S", "-B", ROOT / "ci/candidate.py")


def test_st10b_only_protected_opt_in_builds_with_read_access():
    workflow = yaml.load(FLOW.read_text(), Loader=yaml.BaseLoader)
    assert set(workflow["on"]) == {"push", "workflow_dispatch"}
    assert workflow["on"]["push"]["branches"] == ["main", "codex/001-portfolio-lld"]
    assert workflow["permissions"] == {"contents": "read"}
    (job,) = workflow["jobs"].values()
    assert job["runs-on"] == "ubuntu-24.04"
    assert " ".join(job["if"].split()) == (
        "github.repository == 'vjsequi/renewable-energy-intelligence' && "
        "github.ref_protected && github.ref_type == 'branch' && "
        "(github.ref == 'refs/heads/main' || github.ref == 'refs/heads/codex/001-portfolio-lld') "
        "&& vars.REI_CI_ENABLED == 'true'"
    )
    assert not ({"environment", "permissions", "services", "container", "env"} & job.keys())
    fetch, build = job["steps"]
    assert fetch["env"] == {"GH_TOKEN": "${{ github.token }}"}
    assert "gh auth git-credential" in fetch["run"] and "checkout" not in fetch["run"]
    assert 'git checkout --detach "$GITHUB_SHA"' in build["run"]
    assert 'python3 -I -S -B ci/candidate.py "$GITHUB_SHA"' in build["run"]
    assert "env" not in build and "secrets." not in FLOW.read_text()
    for step in (fetch, build):
        assert set(step) <= {"name", "env", "run"}
        assert "set -euo pipefail" in step["run"]
        assert "${{" not in step["run"]
        subprocess.run(["bash", "-n"], input=step["run"], text=True, check=True)


def test_st10a_rebuild_compares_source_and_holds(tmp_path):
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    result = subprocess.run(
        [*CANDIDATE, sha],
        cwd=tmp_path,
        capture_output=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    record = json.loads(result.stdout)
    assert record["source"] == sha and record["target"] == "isolated-test"
    assert record["authenticatedBuilder"] is False and record["promotion"] == "HOLD"
    assert record["approved"] is False
    assert record["checks"] == {"dashboard": 26, "releaseSmoke": 4}
    assert "sbom" not in record
    assert record["profile"] == "portable"
    assert (
        record["recipe"][FLOW.relative_to(ROOT).as_posix()]
        == hashlib.sha256(FLOW.read_bytes()).hexdigest()
    )
    assert re.fullmatch("[a-f0-9]{64}", record["digest"])
    assert not any(tmp_path.iterdir())


@pytest.mark.parametrize("value", ["HEAD", "0" * 40, "a" * 39, "--help"])
def test_st10b_no_floating_or_different_commit(value, tmp_path):
    result = subprocess.run(
        [*CANDIDATE, value],
        cwd=tmp_path,
        capture_output=True,
        timeout=15,
        check=False,
    )
    assert result.returncode != 0 and not result.stdout
    assert result.stderr == b"HOLD. Candidate check failed.\n"


@pytest.mark.parametrize("counter", ["tests", "pass", "fail", "skipped", "todo", "cancelled"])
def test_st10c_partial_or_repeated_results_are_not_success(counter):
    from ci.candidate import dashboard_count

    counts = {"tests": 26, "pass": 26, "fail": 0, "skipped": 0, "todo": 0, "cancelled": 0}
    raw = "".join(f"# {name} {count}\n" for name, count in counts.items())
    assert dashboard_count(raw) == 26
    expected = f"# {counter} {counts[counter]}\n"
    for replacement in ("", expected + expected, f"# {counter} 1\n"):
        with pytest.raises(ValueError):
            dashboard_count(raw.replace(expected, replacement))


@pytest.mark.parametrize(
    "file", ["ci/candidate.py", "ci/replay.py", ".github/workflows/rei-ci.yml"]
)
def test_st10b_recipe_must_match_reviewed_bytes(tmp_path, file):
    from ci.candidate import recipe

    with pytest.raises(ValueError):
        recipe(lambda path: b"different" if path == file else (ROOT / path).read_bytes())


def test_st10c_missing_node_tool_never_reports_success(tmp_path):
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    result = subprocess.run(
        [*CANDIDATE, sha],
        cwd=tmp_path,
        env={"PATH": str(tmp_path)},
        capture_output=True,
        timeout=15,
        check=False,
    )
    assert result.returncode != 0 and not result.stdout
    assert result.stderr == b"HOLD. Candidate check failed.\n"


@pytest.mark.parametrize(
    ("status", "should_build"),
    [("clean", True), ("dirty", False), ("unavailable", False)],
)
def test_st10b_checkout_must_be_confirmed_clean(tmp_path, status, should_build):
    """Exercise the build shell with a local Git double and a marker in place of the builder."""
    flow = yaml.load(FLOW.read_text(), Loader=yaml.BaseLoader)
    build = flow["jobs"]["source"]["steps"][1]["run"]
    doubles = """
    git() {
      case "$1" in
        checkout) return 0 ;;
        status)
          case "$FIXTURE" in
            clean) return 0 ;;
            dirty) echo ' M ci/replay.py' ;;
            unavailable) return 128 ;;
          esac ;;
        *) return 2 ;;
      esac
    }
    env() {
      if [[ "$*" == *--report-digests* ]]; then
        cat >/dev/null
        printf '%064d %064d %064d\\n' 1 2 3
      else
        touch "$RUNNER_TEMP/started"
        echo 'synthetic report'
      fi
    }
    """
    run = subprocess.run(
        ["bash", "--noprofile", "--norc"],
        cwd=tmp_path,
        env={"FIXTURE": status, "GITHUB_SHA": "a" * 40, "RUNNER_TEMP": str(tmp_path)},
        input=doubles + build,
        text=True,
        capture_output=True,
        check=False,
        timeout=5,
    )
    assert (tmp_path / "started").exists() is should_build
    assert (run.returncode == 0) is should_build
