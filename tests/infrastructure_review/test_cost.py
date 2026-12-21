"""Exercise the offline estimator as an operator would, with no SDK or account."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

OPS = Path(__file__).resolve().parents[2] / "ops"
SCRIPT = OPS / "infrastructure-review" / "cost.py"


def run_model(*args):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        check=False,
        capture_output=True,
        text=True,
        timeout=10,
    )


def estimates(*args):
    result = run_model(*args)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def index(report):
    return {(r["scenario"], r["viewers"], r["route"]): r for r in report["rows"]}


def test_traces_are_paired_and_scan_budget_is_never_billed():
    report = estimates()
    rows = index(report)
    assert len(rows) == 14  # six one-hour, six sustained, two pilot profiles
    direct = rows["trial", 10, "direct"]
    assert (direct["reads"], direct["reports"], direct["queries"]) == (2956, 127, 2956)
    # The trace's 72,646,656 bytes are a local allowance. Here 2,956 jobs each bill 10 MiB.
    assert direct["usage"]["bigquery_tib"] == pytest.approx(29560 / 1048576)
    assert direct["usage"]["firestore_reads_100k"] == 0
    assert rows["sustained", 500, "direct"]["queries"] == 88966080
    assert rows["sustained", 500, "cache"]["queries"] == 86406480
    assert rows["sustained", 550, "cache"]["queries"] == 86579280


def test_cache_pays_for_all_lookups_and_only_builds_publish():
    row = index(estimates())["trial", 10, "cache"]
    assert row["queries"] == 253
    assert row["usage"]["firestore_reads_100k"] == pytest.approx(0.05912)
    assert row["usage"]["firestore_writes_100k"] == pytest.approx(0.00759)
    assert row["usage"]["firestore_deletes_100k"] == pytest.approx(0.00506)


def test_pilot_keeps_collecting_when_no_dashboard_is_open():
    row = index(estimates())["pilot", 10, "direct"]
    assert (row["reads"], row["reports"]) == (94592, 53600)
    assert row["usage"]["run_requests_million"] == pytest.approx(0.148192)
    assert row["usage"]["archive_gib_month"] > 0
    assert row["missing_rates"] == ["weather_month"]
    assert row["modeled_total_eur"] is None
    assert row["priced_subtotal_eur"] > 0


def test_rates_and_units_are_configurable_without_imputing_missing_prices(tmp_path):
    settings = estimates()["assumptions"]
    settings["usage"]["billed_mib_per_query"] = 16
    settings["rates_eur"] = {name: 0 for name in settings["rates_eur"]}
    settings["rates_eur"]["bigquery_tib"] = 8
    del settings["rates_eur"]["firestore_reads_100k"]
    config = tmp_path / "rates.json"
    config.write_text(json.dumps(settings))
    rows = index(estimates("--assumptions", str(config)))
    # 2,956 queries at 16 MiB and €8/TiB = €0.36083984375 before rounding.
    assert rows["trial", 10, "direct"]["modeled_total_eur"] == pytest.approx(0.36084, abs=1e-6)
    cache = rows["trial", 10, "cache"]
    assert cache["missing_rates"] == ["firestore_reads_100k"]
    assert cache["charges_eur"]["firestore_reads_100k"] is None
    assert cache["modeled_total_eur"] is None


@pytest.mark.parametrize("value", [-1, True, float("inf")])
def test_bad_prices_fail_closed(tmp_path, value):
    settings = estimates()["assumptions"]
    settings["rates_eur"]["bigquery_tib"] = value
    config = tmp_path / "bad.json"
    config.write_text(json.dumps(settings))
    result = run_model("--assumptions", str(config))
    assert result.returncode == 2 and not result.stdout


@pytest.mark.parametrize("fault", ["duration", "route", "mismatch", "reused"])
def test_noncomparable_traces_are_rejected(tmp_path, fault):
    traces = json.loads((OPS / "capacity.json").read_text())
    match fault:
        case "duration":
            traces[0]["virtual_minutes"] = 1
        case "route":
            traces.pop()
        case "mismatch":
            traces[1]["reports"] += 1
        case "reused":
            traces[1]["counters"]["reused"] += 1
    capacity = tmp_path / "bad-traces.json"
    capacity.write_text(json.dumps(traces))
    result = run_model("--capacity", str(capacity))
    assert result.returncode == 2 and "trace" in result.stderr.lower()
    assert not result.stdout


def test_changed_scan_proxy_and_local_cpu_do_not_change_bill(tmp_path):
    traces = json.loads((OPS / "capacity.json").read_text())
    traces[0]["counters"]["scan_budget_bytes"] = 2**40
    traces[0]["cpu_s"] = 800
    capacity = tmp_path / "synthetic.json"
    capacity.write_text(json.dumps(traces))
    report = estimates("--capacity", str(capacity))
    baseline = estimates()
    assert report["rows"] == baseline["rows"]
    assert report["capacity_sha256"] != baseline["capacity_sha256"]
    assert report["recorded"][0]["counters"]["scan_budget_bytes"] == 2**40


@pytest.mark.parametrize(
    ("key", "value"),
    [("pilot_active_hours", 721), ("billed_mib_per_query", 0), ("queries_per_build", 0)],
)
def test_invalid_utilization_cannot_erase_query_costs(tmp_path, key, value):
    settings = estimates()["assumptions"]
    settings["usage"][key] = value
    config = tmp_path / "invalid.json"
    config.write_text(json.dumps(settings))
    result = run_model("--assumptions", str(config))
    assert result.returncode == 2 and not result.stdout
