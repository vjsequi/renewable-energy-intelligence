"""Offline EUR sensitivity analysis of paired, one-hour REI capacity traces."""

import argparse
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "sample.json"
MONTH_HOURS = 30 * 24
GIB = 2**30
TIB = 2**40


def validate_settings(settings):
    schema = json.loads(SAMPLE.read_text())
    if not isinstance(settings, dict) or settings.keys() != schema.keys():
        raise ValueError("expected usage and rates_eur")
    for section, values in settings.items():
        if not isinstance(values, dict) or values.keys() - schema[section].keys():
            raise ValueError(f"unknown or malformed {section}")
        for key, value in values.items():
            if section == "rates_eur" and value is None:
                continue
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                raise ValueError(f"invalid {key}")
    usage = settings["usage"]
    if usage.keys() != schema["usage"].keys():
        raise ValueError("missing usage assumptions")
    if not 0 < usage["pilot_active_hours"] <= MONTH_HOURS:
        raise ValueError("pilot_active_hours must be within a 30-day month")
    if usage["queries_per_build"] == 0 or usage["billed_mib_per_query"] == 0:
        raise ValueError("assume positive queries and billed size for this on-demand model")


def validate_traces(traces):
    expected = {(6, 10), (500, 500), (500, 550)}
    remaining = {(s, v, r) for s, v in expected for r in ("direct", "cache")}
    workloads = {}
    for trace in traces:
        sites, viewers, route = trace["sites"], trace["viewers"], trace["route"]
        if (sites, viewers, route) not in remaining or trace["virtual_minutes"] != 60:
            raise ValueError("expected paired one-hour traces")
        remaining.remove((sites, viewers, route))
        counts = trace["counters"]
        channels = tuple(trace["channels"][c]["reads"] for c in ("dashboard", "chat", "mcp"))
        workload = (trace["reports"], counts["intake_bytes"], *channels)
        if workloads.setdefault((sites, viewers), workload) != workload:
            raise ValueError("different trace workloads")
        for value in (
            *workload,
            *(counts[k] for k in ("response_bytes", "evidence_bytes", "builds", "reused")),
        ):
            if type(value) is not int or value < 0:
                raise ValueError("invalid trace count")
        if counts["builds"] + counts["reused"] != sum(channels) or (
            route == "direct" and counts["reused"]
        ):
            raise ValueError("inconsistent trace reads")
    if remaining:
        raise ValueError("missing trace")


def estimate(trace, scenario, settings):
    p = settings["usage"]
    rates = settings["rates_eur"]
    counts = trace["counters"]
    hours = 1 if scenario == "trial" else MONTH_HOURS
    active = p["pilot_active_hours"] if scenario == "pilot" else hours
    # In unattended pilot hours the six sites continue five-minute submissions.
    idle_reports = (hours - active) * trace["sites"] * 12
    reports = active * trace["reports"] + idle_reports
    reads = active * sum(trace["channels"][c]["reads"] for c in ("dashboard", "chat", "mcp"))
    requests = reports + reads
    builds = counts["builds"] * active
    queries = builds * p["queries_per_build"]
    cache_builds = builds if trace["route"] == "cache" else 0
    lookups = reads if trace["route"] == "cache" else 0
    evidence = (
        counts["evidence_bytes"] * active + idle_reports * p["evidence_bytes_per_idle_report"]
    )
    messages = reports * p["message_bytes_per_report"]
    # Attribute lifetime storage to newly created bytes, including for a finite trial.
    usage = {
        "bigquery_tib": queries * p["billed_mib_per_query"] / 2**20,
        "firestore_reads_100k": lookups * p["firestore_reads_per_request"] / 100_000,
        "firestore_writes_100k": cache_builds * p["firestore_writes_per_build"] / 100_000,
        "firestore_deletes_100k": cache_builds * p["firestore_deletes_per_build"] / 100_000,
        "firestore_gib_month": cache_builds
        * p["firestore_bytes_per_build"]
        / GIB
        * p["firestore_storage_hours"]
        / MONTH_HOURS,
        "run_requests_million": requests / 1_000_000,
        "run_vcpu_seconds": requests * p["run_vcpu_seconds_per_request"],
        "run_gib_seconds": requests * p["run_gib_seconds_per_request"],
        "pubsub_standard_tib": 2 * messages / TIB,  # publish and change subscription
        "pubsub_export_tib": 2 * messages / TIB,  # warehouse and archive
        "pubsub_gib_month": messages / GIB * p["broker_days"] / 30,
        "warehouse_gib_month": messages / GIB * p["raw_and_evidence_months"],
        "evidence_gib_month": evidence / GIB * p["raw_and_evidence_months"],
        "archive_gib_month": messages / GIB * p["archive_days"] / 30,
        "archive_writes_1k": hours * p["archive_objects_per_hour"] / 1000,
        "log_ingestion_gib": requests * p["log_bytes_per_request"] / GIB,
        "egress_gib": counts["response_bytes"] * active / GIB,
        "weather_month": int(scenario == "pilot"),
    }
    missing = sorted(key for key, units in usage.items() if units and rates.get(key) is None)
    charges = {
        key: None if key in missing else units * (rates.get(key) or 0)
        for key, units in usage.items()
    }
    subtotal = round(math.fsum(charge for charge in charges.values() if charge is not None), 6)
    return {
        "scenario": scenario,
        "sites": trace["sites"],
        "viewers": trace["viewers"],
        "route": trace["route"],
        "active_hours": active,
        "reports": reports,
        "reads": reads,
        "queries": queries,
        "usage": usage,
        "charges_eur": charges,
        "missing_rates": missing,
        "priced_subtotal_eur": subtotal,
        "modeled_total_eur": None if missing else subtotal,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capacity", type=Path, default=HERE.parent / "capacity.json")
    parser.add_argument("--assumptions", type=Path, default=SAMPLE)
    args = parser.parse_args()
    try:
        settings = json.loads(args.assumptions.read_bytes())
        validate_settings(settings)
        raw = args.capacity.read_bytes()
        traces = json.loads(raw)
        validate_traces(traces)
        rows = [
            estimate(trace, scenario, settings)
            for trace in traces
            for scenario in ("trial", "sustained", "pilot")
            if scenario != "pilot" or trace["sites"] == 6
        ]
        report = {
            "status": "Illustrative EUR only. Regional rates and billed usage unverified.",
            "capacity_sha256": hashlib.sha256(raw).hexdigest(),
            "recorded": traces,
            "assumptions": settings,
            "rows": rows,
        }
        print(json.dumps(report, indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
