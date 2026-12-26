"""ST-10B. Exercise the workflow with file-only Git and a synthetic fetch marker."""

import hashlib
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

import pytest
import yaml

FLOW = Path(__file__).resolve().parents[2] / ".github/workflows/rei-ci.yml"
REMOTE = "https://github.com/vjsequi/renewable-energy-intelligence.git"
WORKFLOW = "vjsequi/renewable-energy-intelligence/.github/workflows/rei-ci.yml"
REF = "refs/heads/codex/001-portfolio-lld"
BUILDER = FLOW.parents[2] / "ci/candidate.py"
SAMPLE = {
    "source": "a" * 40,
    "digest": "1" * 64,
    "inventory": "2" * 64,
    "testInputs": "3" * 64,
    "materials": dict.fromkeys(
        ("pyproject.toml", "uv.lock", "terraform/.terraform.lock.hcl"), "4" * 64
    ),
    "recipe": dict.fromkeys(
        ("ci/candidate.py", "ci/replay.py", ".github/workflows/rei-ci.yml"), "5" * 64
    ),
    "tools": dict.fromkeys(("git", "python", "node"), "6" * 64),
    "target": "isolated-test",
    "checks": {"dashboard": 26, "releaseSmoke": 4},
    "profile": "portable",
    "authenticatedBuilder": False,
    "approved": False,
    "promotion": "HOLD",
}
PROBE = """
import json, os, sys
from pathlib import Path
if sys.argv[1] == "--report-digests":
    os.execv(sys.executable, [sys.executable, "-I", "-S", "-B", BUILDER, *sys.argv[1:]])
Path(os.environ["HOME"], "probe.json").write_text(json.dumps([sys.argv[1:], sorted(os.environ), any(
    value.startswith('fixture-') for value in os.environ.values()
)]))
print(json.dumps(SAMPLE | {"source": sys.argv[1]}, sort_keys=True))
print("fixture-private-diagnostic", file=sys.stderr)
"""


def encode(record):
    return (json.dumps(record, sort_keys=True) + "\n").encode()


def expected_output(revision):
    record = SAMPLE | {"source": revision}
    full = hashlib.sha256(encode(record)).hexdigest()
    tools = record.pop("tools")

    def compact_hash(data):
        return hashlib.sha256(
            json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()

    return (
        f"Candidate report SHA-256 {full} (HOLD)\n"
        f"Candidate excluding tools SHA-256 {compact_hash(record)}\n"
        f"Tools SHA-256 {compact_hash(tools)}\n"
    )


def measure(raw):
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", BUILDER, "--report-digests", SAMPLE["source"]],
        check=False,
        input=raw,
        capture_output=True,
        timeout=5,
    )


@pytest.mark.parametrize(
    "field,key",
    [
        ("digest", None),
        ("testInputs", None),
        ("inventory", None),
        ("materials", "uv.lock"),
        ("recipe", "ci/candidate.py"),
        ("tools", "git"),
    ],
)
def test_only_tool_measurements_are_separated(field, key):
    value = "f" * 64
    change = {field: SAMPLE[field] | {key: value} if key else value}
    original, changed = (measure(encode(data)) for data in (SAMPLE, SAMPLE | change))
    assert original.returncode == changed.returncode == 0
    assert not original.stderr and not changed.stderr
    full, candidate, tools = original.stdout.split()
    full2, candidate2, tools2 = changed.stdout.split()
    assert full != full2
    assert (candidate == candidate2) is (field == "tools")
    assert (tools != tools2) is (field == "tools")


