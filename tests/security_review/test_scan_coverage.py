"""ST-10A/B/C. A digest alone cannot establish coverage of a new review packet."""

import hashlib
import io
import json
import subprocess
import sys
import tarfile
from importlib import import_module
from pathlib import Path

import pytest

review = import_module("ops.security-review.reconcile")
ROOT = Path(__file__).resolve().parents[2]
REVISION = "4" * 40
PYTHON = "services/pilot.py"
DASHBOARD = "clients/dashboard/day.js"
CI = "ci/build.py"
EXITS = {
    "bandit": 1,
    "ci-bandit": 0,
    "ruff": 0,
    "ci-ruff": 1,
    "eslint": 0,
    "secrets": 0,
    "history": 1,
    "sbom": 0,
    "checkov": 1,
}


def save(path, data):
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def archive(path, names, revision=REVISION):
    with tarfile.open(path, "w", pax_headers={"comment": revision}) as tar:
        for name in names:
            entry = tarfile.TarInfo(name)
            entry.size = 1
            tar.addfile(entry, io.BytesIO(b"x"))
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def packet(tmp_path):
    manifest = json.loads((ROOT / "ops/evidence/a55de2c/manifest.json").read_bytes())
    selected = [PYTHON, DASHBOARD, "services/empty.py", "clients/dashboard/extra.mjs"]
    full = tmp_path / "full.tar"
    complete = [*selected, CI, "ci/other.py", "tests/test_example.py"]
    manifest.update(
        source=REVISION, fileCount=len(selected), digest=archive(tmp_path / "source.tar", selected)
    )
    manifest["files"] = {}
    full_pin = archive(full, complete)
    clean = {"warnings": 0, "errors": 0, "findings": []}
    source = {
        "bandit": {
            "files": [PYTHON, "services/empty.py"],
            "findings": [{"file": PYTHON}],
            "metrics": {"skipped_tests": 0},
        },
        "ruff": {"findings": []},
        "ci": {
            "files": [CI, "ci/other.py"],
            "metrics": {"skipped_tests": 0},
            "bandit": [],
            "ruff": [{"file": CI}],
        },
        "eslint": {"files": {DASHBOARD: clean, "clients/dashboard/extra.mjs": clean}},
        "exits": EXITS.copy(),
    }
    secrets = {
        "head": REVISION,
        "archive": {"matches": [], "exit": 0},
        "history": {"matches": [{}], "exit": 1},
    }
    terraform = {
        "summary": {"parsing_errors": 0, "failed": 1, "skipped": 0, "passed": 1},
        "results": {"failed_checks": [{}], "passed_checks": [{}], "skipped_checks": []},
    }
    for name, data in [("secrets", secrets), ("terraform", terraform)]:
        repin(tmp_path, manifest, name, data)
    repin(
        tmp_path,
        manifest,
        "python.cdx",
        {"bomFormat": "CycloneDX", "components": [{"name": "fixture"}]},
    )
    return tmp_path, manifest, full_pin, source


def repin(folder, manifest, name, data):
    raw = data if isinstance(data, bytes) else json.dumps(data).encode()
    filename = name + ".json"
    manifest["files"][filename] = save(folder / filename, raw)


def arguments(folder, manifest, full_pin, source):
    # Model a reviewer assembling a new manifest, before it becomes a trust input.
    repin(folder, manifest, "source", source)
    path = folder / "manifest.json"
    return path, save(path, json.dumps(manifest).encode()), folder / "full.tar", full_pin, REVISION


def test_complete_coverage_keeps_findings_on_hold(packet):
    result = review.check_coverage(*arguments(*packet))
    assert result == {
        "source": REVISION,
        "python": 2,
        "dashboard": 2,
        "ci": 2,
        "exits": EXITS,
        "promotion": "HOLD",
    }


@pytest.mark.parametrize("group", ["bandit", "ci", "eslint"])
@pytest.mark.parametrize("defect", ["missing", "extra", "duplicate"])
def test_paths_must_match_exactly(packet, group, defect):
    folder, manifest, full_pin, source = packet
    files = source[group]["files"]
    if group == "eslint":
        if defect == "missing":
            del files[DASHBOARD]
        elif defect == "extra":
            files["private.js"] = files[DASHBOARD]
        else:
            raw = json.dumps(source).encode()
            key = json.dumps(DASHBOARD).encode() + b":"
            source = raw.replace(key, key + b"null," + key)
    elif defect == "missing":
        files.pop()
    else:
        files.append(files[0] if defect == "duplicate" else "private.py")
    with pytest.raises(ValueError):
        review.check_coverage(*arguments(folder, manifest, full_pin, source))


