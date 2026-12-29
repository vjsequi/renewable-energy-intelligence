"""Compare saved REI source job records and optional build evidence. Never promote."""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from itertools import takewhile
from pathlib import Path

REPOSITORY = {"id": 1502582875, "full_name": "vjsequi/renewable-energy-intelligence"}
ACTIONS = f"https://api.github.com/repos/{REPOSITORY['full_name']}/actions"
WORKFLOW_ID = 464054097
WORKFLOW = ".github/workflows/rei-ci.yml"
NAME = "REI isolated source checks"
STEPS = (
    "Set up job",
    "Fetch the event commit without persisting credentials",
    "Build twice and test the exported source",
    "Complete job",
)
SUCCESS = {"status": "completed", "conclusion": "success"}
LIMIT = 1024 * 1024


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def invalid_constant(_):
    raise ValueError


def bounded_bytes(path, limit=LIMIT):
    if path.is_symlink() or not path.is_file():
        raise ValueError
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError
    return data


def read(path):
    data = bounded_bytes(path)
    record = json.loads(
        data.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid_constant
    )
    if not isinstance(record, dict):
        raise TypeError
    return record, hashlib.sha256(data).hexdigest()


def match(record, **expected):
    """Compare selected fields with exact JSON types. In particular, True equals 1 in Python."""
    if not isinstance(record, dict):
        raise TypeError
    for key, value in expected.items():
        actual = record.get(key)
        if type(actual) is not type(value) or actual != value:
            raise ValueError


def command_group(block):
    """Reconstruct the runner echo for a reviewed literal run block, without executing it."""
    script = [
        row[10:]
        for row in takewhile(lambda row: not row or row.startswith(" " * 10), block.splitlines())
    ]
    return [
        "##[group]Run " + script[0],
        *(f"\033[36;1m{line}\033[0m" for line in script),
        "shell: /usr/bin/bash -e {0}",
    ]


def check_times(stamps, job, fetch, build):
    """Compare every group to its own REST interval at whole-second precision."""
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    previous = datetime.strptime(job["started_at"], fmt)
    end = datetime.strptime(job["completed_at"], fmt)
    boundaries = (0, fetch, build, len(stamps) - 1, len(stamps))
    for i, step in enumerate(job["steps"]):
        start = datetime.strptime(step["started_at"], fmt)
        finish = datetime.strptime(step["completed_at"], fmt)
        first = datetime.strptime(stamps[boundaries[i]][:19] + "Z", fmt)
        last = datetime.strptime(stamps[boundaries[i + 1] - 1][:19] + "Z", fmt)
        if not previous <= start <= first <= last <= finish <= end:
            raise ValueError
        previous = finish


def log_measurements(data, job, commit, workflow):
    """Accept the protected job's output, never the printed shell script or an earlier step."""
    stamps = []
    lines = []
    for row in data.decode("utf-8-sig").splitlines():
        stamp, _, message = row.partition(" ")
        if not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{7}Z", stamp
        ):
            raise ValueError
        # Preserve the seventh fractional digit when checking order within a second.
        if stamps and stamp < stamps[-1]:
            raise ValueError
        datetime.strptime(stamp[:19], "%Y-%m-%dT%H:%M:%S")
        stamps.append(stamp)
        lines.append(message)

    def unique_line(value):
        if lines.count(value) != 1:
            raise ValueError
        return lines.index(value)

    image = unique_line("##[group]Runner Image")
    permissions = unique_line("##[group]GITHUB_TOKEN Permissions")
    fetch, build = (i for i, line in enumerate(lines) if line.startswith("##[group]Run "))
    source = unique_line(f"From https://github.com/{REPOSITORY['full_name']}")
    if not image < permissions < fetch < source < build:
        raise ValueError
    check_times(stamps, job, fetch, build)
    image_end = lines.index("##[endgroup]", image)
    if image_end >= permissions or lines[image + 1] != "Image: ubuntu-24.04":
        raise ValueError
    if any(line.startswith(("Image:", "Version:")) for line in lines[image + 3 : permissions]):
        raise ValueError
    version = re.fullmatch(r"Version: ([0-9]{8}\.[0-9]+\.[0-9]+)", lines[image + 2])
    if not version or lines[permissions + 1 : permissions + 4] != [
        "Contents: read",
        "Metadata: read",
        "##[endgroup]",
    ]:
        raise ValueError
    # Exactly two literal blocks in the reviewed workflow. Fail closed if its layout changes.
    _, fetch_block, build_block = workflow.decode("utf-8").split("\n        run: |\n")
    if lines[fetch - 1 : source] != [
        "Complete job name: source",
        *command_group(fetch_block),
        "env:",
        "  GH_TOKEN: ***",
        "##[endgroup]",
    ]:
        raise ValueError
    if source + 2 != build or not re.fullmatch(
        rf" \* branch +{commit} -> FETCH_HEAD", lines[source + 1]
    ):
        raise ValueError

    # Fail on missing, duplicated, reordered or additional output, including a partial build.
    expected = [*command_group(build_block), "##[endgroup]"]
    output = build + len(expected)
    if lines[build:output] != expected:
        raise ValueError
    labels = ("Candidate report", "Candidate excluding tools", "Tools")
    if lines[output + 3 :] != ["Cleaning up orphan processes"]:
        raise ValueError
    hashes = []
    for index, label in enumerate(labels):
        if sum(line.startswith(label + " SHA-256") for line in lines) != 1:
            raise ValueError
        suffix = r" \(HOLD\)" if index == 0 else ""
        found = re.fullmatch(label + r" SHA-256 ([0-9a-f]{64})" + suffix, lines[output + index])
        if not found:
            raise ValueError
        hashes.append(found[1])
    return version[1], hashes


