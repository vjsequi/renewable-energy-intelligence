"""Compare saved GitHub REST metadata for the REI source job. Never authorize promotion."""

import argparse
import hashlib
import json
import re
import sys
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


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError
    with path.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError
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

    return {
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
    args = parser.parse_args()
    try:
        record = compare(args)
    except (OSError, TypeError, ValueError, RecursionError):
        sys.exit("HOLD. Actions evidence missing, invalid or inconsistent.")
    print(json.dumps(record, sort_keys=True))


if __name__ == "__main__":
    main()