@pytest.mark.parametrize("tool", EXITS)
def test_missing_exit_cannot_be_inferred_from_findings(packet, tool):
    del packet[3]["exits"][tool]
    with pytest.raises(ValueError):
        review.check_coverage(*arguments(*packet))


@pytest.mark.parametrize("tool", EXITS)
def test_exit_must_match_the_recorded_outcome(packet, tool):
    packet[3]["exits"][tool] = 1 - EXITS[tool]
    with pytest.raises(ValueError):
        review.check_coverage(*arguments(*packet))


@pytest.mark.parametrize(
    "defect",
    [
        "wrong-full",
        "other-commit",
        "hidden-ci",
        "different-source",
        "duplicate-member",
        "missing-tree",
        "bad-source-pin",
        "bad-secret-pin",
        "unknown-tool",
        "bool",
        "failure",
        "skipped",
        "wrong-finding",
        "eslint-count",
        "history-head",
        "checkov-parse",
    ],
)
def test_offline_scope_denials(packet, defect):
    folder, manifest, full_pin, source = packet
    if defect == "wrong-full":
        full_pin = "0" * 64
    elif defect == "other-commit":
        full_pin = archive(folder / "full.tar", [PYTHON, DASHBOARD, CI], "1" * 40)
    elif defect == "hidden-ci":
        source["ci"]["files"] = []
    elif defect in {"different-source", "duplicate-member"}:
        names = [PYTHON, DASHBOARD, "services/changed.py", "clients/dashboard/extra.mjs"]
        if defect == "duplicate-member":
            names[-2] = "services/empty.py"
            names.append(PYTHON)
        else:
            source["bandit"]["files"][-1] = names[-2]
        manifest["digest"] = archive(folder / "source.tar", names)
    elif defect == "missing-tree":
        manifest["paths"].remove("services")
    elif defect == "bad-source-pin":
        manifest["digest"] = "0" * 64
    elif defect == "bad-secret-pin":
        manifest["files"]["secrets.json"] = "0" * 64
    elif defect == "unknown-tool":
        source["exits"]["unknown"] = 0
    elif defect == "bool":
        source["exits"]["bandit"] = True
    elif defect == "failure":
        source["exits"]["ruff"] = 2
    elif defect == "skipped":
        source["ci"]["metrics"]["skipped_tests"] = 1
    elif defect == "wrong-finding":
        source["ci"]["ruff"][0]["file"] = PYTHON
    elif defect == "eslint-count":
        source["eslint"]["files"][DASHBOARD]["warnings"] = 1
    elif defect == "history-head":
        obj = json.loads((folder / "secrets.json").read_bytes())
        repin(folder, manifest, "secrets", obj | {"head": "a" * 40})
    else:
        obj = json.loads((folder / "terraform.json").read_bytes())
        obj["summary"]["parsing_errors"] = 1
        repin(folder, manifest, "terraform", obj)
    with pytest.raises(ValueError):
        review.check_coverage(*arguments(folder, manifest, full_pin, source))


def test_coverage_cli_checks_digests_and_redacts_failure(packet):
    args = [sys.executable, "-I", "-S", "-B", review.__file__, "--coverage", *arguments(*packet)]
    good = subprocess.run(args, check=False, capture_output=True, timeout=10)
    assert good.returncode == 0 and json.loads(good.stdout)["promotion"] == "HOLD"
    (packet[0] / "source.json").write_bytes(b"private-marker")
    bad = subprocess.run(args, check=False, capture_output=True, timeout=10)
    assert bad.returncode == 1 and bad.stdout == b""
    assert bad.stderr == b"Developer comparison failed. Check archives and reports locally. HOLD.\n"


@pytest.mark.parametrize(
    "bad", ["empty-inventory", "unverified-inventory", "skip-flag", "parse-null", "passes-as-bool"]
)
def test_exit_zero_still_requires_a_complete_report(packet, bad):
    folder, manifest, full_pin, source = packet
    if bad == "empty-inventory":
        repin(folder, manifest, "python.cdx", {"bomFormat": "CycloneDX", "components": []})
    elif bad == "unverified-inventory":
        manifest["files"]["python.cdx.json"] = "0" * 64
    elif bad == "skip-flag":
        source["bandit"]["metrics"]["skipped_tests"] = False
    else:
        tf = json.loads((folder / "terraform.json").read_bytes())
        if bad == "parse-null":
            tf["summary"]["parsing_errors"] = None
        else:
            tf["summary"]["passed"] = True
        repin(folder, manifest, "terraform", tf)
    with pytest.raises(ValueError):
        review.check_coverage(*arguments(folder, manifest, full_pin, source))