def compare_build(args, job):
    # Only import from the separate, reviewed verifier checkout. Never import from the tar.
    if not __package__:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from ci import candidate

    log = bounded_bytes(args.job_log)
    if hashlib.sha256(log).hexdigest() != args.log_sha256:
        raise ValueError
    workflow = bounded_bytes(candidate.ROOT / WORKFLOW)
    version, hosted = log_measurements(log, job, args.commit, workflow)
    raw = bounded_bytes(args.report, candidate.REPORT_LIMIT - 1)
    full, other, tools = candidate.report_digests(raw, args.commit)
    report = json.loads(raw)
    match(
        report, digest=args.archive_sha256, materials=candidate.PINS, inventory=candidate.INVENTORY
    )
    for path in candidate.RECIPE_FILES:
        data = workflow if path == WORKFLOW else bounded_bytes(candidate.ROOT / path)
        if hashlib.sha256(data).hexdigest() != report["recipe"][path]:
            raise ValueError
    if args.archive.is_symlink() or not args.archive.is_file():
        raise ValueError
    with args.archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != args.archive_sha256:
            raise ValueError
    # With all other fields equal, the full report must change iff the tools change.
    if hosted[1] != other or (hosted[0] == full) != (hosted[2] == tools):
        raise ValueError
    return {
        "logSha256": args.log_sha256,
        "archiveSha256": args.archive_sha256,
        "runnerImageVersion": version,
        "reportSha256": full,
        "hostedReportSha256": hosted[0],
        "excludingToolsSha256": other,
        "toolsSha256": tools,
        "hostedToolsSha256": hosted[2],
        "excludingToolsMatched": True,
        "toolsMatched": hosted[2] == tools,
        "fullReportMatched": hosted[0] == full,
    }


def compare(args):
    if not re.fullmatch("[0-9a-f]{40}", args.commit) or min(args.run, args.attempt, args.job) < 1:
        raise ValueError
    run, run_sha = read(args.run_file)
    page, jobs_sha = read(args.jobs_file)
    if "jobs" in run or "total_count" in run or set(page) != {"total_count", "jobs"}:
        raise ValueError
    run_url = f"{ACTIONS}/runs/{args.run}"
    web = f"https://github.com/{REPOSITORY['full_name']}/actions/runs/{args.run}"
    shared = dict(SUCCESS, head_sha=args.commit, head_branch=args.branch, run_attempt=args.attempt)
    match(
        run,
        **shared,
        id=args.run,
        event=args.event,
        workflow_id=WORKFLOW_ID,
        name=NAME,
        url=run_url,
        html_url=web,
        workflow_url=f"{ACTIONS}/workflows/{WORKFLOW_ID}",
        jobs_url=f"{run_url}/attempts/{args.attempt}/jobs",
        referenced_workflows=[],
    )
    if run.get("path") not in (WORKFLOW, f"{WORKFLOW}@refs/heads/{args.branch}"):
        raise ValueError
    match(run.get("repository"), **REPOSITORY)
    match(run.get("head_repository"), **REPOSITORY)
    match(run.get("head_commit"), id=args.commit)

    # A single page is sufficient only for this one-job workflow.
    match(page, total_count=1)
    jobs = page.get("jobs")
    if not isinstance(jobs, list) or len(jobs) != 1:
        raise ValueError
    job = jobs[0]
    match(
        job,
        **shared,
        name="source",
        workflow_name=NAME,
        run_id=args.run,
        id=args.job,
        labels=["ubuntu-24.04"],
        run_url=run_url,
        html_url=f"{web}/job/{args.job}",
        url=f"{ACTIONS}/jobs/{args.job}",
    )
    steps = job.get("steps")
    if not isinstance(steps, list):
        raise TypeError
    previous = 0
    for step, name in zip(steps, STEPS, strict=True):
        match(step, **SUCCESS, name=name)
        number = step.get("number")
        if type(number) is not int or number <= previous:
            raise ValueError
        previous = number

    evidence = (args.job_log, args.log_sha256, args.report, args.archive, args.archive_sha256)
    extra = {}
    if any(v is not None for v in evidence):
        if not all(evidence):
            raise ValueError
        extra = compare_build(args, job)
    return {
        **extra,
        "source": args.commit,
        "branch": args.branch,
        "event": args.event,
        "run": args.run,
        "attempt": args.attempt,
        "job": args.job,
        "runSha256": run_sha,
        "jobsSha256": jobs_sha,
        "metadataMatched": True,
        "authenticatedBuilder": False,
        "approved": False,
        "promotion": "HOLD",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("run_file", type=Path)
    parser.add_argument("jobs_file", type=Path)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--branch", required=True, choices=("main", "codex/001-portfolio-lld"))
    parser.add_argument("--event", required=True, choices=("push", "workflow_dispatch"))
    for key in ("run", "attempt", "job"):
        parser.add_argument(f"--{key}", type=int, required=True)
    build = parser.add_argument_group("Full comparison (supply all five options together)")
    build.add_argument("--job-log", type=Path)
    build.add_argument("--log-sha256", help="Separately retained SHA-256 for this job log")
    build.add_argument("--report", type=Path, help="Local portable report")
    build.add_argument("--archive", type=Path, help="Local source tar")
    build.add_argument("--archive-sha256", help="Separately retained source tar SHA-256")
    args = parser.parse_args()
    try:
        record = compare(args)
    except (OSError, TypeError, ValueError, RecursionError, KeyError, IndexError, ImportError):
        sys.exit("HOLD. Actions evidence missing, invalid or inconsistent.")
    print(json.dumps(record, sort_keys=True))


if __name__ == "__main__":
    main()
