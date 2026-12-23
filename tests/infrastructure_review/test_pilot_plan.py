"""Use synthetic Terraform events. Never log a plan or consult a provider."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

CHECK = Path("ops/infrastructure-review/check_pilot_plan.py")
FILE = "tests/pilot_review.tftest.hcl"
RUN = "pilot_access_and_replay"


def fixture():
    addresses = [
        "google_storage_bucket.archive",
        "google_storage_bucket_iam_member.export",
        "google_bigquery_table.receipts",
        "google_bigquery_table_iam_member.export",
    ]
    for site in ("S01", "S02", "S03", "W01", "W02", "W03"):
        addresses.append(f'google_service_account.sender["{site}"]')
    for task in ("intake", "archive", "warehouse", "monitor", "changes"):
        addresses.append(f'google_service_account.workload["{task}"]')
    for writer in ("warehouse", "archive"):
        addresses.extend(
            [
                f"google_project_iam_custom_role.{writer}",
                f"google_pubsub_subscription.{writer}",
                f'google_service_account_iam_member.export_token["{writer}"]',
            ]
        )
    for zone in ("raw", "replay"):
        addresses.append(f'google_bigquery_dataset.zone["{zone}"]')
    for stream in ("receipts", "progress"):
        addresses.extend(
            [
                f'google_pubsub_topic.events["{stream}"]',
                f'google_pubsub_topic_iam_member.intake["{stream}"]',
            ]
        )
    for consumer in ("changes", "progress"):
        addresses.extend(
            [
                f'google_pubsub_subscription.consumer["{consumer}"]',
                f'google_pubsub_subscription_iam_member.consume["{consumer}"]',
            ]
        )
    rows = [
        {
            "address": a,
            "mode": "managed",
            "provider_name": "registry.terraform.io/hashicorp/google",
            "change": {"actions": ["create"]},
        }
        for a in addresses
    ]
    return [
        {
            "type": "test_run",
            "test_run": {"progress": "complete", "run": RUN, "path": FILE, "status": "pass"},
        },
        {
            "type": "test_plan",
            "@testfile": FILE,
            "@testrun": RUN,
            "test_plan": {"resource_changes": rows},
        },
        {
            "type": "test_summary",
            "test_summary": {
                "status": "pass",
                "passed": 1,
                "failed": 0,
                "errored": 0,
                "skipped": 0,
            },
        },
    ]


def check(events, success=False):
    lines = [json.dumps(event) if isinstance(event, dict) else event for event in events]
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(CHECK)],
        input="\n".join(lines) + "\n",
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )
    if success:
        assert result.returncode == 0
        assert "31" in result.stdout and "HOLD" in result.stdout
    else:
        assert result.returncode == 1 and not result.stdout
        assert "HOLD" in result.stderr and "private-marker" not in result.stderr


def test_pilot_inventory_does_not_depend_on_change_order():
    events = fixture()
    events[1]["test_plan"]["resource_changes"].reverse()
    check(events, success=True)


@pytest.mark.parametrize(
    "case", ["extra", "omission", "duplicate", "replacement", "delete", "provider", "mode"]
)
def test_pilot_rejects_unreviewed_change(case):
    events = fixture()
    rows = events[1]["test_plan"]["resource_changes"]
    extra = dict(rows[0], address="google_project_iam_member.private-marker")
    if case == "extra":
        rows.append(extra)
    elif case == "omission":
        rows.pop()
    elif case == "duplicate":
        rows.append(rows[0])
    elif case == "replacement":
        rows[1] = extra
    elif case == "delete":
        rows[0]["change"]["actions"] = ["delete", "create"]
    elif case == "provider":
        rows[0]["provider_name"] = "private-marker"
    else:
        rows[0]["mode"] = "data"
    check(events)


@pytest.mark.parametrize(
    "case",
    [
        "other-run",
        "wrong-file",
        "failed",
        "skipped",
        "no-run",
        "no-plan",
        "no-summary",
        "two-plans",
        "two-results",
        "invalid",
        "repeated-key",
        "error",
        "boolean",
    ],
)
def test_pilot_rejects_ambiguous_or_incomplete_evidence(case):
    events = fixture()
    run, plan, summary = events
    if case == "other-run":
        plan["@testrun"] = "private-marker"
    elif case == "wrong-file":
        run["test_run"]["path"] = "private-marker"
    elif case == "failed":
        run["test_run"]["status"] = "fail"
    elif case == "skipped":
        summary["test_summary"]["skipped"] = 1
    elif case == "boolean":
        summary["test_summary"]["passed"] = True
    elif case == "two-plans":
        events.insert(1, plan)
    elif case == "two-results":
        events.append(summary)
    elif case == "invalid":
        events.insert(0, "private-marker")
    elif case == "error":
        events.insert(0, {"type": "diagnostic", "@level": "error"})
    elif case == "repeated-key":
        events[1] = json.dumps(plan).replace(
            '"address":', '"address":"private-marker","address":', 1
        )
    else:
        del events[["no-run", "no-plan", "no-summary"].index(case)]
    check(events)
