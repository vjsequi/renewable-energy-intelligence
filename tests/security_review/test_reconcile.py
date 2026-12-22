"""Regression cases for the Stage 5 comparison, without privileged scanner access."""

import json
from importlib import import_module
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "specs/001-portfolio-operations/security/security-test-plan.md"
INDEX = ROOT / "ops/validation.md"


@pytest.fixture
def review():
    return import_module("ops.security-review.reconcile")


@pytest.fixture(scope="module")
def paths():
    paths = {p.relative_to(ROOT).as_posix() for p in ROOT.glob("tests/*/test_*.py")}
    paths.update(p.relative_to(ROOT).as_posix() for p in ROOT.glob("ops/*.md"))
    return paths


def test_case_links_retain_unverified_portions(review, paths):
    cases = review.case_index(PLAN.read_text(), INDEX.read_text(), paths)
    assert len(cases) == 37
    assert cases["ST-01C"]["paths"] == ["tests/contract/test_intake.py"]
    assert cases["ST-10A"]["paths"] == ["ops/release.md"]
    assert all(c["outstanding"] and c["independent"] == "unrun" for c in cases.values())


@pytest.mark.parametrize("defect", ["duplicate", "missing", "control", "link", "gap"])
def test_case_count_alone_cannot_validate_handoff(review, defect, paths):
    plan, index = PLAN.read_text(), INDEX.read_text()
    if defect == "duplicate":
        index = index.replace("| ST-01C |", "| ST-01B |")
    elif defect == "missing":
        index = index.replace("| ST-01C |", "| Unknown |")
    elif defect == "control":
        plan = plan.replace("ST-01C | SEC-01 | CTRL-01", "ST-01C | SEC-01 | CTRL-03")
    elif defect == "link":
        index = index.replace("../tests/contract/test_intake.py", "../tests/contract/lost.py")
    else:
        index = index.replace("Revocation lag for issued credentials", "")
    with pytest.raises(ValueError):
        review.case_index(plan, index, paths)


def test_same_number_of_findings_cannot_hide_a_changed_position(review):
    source = json.loads((ROOT / "ops/evidence/7b20d84/source.json").read_text())
    findings = source["ruff"]["findings"]
    review.compare("Ruff", findings, findings[::-1])
    with pytest.raises(ValueError, match="Ruff"):
        review.compare("Ruff", findings, [findings[1], *findings[1:]])
    with pytest.raises(ValueError, match="ESLint"):
        review.compare("ESLint", [findings[0]] * 2, [findings[0]])


def test_tampered_scan_rejected_without_printing_payload(review, tmp_path):
    path = tmp_path / "source.json"
    path.write_text('{"private":"sentinel"}')
    with pytest.raises(ValueError, match="source.json") as error:
        review.checked_bytes(path, "0" * 64)
    assert "sentinel" not in str(error.value)


def test_empty_secret_reports_do_not_override_a_changed_source_archive(review, tmp_path):
    (tmp_path / "source.tar").write_bytes(b"later-revision")
    for filename in ("history.json", "secrets.json"):
        (tmp_path / filename).write_text("[]")
    with pytest.raises(ValueError, match="source.tar"):
        review.reconcile(tmp_path)


def test_scanner_locations_must_be_inside_the_rescanned_candidate(review, tmp_path):
    item = {
        "filename": str(tmp_path / "candidate/services/read/pilot.py"),
        "location": {"row": 35},
        "code": "S608",
    }
    assert review.ruff_rows([item], tmp_path / "candidate") == [
        {"file": "services/read/pilot.py", "line": 35, "code": "S608"}
    ]
    item["filename"] = str(tmp_path / "other/services/read/pilot.py")
    with pytest.raises(ValueError):
        review.ruff_rows([item], tmp_path / "candidate")
    (tmp_path / "other").symlink_to(tmp_path / "candidate")
    with pytest.raises(ValueError):
        review.ruff_rows([item], tmp_path / "candidate")


def test_malformed_empty_secret_report_cannot_match_no_findings(review):
    with pytest.raises(ValueError):
        review.compare("Gitleaks", [], {})


def test_same_check_id_on_another_resource_is_a_different_finding(review):
    row = {
        "check_id": "CKV_GCP_81",
        "file_path": "/storage.tf",
        "file_line_range": [2, 17],
        "check_name": "key custody",
        "resource": "replay",
    }
    scanned = {"summary": {"failed": 1}, "results": {"failed_checks": [row], "parsing_errors": []}}
    expected = {
        "summary": {"failed": 1},
        "results": {
            "failed_checks": [
                {
                    "check": "CKV_GCP_81",
                    "path": "terraform/storage.tf",
                    "lines": [2, 17],
                    "rule": "key custody",
                    "resource": "replay",
                }
            ]
        },
    }
    assert review.compare_terraform(scanned, expected) == {"CKV_GCP_81": 1}
    row["resource"] = "raw"
    with pytest.raises(ValueError, match="Checkov"):
        review.compare_terraform(scanned, expected)


@pytest.mark.parametrize(
    "change",
    ["content", "extra", "missing", "empty-dir", "file-link", "dir-link", "root-link", "hard-link"],
)
def test_candidate_must_match_archive_without_links(review, tmp_path, change):
    import tarfile

    candidate = tmp_path / "candidate"
    app = candidate / "app"
    app.mkdir(parents=True)
    file = app / "main.py"
    file.write_bytes(b"first")
    source = tmp_path / "source.tar"
    with tarfile.open(source, "w") as archive:
        archive.add(app, arcname="app")
    data = source.read_bytes()
    review.check_candidate(candidate, data)

    if change == "content":
        file.write_bytes(b"other")
    elif change == "extra":
        (app / ".hidden").touch()
    elif change == "missing":
        file.unlink()
    elif change == "empty-dir":
        (candidate / "extra").mkdir()
    elif change == "hard-link":
        (tmp_path / "alias").hardlink_to(file)
    else:
        target = {"file-link": file, "dir-link": app, "root-link": candidate}[change]
        original = target.rename(tmp_path / "external")
        target.symlink_to(original)
    with pytest.raises(ValueError, match="candidate"):
        review.check_candidate(candidate, data)