@pytest.mark.parametrize(
    "raw",
    [
        pytest.param(b"", id="empty"),
        pytest.param(b"\xff", id="invalid-utf8"),
        pytest.param(b"private", id="diagnostic"),
        pytest.param(encode(SAMPLE)[:-1], id="missing-newline"),
        pytest.param(encode(SAMPLE) * 2, id="two-reports"),
        pytest.param(b'{"approved": true, ' + encode(SAMPLE)[1:], id="duplicate-key"),
        pytest.param(encode(SAMPLE) + b" " * 65536, id="oversized"),
        *[
            pytest.param(encode(SAMPLE | change), id=name)
            for name, change in {
                "other-commit": {"source": "b" * 40},
                "false-as-int": {"approved": 0},
                "authenticated": {"authenticatedBuilder": True},
                "release": {"promotion": "RELEASE"},
                "pinned": {"profile": "pinned"},
                "production": {"target": "production"},
                "missing-tools": {"tools": {}},
                "invalid-tool": {"tools": SAMPLE["tools"] | {"node": "private"}},
                "recipe-type": {"recipe": []},
                "missing-materials": {"materials": {"uv.lock": "1" * 64}},
                "null-digest": {"inventory": None},
                "noninteger": {"checks": {"dashboard": 26.0, "releaseSmoke": 4}},
                "missing-test": {"checks": {"dashboard": 25, "releaseSmoke": 4}},
                "unknown-field": {"extra": "private"},
            }.items()
        ],
    ],
)
def test_invalid_report_is_rejected_privately(raw):
    result = measure(raw)
    assert result.returncode == 1 and not result.stdout
    assert result.stderr == b"HOLD. Candidate check failed.\n"


def run(args, directory, env, *, check=False, script=None):
    return subprocess.run(
        args,
        cwd=directory,
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=check,
        input=script,
    )


@pytest.fixture
def lab(tmp_path):
    home, checkout, source = (tmp_path / name for name in ("home", "checkout", "source"))
    for directory in (home, checkout, source):
        directory.mkdir()
    env = {
        "PATH": os.environ["PATH"],
        "HOME": str(home),
        "RUNNER_TEMP": str(home),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ALLOW_PROTOCOL": "file",
    }

    def git(*args):
        cmd = ["git", "-c", "user.name=Fixture", "-c", "user.email=ci@example.invalid", *args]
        return run(cmd, source, env, check=True).stdout.strip()

    git("init", "-q")
    probe = source / "ci/candidate.py"
    probe.parent.mkdir()
    probe.write_text(f"BUILDER = {str(BUILDER)!r}\nSAMPLE = {SAMPLE!r}\n" + PROBE)
    git("add", "ci/candidate.py")
    git("commit", "-qm", "Event")
    event = git("rev-parse", "HEAD")
    git("tag", "-a", "review", "-m", "Tag object")
    # Advance the default branch. Fetching its tip must not pass as the event.
    probe.write_text("raise SystemExit(78)\n")
    git("commit", "-qam", "Later")
    steps = yaml.load(FLOW.read_text(), Loader=yaml.BaseLoader)["jobs"]["source"]["steps"]
    marker = "fixture-" + uuid.uuid4().hex

    def step(index, revision, token=None, *, prefix="", context=None):
        values = env | {
            "GITHUB_SHA": revision,
            "GITHUB_REF": REF,
            "GITHUB_WORKFLOW_SHA": revision,
            "GITHUB_WORKFLOW_REF": f"{WORKFLOW}@{REF}",
        }
        for key, value in (context or {}).items():
            if value is None:
                del values[key]
            else:
                values[key] = value
        if index == 0:
            # Redirect exactly the workflow repository. Git refuses network transports.
            values.update(
                GIT_CONFIG_COUNT="1",
                GIT_CONFIG_KEY_0=f"url.{source.as_uri()}.insteadOf",
                GIT_CONFIG_VALUE_0=REMOTE,
            )
        if token is not None:
            values["GH_TOKEN"] = token
        result = run(
            ["bash", "--noprofile", "--norc"], checkout, values, script=prefix + steps[index]["run"]
        )
        assert marker not in result.stdout and marker not in result.stderr
        for root in (checkout, home):
            for file in root.rglob("*"):
                if file.is_file():
                    assert marker.encode() not in file.read_bytes()
        return result

    return checkout, event, marker, step, git


