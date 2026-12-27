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


def sha(data):
    return hashlib.sha256(data).hexdigest()


@pytest.fixture
def build(tmp_path, records):
    """The verifier gets the two expected hashes from a separate review record."""
    archive = b"private-text source bytes"
    (tmp_path / "source.tar").write_bytes(archive)
    report = {
        "source": COMMIT,
        "target": "isolated-test",
        "profile": "portable",
        "approved": False,
        "authenticatedBuilder": False,
        "promotion": "HOLD",
        "checks": {"dashboard": 26, "releaseSmoke": 4},
        "digest": sha(archive),
        "testInputs": "3" * 64,
        "inventory": "911419f687b52c156f32dbc331c44e3ccc0ffb40761dbe4408629821735fa5d3",
        "tools": dict.fromkeys(("python", "node", "git"), "4" * 64),
        "materials": {
            p: sha((ROOT / p).read_bytes())
            for p in ("pyproject.toml", "uv.lock", "terraform/.terraform.lock.hcl")
        },
        "recipe": {
            p: sha((ROOT / p).read_bytes()) for p in ("ci/candidate.py", "ci/replay.py", WORKFLOW)
        },
    }
    raw = (json.dumps(report, sort_keys=True) + "\n").encode()
    (tmp_path / "report.json").write_bytes(raw)
    tools = report.pop("tools")

    def compact(data):
        return sha(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())

    job = records[1]["jobs"][0]
    job.update(started_at="2026-12-26T19:46:00Z", completed_at="2026-12-26T19:46:07Z")
    for step in job["steps"]:
        step.update(started_at="2026-12-26T19:46:03Z", completed_at="2026-12-26T19:46:03Z")
    save(tmp_path, records)
    steps = yaml.load((ROOT / WORKFLOW).read_text(), Loader=yaml.BaseLoader)["jobs"]["source"][
        "steps"
    ]

    def commands(step):
        script = step["run"].splitlines()
        return [
            "##[group]Run " + script[0],
            *(f"\033[36;1m{line}\033[0m" for line in script),
            "shell: /usr/bin/bash -e {0}",
        ]

    lines = [
        "##[group]Runner Image Provisioner",
        "Version: 20261111.635",
        "private-text",
        "##[endgroup]",
        "##[group]Runner Image",
        "Image: ubuntu-24.04",
        "Version: 20261129.29.1",
        "##[endgroup]",
        "##[group]GITHUB_TOKEN Permissions",
        "Contents: read",
        "Metadata: read",
        "##[endgroup]",
        "Complete job name: source",
        *commands(steps[0]),
        "env:",
        "  GH_TOKEN: ***",
        "##[endgroup]",
        f"From https://github.com/{REPO}",
        f" * branch            {COMMIT} -> FETCH_HEAD",
        *commands(steps[1]),
        "##[endgroup]",
        f"Candidate report SHA-256 {sha(raw)} (HOLD)",
        f"Candidate excluding tools SHA-256 {compact(report)}",
        f"Tools SHA-256 {compact(tools)}",
        "Cleaning up orphan processes",
    ]
    log = "".join(f"2026-12-26T19:46:03.1234567Z {s}\n" for s in lines)
    return log, sha(archive)


def verify_build(tmp_path, build, **changes):
    log, archive_pin = build
    data = log.encode("utf-8-sig")
    (tmp_path / "job.log").write_bytes(data)
    flags = {
        "job-log": "job.log",
        "log-sha256": sha(data),
        "report": "report.json",
        "archive": "source.tar",
        "archive-sha256": archive_pin,
    } | changes
    return invoke(tmp_path, **{k: v for k, v in flags.items() if v is not None})


@pytest.mark.parametrize("different", [False, True])
def test_protected_build_compares_report_and_archive_but_keeps_hold(tmp_path, build, different):
    log, pin = build
    if different:
        for index in (-4, -2):
            token = log.splitlines()[index].split("SHA-256 ")[1].split()[0]
            log = log.replace(token, "7" * 64)
    result = verify_build(tmp_path, (log, pin))
    assert result.returncode == 0 and not result.stderr and b"private-text" not in result.stdout
    record = json.loads(result.stdout)
    assert record["metadataMatched"] and record["promotion"] == "HOLD"
    assert record["approved"] is record["authenticatedBuilder"] is False
    assert record["archiveSha256"] == pin
    assert record["logSha256"] == sha((tmp_path / "job.log").read_bytes())
    assert record["reportSha256"] == sha((tmp_path / "report.json").read_bytes())
    assert record["excludingToolsMatched"] is True
    assert record["toolsMatched"] is record["fullReportMatched"] is (not different)
    assert record["runnerImageVersion"] == "20261129.29.1"


