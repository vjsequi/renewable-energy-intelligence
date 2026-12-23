"""ST-10B/C. Compare a single Actions attempt without contacting GitHub."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "ci/check_actions.py"
WORKFLOW = ".github/workflows/rei-ci.yml"
REPO = "vjsequi/renewable-energy-intelligence"
BASE = f"https://api.github.com/repos/{REPO}/actions"
WEB = f"https://github.com/{REPO}/actions/runs/42"
COMMIT = "a1" * 20
BRANCH = "codex/001-portfolio-lld"
SUCCESS = {"status": "completed", "conclusion": "success"}


@pytest.fixture
def records():
    workflow = yaml.load((ROOT / WORKFLOW).read_text(), Loader=yaml.BaseLoader)
    names = [s["name"] for s in workflow["jobs"]["source"]["steps"]]
    names = ["Set up job", *names, "Complete job"]
    shared = dict(SUCCESS, head_sha=COMMIT, head_branch=BRANCH, run_attempt=2)
    run = dict(
        shared,
        id=42,
        url=f"{BASE}/runs/42",
        html_url=WEB,
        jobs_url=f"{BASE}/runs/42/attempts/2/jobs",
        workflow_url=f"{BASE}/workflows/464054097",
        referenced_workflows=[],
        name=workflow["name"],
        workflow_id=464054097,
        path=WORKFLOW,
        repository={"id": 1502582875, "full_name": REPO},
        head_repository={"id": 1502582875, "full_name": REPO},
        head_commit={"id": COMMIT},
        event="push",
    )
    job = dict(
        shared,
        id=93,
        labels=[workflow["jobs"]["source"]["runs-on"]],
        html_url=f"{WEB}/job/93",
        run_id=42,
        run_url=f"{BASE}/runs/42",
        url=f"{BASE}/jobs/93",
        name="source",
        workflow_name=workflow["name"],
        steps=[dict(SUCCESS, number=n, name=s) for n, s in zip((1, 2, 3, 7), names, strict=True)],
    )
    return run, {"total_count": 1, "jobs": [job]}


def invoke(tmp_path, **changes):
    expected = {
        "commit": COMMIT,
        "branch": BRANCH,
        "event": "push",
        "run": "42",
        "attempt": "2",
        "job": "93",
    }
    flags = [arg for k, v in (expected | changes).items() for arg in ("--" + k, v)]
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", CHECK, "run.json", "jobs.json", *flags],
        check=False,
        cwd=tmp_path,
        env={},
        capture_output=True,
        timeout=10,
    )


def save(tmp_path, records):
    for name, obj in zip(("run", "jobs"), records, strict=True):
        (tmp_path / f"{name}.json").write_text(json.dumps(obj))


def denied(result):
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr.startswith(b"HOLD.")
    assert b"private-text" not in result.stderr


@pytest.mark.parametrize(
    "branch,event,attempt", [(BRANCH, "push", 1), ("main", "workflow_dispatch", 2)]
)
def test_matching_attempt_preserves_hold(tmp_path, records, branch, event, attempt):
    run, page = records
    run["head_branch"] = page["jobs"][0]["head_branch"] = branch
    run["event"] = event
    run["run_attempt"] = page["jobs"][0]["run_attempt"] = attempt
    run["jobs_url"] = f"{BASE}/runs/42/attempts/{attempt}/jobs"
    if branch == "main":
        run["path"] += "@refs/heads/main"
    run["display_title"] = "private-text"
    save(tmp_path, records)
    result = invoke(tmp_path, branch=branch, event=event, attempt=str(attempt))
    assert result.returncode == 0 and not result.stderr
    assert json.loads(result.stdout) == {
        "source": COMMIT,
        "branch": branch,
        "event": event,
        "run": 42,
        "attempt": attempt,
        "job": 93,
        "runSha256": hashlib.sha256((tmp_path / "run.json").read_bytes()).hexdigest(),
        "jobsSha256": hashlib.sha256((tmp_path / "jobs.json").read_bytes()).hexdigest(),
        "metadataMatched": True,
        "authenticatedBuilder": False,
        "approved": False,
        "promotion": "HOLD",
    }


@pytest.mark.parametrize(
    "path,value",
    [
        ("id", 43),
        ("id", 42.0),
        ("workflow_id", 12),
        ("url", BASE + "/runs/43"),
        ("jobs_url", BASE + "/runs/42/attempts/1/jobs"),
        ("jobs_url", BASE + "/runs/42/jobs"),
        ("workflow_url", BASE + "/workflows/12"),
        ("html_url", WEB + "1"),
        ("job.html_url", WEB + "/job/92"),
        ("referenced_workflows", [{"path": "other.yml"}]),
        ("path", WORKFLOW + "@refs/heads/main"),
        ("path", "private-text/" + WORKFLOW),
        ("name", "private-text"),
        ("event", "workflow_dispatch"),
        ("head_branch", "main"),
        ("head_sha", "d" * 40),
        ("head_commit.id", "d" * 40),
        ("head_repository", None),
        ("head_repository.id", 1),
        ("head_repository.full_name", "fork/other"),
        ("repository.id", 2),
        ("repository.full_name", "fork/other"),
        ("run_attempt", 1),
        ("status", "in_progress"),
        ("conclusion", "skipped"),
        ("conclusion", "failure"),
        ("conclusion", None),
        ("page.total_count", 2),
        ("page.total_count", True),
        ("page.jobs", []),
        ("job.id", 92),
        ("job.run_id", 41),
        ("job.run_attempt", 1),
        ("job.head_sha", "d" * 40),
        ("job.head_branch", "main"),
        ("job.run_url", BASE + "/runs/41"),
        ("job.url", BASE + "/jobs/92"),
        ("job.name", "other"),
        ("job.labels", ["self-hosted", "windows"]),
        ("job.workflow_name", "other"),
        ("job.status", "queued"),
        ("job.conclusion", "skipped"),
        ("job.conclusion", "failure"),
        ("job.steps", []),
        ("job.steps", None),
    ],
)
def test_partial_or_contradictory_records(tmp_path, records, path, value):
    run, page = records
    target = run
    prefix, _, key = path.partition(".")
    if prefix in ("job", "page"):
        target = page["jobs"][0] if prefix == "job" else page
    elif key:
        target = run[prefix]
    target[key or prefix] = value
    save(tmp_path, records)
    denied(invoke(tmp_path))


@pytest.mark.parametrize("position", range(4))
@pytest.mark.parametrize("change", ["missing", "skipped", "failed", "pending", "renamed"])
def test_successful_run_requires_each_step(tmp_path, records, position, change):
    steps = records[1]["jobs"][0]["steps"]
    if change == "missing":
        steps.pop(position)
    else:
        steps[position].update(
            {
                "skipped": {"conclusion": "skipped"},
                "failed": {"conclusion": "failure"},
                "pending": {"status": "in_progress"},
                "renamed": {"name": "private-text"},
            }[change]
        )
    save(tmp_path, records)
    denied(invoke(tmp_path))


@pytest.mark.parametrize("change", ["extra job", "extra step", "order", "duplicate", "boolean"])
def test_ambiguous_jobs_or_steps(tmp_path, records, change):
    jobs = records[1]["jobs"]
    steps = jobs[0]["steps"]
    if change == "extra job":
        jobs.append(jobs[0])
    if change == "extra step":
        steps.insert(1, steps[1])
    if change == "order":
        steps[1]["name"], steps[2]["name"] = steps[2]["name"], steps[1]["name"]
    if change == "duplicate":
        steps[-1]["number"] = steps[-2]["number"]
    if change == "boolean":
        steps[0]["number"] = True
    save(tmp_path, records)
    denied(invoke(tmp_path))


@pytest.mark.parametrize(
    "pins",
    [
        {"attempt": "1"},
        {"job": "94"},
        {"run": "43"},
        {"branch": "main"},
        {"event": "workflow_dispatch"},
        {"commit": COMMIT[:7]},
        {"commit": "b" * 40},
    ],
)
def test_expectations_are_separate(tmp_path, records, pins):
    save(tmp_path, records)
    denied(invoke(tmp_path, **pins))


@pytest.mark.parametrize("name", ["run", "jobs"])
@pytest.mark.parametrize("defect", ["missing", "truncated", "duplicate", "link", "oversize", "nan"])
def test_incomplete_or_ambiguous_json(tmp_path, records, name, defect):
    save(tmp_path, records)
    file = tmp_path / f"{name}.json"
    data = file.read_bytes()
    if defect == "missing":
        file.unlink()
    elif defect == "link":
        file.rename(tmp_path / "other")
        file.symlink_to("other")
    elif defect == "duplicate":
        # The second conclusion wins with an ordinary JSON parser.
        file.write_bytes(data.replace(b'"conclusion":', b'"conclusion":"failure","conclusion":', 1))
    elif defect == "truncated":
        file.write_bytes(data[:-1])
    elif defect == "nan":
        file.write_bytes(b'{"unknown": NaN,' + data[1:])
    else:
        file.write_bytes(data + b" " * (1024 * 1024))
    denied(invoke(tmp_path))


@pytest.mark.parametrize("mixed", ["run", "jobs", "both"])
def test_run_and_jobs_must_be_separate_records(tmp_path, records, mixed):
    run, page = records
    combined = run | page
    save(tmp_path, (run if mixed == "jobs" else combined, page if mixed == "run" else combined))
    denied(invoke(tmp_path))
