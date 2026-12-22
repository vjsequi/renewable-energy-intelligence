"""ST-10A/C. A historical snapshot describes only the inputs it examined."""

import hashlib
import json
import subprocess
import sys

import pytest

from ci import advisory_inventory as review


def supplier(owner, components=(), tools=()):
    return {"owner": owner, "components": components, "tools": tools}


@pytest.fixture
def reports(tmp_path, monkeypatch):
    # Use the real lock, archived advisories and embedded Go records with tiny supplier fixtures.
    rust = supplier(
        "ruff-0.17.8",
        [
            ["cargo", "idna", "1.1.0", "required", None],
            ["cargo", "generator", "1", "excluded", None],
        ],
        [["cargo-cyclonedx", "0.5.9"]],
    )
    other = supplier("pydantic_core-2.50.5", [["cargo", "idna", "1.1.0", "required", None]])
    python = supplier(
        "platformdirs-4.16.0",
        tools=[
            ["cpython", "3.15.2"],
            ["packaging", "26.4"],
            ["pluggy", "1.7.0"],
            ["setuptools", "84.2.1"],
            ["pathspec", "1.1.1"],
        ],
    )
    native = supplier("cryptography-51.0.1", [["generic", "openssl", "4.1.1", None, "a" * 64]])
    roots = [{"owner": "ruff-0.17.8", "root": "ruff@0.17.8"}]
    files = []
    for key, docs in [("SUPPLIERS", [rust, python, native, other]), ("PATHS", roots)]:
        file = tmp_path / key
        file.write_text(json.dumps({"documents": docs, "promotion": "HOLD"}))
        monkeypatch.setattr(review, key, hashlib.sha256(file.read_bytes()).hexdigest())
        files.append(file)
    return files


def test_snapshot_stays_with_the_checked_parent_and_scope(reports):
    result = review.collect(*reports)
    assert result["promotion"] == "HOLD" and result["currentAdvisoriesChecked"] is False
    assert result["source"] == "a55de2cbc420debf0fc904c2bf3f1c7d90d3764e"
    assert result["snapshotDate"] == "2026-12-21"
    rows = result["components"]
    covered = [r for r in rows if r["snapshot"] is not None]
    assert len(covered) == 120
    assert {r["scope"] for r in covered} == {"locked", "build"}
    assert all(r["snapshot"] == {"listed": 0} and r["ecosystem"] == "pypi" for r in covered)
    assert all(r["snapshot"] is None for r in rows if r["scope"] == "supplier-tool")
    for package in ("packaging", "pluggy", "setuptools"):
        checked = next(r for r in covered if r["name"] == package)
        tool = next(r for r in rows if r["name"] == package and r["scope"] == "supplier-tool")
        assert checked["version"] == tool["version"]
        assert tool["snapshot"] is None
    idna = [r for r in rows if r["name"] == "idna"]
    assert {(r["ecosystem"], r["version"], r["parent"]) for r in idna} == {
        ("pypi", "3.22", "portfolio"),
        ("cargo", "1.1.0", "pydantic_core-2.50.5"),
        ("cargo", "1.1.0", "ruff-0.17.8"),
    }
    assert {r["version"] for r in rows if r["name"] == "pathspec"} == {"1.1.1", "0.12.1"}
    assert {(r["name"], r["scope"]) for r in rows if r["ecosystem"] == "cargo"} == {
        ("idna", "required"),
        ("generator", "excluded"),
        ("cargo-cyclonedx", "generator"),
        ("ruff", "root"),
    }


def test_distinct_libraries_and_unknown_or_modified_go_sources_remain_open(reports):
    rows = review.collect(*reports)["components"]
    ssl = [r for r in rows if r["name"] == "openssl"]
    assert {(r["parent"], r["version"]) for r in ssl} == {
        ("cryptography-51.0.1", "4.1.1"),
        ("cpython-3.12.14", "3.5.8"),
    }
    assert all(r["snapshot"] is None for r in ssl)
    assert next(r for r in ssl if r["scope"] == "built-in")["digest"] is None
    go = [r for r in rows if r["ecosystem"] == "go"]
    assert len(go) == 345
    assert sum(r["version"] is None for r in go) == 11
    assert sum(r["digest"] is None for r in go) == 14
    assert all(r["snapshot"] is None for r in go)
    assert {r["version"] for r in go if r["name"] == "stdlib"} == {"go1.26.10", "go1.26.11"}
    (provider,) = [r for r in go if (r["version"] or "").endswith("+dirty")]
    assert provider["digest"] is None
    assert len({r["parent"] for r in go if r["name"] == "cel.dev/expr"}) == 2


@pytest.mark.parametrize("index", [0, 1])
@pytest.mark.parametrize("change", ["missing", "extra-byte", "swapped"])
def test_missing_or_unbound_suppliers_cannot_produce_a_report(reports, index, change):
    if change == "missing":
        reports[index].unlink()
    elif change == "extra-byte":
        reports[index].write_bytes(reports[index].read_bytes() + b" ")
    else:
        reports[index] = reports[1 - index]
    with pytest.raises((ValueError, OSError)):
        review.collect(*reports)


def test_cli_withholds_unverified_data_and_local_paths(tmp_path):
    result = subprocess.run(
        [sys.executable, "-I", "-S", review.__file__, tmp_path, tmp_path],
        capture_output=True,
        timeout=10,
        check=False,
    )
    assert result.returncode == 1 and not result.stdout
    assert b"HOLD" in result.stderr and str(tmp_path).encode() not in result.stderr


def test_one_historical_result_cannot_cover_another_placement_or_version():
    package = review.Key("pypi", "demo", "1", "portfolio", "locked")
    different = [
        package._replace(ecosystem="cargo"),
        package._replace(name="demo2"),
        package._replace(version="2"),
        package._replace(parent="other"),
        package._replace(scope="supplier-tool"),
    ]
    rows = review.reconcile([(x, None) for x in [package, *different]], {package: {"listed": 1}})
    assert [r["snapshot"] for r in rows if r["snapshot"] is not None] == [{"listed": 1}]
    with pytest.raises(ValueError):
        review.reconcile([(package, None), (package, "changed")], {})
    with pytest.raises(ValueError):
        review.reconcile([(different[0], None)], {package: {"listed": 1}})


def test_report_identifies_exact_evidence_and_separates_tools_from_inputs(reports):
    result = review.collect(*reports)
    assert result == review.collect(*reports)
    assert result["evidence"] == {
        "manifest": review.MANIFEST,
        "suppliers": hashlib.sha256(reports[0].read_bytes()).hexdigest(),
        "cargoPaths": hashlib.sha256(reports[1].read_bytes()).hexdigest(),
    }
    manifest = json.loads((review.EVIDENCE / "a55de2c/manifest.json").read_bytes())
    rows = [
        r
        for r in result["components"]
        if r["parent"] == "portfolio" and r["ecosystem"] == "generic"
    ]
    assert len(rows) == 9 and all(r["snapshot"] is None for r in rows)
    assert {r["name"] + "-" + r["version"]: r["digest"] for r in rows if r["scope"] == "input"} == {
        name: "sha256:" + value for name, value in manifest["inputs"].items()
    }
    versions = {"cpython": "3.12.14", "node": "24.22.3", "git": "2.56.1", "uv": "0.13.9"}
    tools = [r for r in rows if r["scope"] in ("build-tool", "interpreter")]
    assert {r["name"]: r["version"] for r in tools} == versions
    for row in tools:
        key = "python" if row["name"] == "cpython" else row["name"]
        assert row["digest"] == "sha256:" + manifest["tools"][key]