@pytest.mark.parametrize(
    "before,after",
    [
        ("Contents: read", "Contents: write"),
        ("Metadata: read", "Metadata: read\n2026-12-26T19:46:03.1234567Z Packages: write"),
        ("GITHUB_TOKEN Permissions", "Extra permissions"),
        ("ubuntu-24.04", "ubuntu-22.04"),
        ("20261129.29.1", "private-text"),
        ("20261129.29.1", "20261129.29.1\n2026-12-26T19:46:03.1234567Z Image: ubuntu-22.04"),
        ("20261129.29.1", "20261129.29.1\n2026-12-26T19:46:03.1234567Z Version: 20261130.30.1"),
        ("03.1234567Z Tools SHA-256", "03.1234566Z Tools SHA-256"),
        ("03.1234567Z Cleaning up", "04.1234567Z Cleaning up"),
        (COMMIT, "b" * 40),
        (REPO, "other/repo"),
        ("name: source", "name: other"),
        ("19:46:03", "19:46:10"),
        ("19:46:03", "19:45:59"),
        ("(HOLD)", "(PASS)"),
        ("Tools SHA-256", "private-text"),
        ("Tools SHA-256", "Tools SHA-256\n2026-12-26T19:46:03.1234567Z Tools SHA-256"),
        ("Cleaning up orphan processes", "private-text"),
        ("Candidate report", "private-text\n2026-12-26T19:46:03.1234567Z Candidate report"),
        ("Run set +x", "Run set -x"),
        ("ci/candidate.py", "ci/private-text.py"),
        ("--report-digests", "--private-text"),
        ("shell: /usr/bin/bash -e {0}", "shell: private-text"),
        ("  GH_TOKEN: ***", "  GH_TOKEN: private-text"),
        ("env:", "env:\n2026-12-26T19:46:03.1234567Z   EXTRA: private-text"),
        ("Run set +x", "Run set +x\n2026-12-26T19:46:03.1234567Z ##[group]Run unexpected"),
        (
            "##[group]Runner Image\n",
            "##[group]Runner Image\n2026-12-26T19:46:03.1234567Z ##[group]Runner Image\n",
        ),
    ],
)
def test_even_a_pinned_log_must_describe_the_expected_build(tmp_path, build, before, after):
    log, pin = build
    assert before in log
    denied(verify_build(tmp_path, (log.replace(before, after), pin)))


@pytest.mark.parametrize("index", [-4, -3, -2])
def test_single_changed_fingerprint_is_inconsistent(tmp_path, build, index):
    log, pin = build
    digest = log.splitlines()[index].split("SHA-256 ")[1].split()[0]
    denied(verify_build(tmp_path, (log.replace(digest, "f" * 64), pin)))


@pytest.mark.parametrize("step", [0, 1, 2, 3])
def test_log_must_fit_the_step_it_describes(tmp_path, build, records, step):
    records[1]["jobs"][0]["steps"][step].update(
        started_at="2026-12-26T19:46:04Z", completed_at="2026-12-26T19:46:05Z"
    )
    save(tmp_path, records)
    denied(verify_build(tmp_path, build))


@pytest.mark.parametrize("flag", ["job-log", "log-sha256", "archive", "archive-sha256", "report"])
def test_partial_build_request_cannot_fall_back_to_metadata(tmp_path, build, flag):
    denied(verify_build(tmp_path, build, **{flag: None}))


@pytest.mark.parametrize(
    "case",
    [
        "archive",
        "log-pin",
        "archive-pin",
        "report",
        "link",
        "unrelated-job",
        "malformed",
        "oversize",
    ],
)
def test_build_evidence_requires_the_original_files_and_pins(tmp_path, build, records, case):
    flags = {}
    if case == "archive":
        (tmp_path / "source.tar").write_bytes(b"private-text")
    if case == "log-pin":
        flags["log-sha256"] = "b" * 64
    if case == "archive-pin":
        flags["archive-sha256"] = "b" * 64
    if case == "report":
        report = tmp_path / "report.json"
        report.write_bytes(report.read_bytes().replace(b"3333", b"4444"))
    if case == "link":
        (tmp_path / "alias").symlink_to(tmp_path / "report.json")
        flags["report"] = "alias"
    if case == "unrelated-job":
        records[1]["jobs"][0]["started_at"] = "2026-12-27T19:46:00Z"
        save(tmp_path, records)
    if case == "malformed":
        (tmp_path / "report.json").write_bytes(b'{"private-text":true}\n')
    if case == "oversize":
        build = ("x" * 1048576 + build[0], build[1])
    denied(verify_build(tmp_path, build, **flags))


@pytest.mark.parametrize(
    "field,key",
    [
        ("recipe", WORKFLOW),
        ("recipe", "ci/candidate.py"),
        ("recipe", "ci/replay.py"),
        ("materials", "uv.lock"),
        ("inventory", None),
        ("digest", None),
        ("source", None),
    ],
)
def test_consistent_claims_still_require_the_reviewed_inputs(tmp_path, build, field, key):
    """The report and the log agree with each other, but disagree with the reviewer."""
    log, pin = build
    path = tmp_path / "report.json"
    old = path.read_bytes()
    record = json.loads(old)
    if key:
        record[field][key] = "e" * 64
    else:
        record[field] = "e" * len(record[field])
    revised = (json.dumps(record, sort_keys=True) + "\n").encode()
    path.write_bytes(revised)
    del record["tools"]
    other = sha(json.dumps(record, sort_keys=True, separators=(",", ":")).encode())
    previous = log.splitlines()[-3].split()[-1]
    changed = log.replace(sha(old), sha(revised)).replace(previous, other)
    denied(verify_build(tmp_path, (changed, pin)))
