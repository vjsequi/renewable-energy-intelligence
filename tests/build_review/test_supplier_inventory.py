"""ST-10A/C. Synthetic supplier documents stay separate from release decisions."""

import hashlib
import json
import os
import subprocess
import sys

import pytest

from ci import supplier_inventory as inventory


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    pins = {}
    for owner, scope in (("app", "required"), ("lint", "excluded")):
        rel = f"{owner}-1.dist-info/sboms/native.json"
        payload = {
            "metadata": {"tools": [{"name": "generator", "version": "3"}]},
            "components": [
                {
                    "name": "shared",
                    "version": "2",
                    "purl": "pkg:cargo/shared@2?download_url=file:///private/worker",
                    "scope": scope,
                }
            ],
        }
        file = tmp_path / rel
        file.parent.mkdir(parents=True)
        file.write_text(json.dumps(payload))
        pins[rel] = hashlib.sha256(file.read_bytes()).hexdigest()
    rel = "vendor-1.dist-info/sboms/tools.json"
    file = tmp_path / rel
    file.parent.mkdir(parents=True)
    tool = {
        "type": "library",
        "name": "private-builder",
        "version": "1",
        "components": [{"type": "file", "name": "private/location"}],
    }
    file.write_text(json.dumps({"metadata": {"tools": {"components": [tool]}}}))
    pins[rel] = hashlib.sha256(file.read_bytes()).hexdigest()
    monkeypatch.setattr(inventory, "PINS", pins)
    return tmp_path


def test_st10a_separates_owners_scopes_and_build_tools(inputs):
    report = inventory.collect(inputs)
    assert report["promotion"] == "HOLD" and report["advisoriesChecked"] is False
    assert "private/" not in json.dumps(report)
    assert len(report["documents"]) == 3
    app, lint, vendor = report["documents"]
    assert app["owner"] == "app-1" and lint["owner"] == "lint-1"
    assert app["components"] == [["cargo", "shared", "2", "required", None]]
    assert lint["components"] == [["cargo", "shared", "2", "excluded", None]]
    assert vendor["components"] == []
    assert vendor["tools"] == [["private-builder", "1"]]
    assert app["tools"] == [["generator", "3"]]


def test_st10a_unscoped_library_keeps_digest():
    native = {
        "components": [
            {
                "name": "sample",
                "version": "2",
                "purl": "pkg:generic/sample@2",
                "hashes": [{"alg": "SHA-256", "content": "b" * 64}],
            }
        ]
    }
    assert inventory.summarize(native)["components"] == [["generic", "sample", "2", None, "b" * 64]]


@pytest.mark.parametrize("change", ["missing", "edited", "extra", "linked", "directory", "fifo"])
def test_st10c_rejects_incomplete_or_changed_inventory(inputs, change):
    doc = inputs / "app-1.dist-info/sboms/native.json"
    if change == "extra":
        (doc.parent / "unreviewed.json").write_text("{}")
    elif change == "edited":
        doc.write_bytes(doc.read_bytes() + b" ")
    elif change == "directory":
        saved = doc.parent.rename(inputs / "saved")
        doc.parent.symlink_to(saved)
    elif change == "linked":
        saved = doc.rename(inputs / "saved")
        doc.symlink_to(saved)
    else:
        doc.unlink()
        if change == "fifo":
            os.mkfifo(doc)
    with pytest.raises(ValueError):
        inventory.collect(inputs)


def test_st10c_failure_withholds_partial_results_and_paths(tmp_path):
    result = subprocess.run(
        [sys.executable, "-I", "-S", inventory.__file__, tmp_path],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert result.returncode != 0 and not result.stdout
    assert "HOLD" in result.stderr and str(tmp_path) not in result.stderr