@pytest.mark.parametrize("branch", [REF, "refs/heads/main"])
def test_fetches_only_event_and_builds_without_marker(lab, branch):
    checkout, event, marker, step, _ = lab
    context = {"GITHUB_REF": branch, "GITHUB_WORKFLOW_REF": f"{WORKFLOW}@{branch}"}
    assert step(0, event, marker, context=context).returncode == 0
    assert {p.name for p in checkout.iterdir()} == {".git"}
    repo = checkout / ".git"
    assert (repo / "shallow").read_text().strip() == event
    assert not (repo / "refs/tags/review").exists()
    assert "credential" not in (repo / "config").read_text().lower()
    result = step(1, event, context=context)
    assert result.returncode == 0 and (repo / "HEAD").read_text().strip() == event
    assert result.stdout == expected_output(event)
    assert "fixture-private" not in result.stderr
    probe = checkout.parent / "home" / "probe.json"
    args, keys, marked = json.loads(probe.read_text())
    assert args == [event] and not marked
    assert set(keys) <= {"PATH", "HOME", "LC_ALL", "TZ", "LC_CTYPE"}


def test_build_keeps_commit_subject_and_attribute_warnings_private(lab):
    checkout, event, marker, step, git = lab
    git("checkout", "-q", "--detach", event)
    (checkout.parent / "source" / ".gitattributes").write_text("* -!PRIVATE_ATTRIBUTE\n")
    git("add", ".gitattributes")
    git("commit", "-qm", "PRIVATE_SUBJECT")
    revision = git("rev-parse", "HEAD")
    assert step(0, revision, marker).returncode == 0
    result = step(1, revision)
    assert result.returncode == 0
    assert result.stdout == expected_output(revision)
    assert not result.stderr


@pytest.mark.parametrize("command,code", [("checkout", 21), ("status", 22), ("status", 0)])
def test_failed_or_dirty_checkout_stops_privately_before_build(lab, command, code):
    checkout, event, marker, step, _ = lab
    assert step(0, event, marker).returncode == 0
    prefix = f"""
    git() {{
      if [[ "$1" == {command} ]]; then
        if [[ {code} -eq 0 || "$1" == checkout ]]; then echo ' M PRIVATE_PATH'; fi
        echo 'PRIVATE_DIAGNOSTIC' >&2
        return {code}
      fi
      command git "$@"
    }}
    """
    result = step(1, event, prefix=prefix)
    assert result.returncode != 0
    assert not result.stdout and result.stderr == "Checkout verification failed.\n"
    assert not (checkout.parent / "home" / "probe.json").exists()


@pytest.mark.parametrize("revision", ["", "HEAD", "a" * 39, "a" * 41, "X" * 40, "a" * 40 + " "])
def test_invalid_event_rejected_before_git_init(lab, revision):
    checkout, _, marker, step, _ = lab
    assert step(0, revision, marker).returncode != 0
    assert not list(checkout.iterdir())


def test_workflow_from_a_later_commit_stops_before_git_init(lab):
    checkout, event, marker, step, git = lab
    later = git("rev-parse", "HEAD")
    assert event != later
    assert step(0, event, marker, context={"GITHUB_WORKFLOW_SHA": later}).returncode != 0
    assert not list(checkout.iterdir())


@pytest.mark.parametrize(
    "context",
    [
        {"GITHUB_WORKFLOW_SHA": None},
        {"GITHUB_WORKFLOW_SHA": ""},
        {"GITHUB_WORKFLOW_SHA": "*"},
        {"GITHUB_WORKFLOW_REF": None},
        {"GITHUB_WORKFLOW_REF": ""},
        {"GITHUB_WORKFLOW_REF": f"{WORKFLOW}@refs/heads/main"},
        {"GITHUB_WORKFLOW_REF": f"{WORKFLOW}@refs/heads/*"},
        {"GITHUB_WORKFLOW_REF": f"{WORKFLOW}.other@{REF}"},
        {"GITHUB_WORKFLOW_REF": f"other/{WORKFLOW}@{REF}"},
        {"GITHUB_REF": None},
        {"GITHUB_REF": "", "GITHUB_WORKFLOW_REF": f"{WORKFLOW}@"},
    ],
)
def test_wrong_or_missing_workflow_identity_stops_before_any_git_command(lab, context):
    checkout, event, marker, step, _ = lab
    result = step(
        0, event, marker, prefix="git() { echo git-started; return 99; }\n", context=context
    )
    assert result.returncode != 0
    assert not result.stdout
    assert not list(checkout.iterdir())


