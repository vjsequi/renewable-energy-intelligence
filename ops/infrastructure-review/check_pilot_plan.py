"""Check a single, fresh Terraform mock plan. Never echo the raw test stream."""

import json
import sys

FILE = "tests/pilot_review.tftest.hcl"
RUN = "pilot_access_and_replay"

# Review changes against the pilot design before changing this inventory. A
# separate block would be invisible to assertions about the existing maps.
EXPECTED = {
    'google_bigquery_dataset.zone["raw"]',
    'google_bigquery_dataset.zone["replay"]',
    "google_bigquery_table.receipts",
    "google_bigquery_table_iam_member.export",
    "google_project_iam_custom_role.archive",
    "google_project_iam_custom_role.warehouse",
    "google_pubsub_subscription.archive",
    "google_pubsub_subscription.warehouse",
    'google_pubsub_subscription.consumer["changes"]',
    'google_pubsub_subscription.consumer["progress"]',
    'google_pubsub_subscription_iam_member.consume["changes"]',
    'google_pubsub_subscription_iam_member.consume["progress"]',
    'google_pubsub_topic.events["progress"]',
    'google_pubsub_topic.events["receipts"]',
    'google_pubsub_topic_iam_member.intake["progress"]',
    'google_pubsub_topic_iam_member.intake["receipts"]',
    'google_service_account.sender["S01"]',
    'google_service_account.sender["S02"]',
    'google_service_account.sender["S03"]',
    'google_service_account.sender["W01"]',
    'google_service_account.sender["W02"]',
    'google_service_account.sender["W03"]',
    'google_service_account.workload["archive"]',
    'google_service_account.workload["changes"]',
    'google_service_account.workload["intake"]',
    'google_service_account.workload["monitor"]',
    'google_service_account.workload["warehouse"]',
    'google_service_account_iam_member.export_token["archive"]',
    'google_service_account_iam_member.export_token["warehouse"]',
    "google_storage_bucket.archive",
    "google_storage_bucket_iam_member.export",
}


def unique_fields(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ValueError("Duplicate field")
    return obj


def check_inventory(changes):
    remaining = EXPECTED.copy()
    for row in changes:
        if (
            row["mode"] != "managed"
            or row["provider_name"] != "registry.terraform.io/hashicorp/google"
            or row["change"]["actions"] != ["create"]
        ):
            raise ValueError("Unexpected mock action")
        remaining.remove(row["address"])
    if remaining:
        raise ValueError("Missing resources")


def check_stream(lines):
    completed = planned = summarized = False
    for line in lines:
        event = json.loads(line, object_pairs_hook=unique_fields)
        if summarized or event.get("@level") == "error":
            raise ValueError("Unexpected output")
        match event["type"]:
            case "test_run":
                run = event["test_run"]
                if completed or run["path"] != FILE or run["run"] != RUN:
                    raise ValueError("Unexpected run")
                if run["progress"] == "complete":
                    if run["status"] != "pass":
                        raise ValueError("Mock failed")
                    completed = True
            case "test_plan":
                if planned or event["@testfile"] != FILE or event["@testrun"] != RUN:
                    raise ValueError("Unexpected plan")
                check_inventory(event["test_plan"]["resource_changes"])
                planned = True
            case "test_summary":
                summary = event["test_summary"]
                counts = [summary[key] for key in ("passed", "failed", "errored", "skipped")]
                summarized = (
                    summary["status"] == "pass"
                    and all(type(n) is int for n in counts)
                    and counts == [1, 0, 0, 0]
                )
                if not summarized:
                    raise ValueError("Incomplete test")
    if not (completed and planned and summarized):
        raise ValueError("Missing evidence")


if __name__ == "__main__":
    try:
        check_stream(sys.stdin.buffer)
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError, OSError):
        sys.exit("HOLD. Check the pilot mock and its complete resource inventory.")
    print(f"Matched {len(EXPECTED)} pilot mock resources. Release remains on HOLD.")