@pytest.mark.parametrize("token", [None, ""])
def test_fetch_requires_the_step_token_even_for_a_readable_fixture(lab, token):
    checkout, event, _, step, _ = lab
    assert step(0, event, token).returncode != 0
    assert not list(checkout.iterdir())


@pytest.mark.parametrize("object_name", ["review", "review^{tree}", None])
def test_only_a_commit_can_finish_the_fetch_step(lab, object_name):
    checkout, _, marker, step, git = lab
    revision = git("rev-parse", object_name) if object_name else "0" * 40
    assert step(0, revision, marker).returncode != 0
    assert not (checkout / "ci").exists()


def test_only_git_fetch_inherits_the_marker(lab):
    _, event, marker, step, _ = lab
    # Read the environment of a child, not the parent shell's local variables.
    observe = """
    git() {
      if [[ " $* " == *" fetch "* ]]; then
        bash -c '[[ "$GH_TOKEN" == fixture-* ]]' || return 91
        echo 'fetch received marker'
      else
        bash -c '[[ ! -v GH_TOKEN ]]' || return 92
      fi
      command git "$@"
    }
    """
    result = step(0, event, marker, prefix=observe)
    assert result.returncode == 0
    assert result.stdout.strip() == "fetch received marker"


def test_synthetic_marker_stays_out_of_shell_trace(lab):
    _, event, marker, step, _ = lab
    assert step(0, event, marker, prefix="set -x\n").returncode == 0


def test_successful_fetch_of_another_commit_stops_before_checkout(lab):
    checkout, event, marker, step, git = lab
    later = git("rev-parse", "HEAD")
    assert later != event
    redirect = """
    git() {
      if [[ " $* " == *" fetch "* ]]; then
        set -- "${@:1:$#-1}" LATER_COMMIT
      fi
      command git "$@"
    }
    """.replace("LATER_COMMIT", later)
    assert step(0, event, marker, prefix=redirect).returncode != 0
    assert (checkout / ".git/FETCH_HEAD").read_text().split()[0] == later
    assert not (checkout / "ci").exists()


@pytest.mark.parametrize(
    "exit_code,output", [(17, "partial"), (17, ""), (0, ""), (0, "private"), (17, "valid")]
)
def test_unusable_build_never_prints_a_digest_or_private_output(lab, exit_code, output):
    _, event, marker, step, _ = lab
    assert step(0, event, marker).returncode == 0
    prefix = f"""
    env() {{
      if [[ "$*" == *--report-digests* ]]; then command env "$@"; return; fi
      if [[ "{output}" == valid ]]; then command env "$@"; return {exit_code}; fi
      printf '%s' '{output}'
      echo 'fixture-private-diagnostic' >&2
      return {exit_code}
    }}
    """
    result = step(1, event, prefix=prefix)
    assert result.returncode != 0
    assert not result.stdout
    assert "fixture-private" not in result.stderr


def test_invalid_filter_output_cannot_reach_the_log(lab):
    _, event, marker, step, _ = lab
    assert step(0, event, marker).returncode == 0
    prefix = """
    set -x
    env() {
      if [[ "$*" == *--report-digests* ]]; then
        cat >/dev/null
        echo 'fixture-private-filter'
      else
        command env "$@"
      fi
    }
    """
    result = step(1, event, prefix=prefix)
    assert result.returncode != 0 and not result.stdout
    assert "fixture-private" not in result.stderr
