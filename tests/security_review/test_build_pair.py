"""ST-10B. Pair the held build with the separately reviewed packet."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CHECKER = ROOT / "ops/security-review/reconcile.py"
SOURCE = "a55de2cbc420debf0fc904c2bf3f1c7d90d3764e"


def digest(data):
    return hashlib.sha256(data).hexdigest()


@pytest.fixture
def pair(tmp_path):
    # Reconstruct the producer's saved bytes from the saved manifest.
    raw = (ROOT / "ops/evidence/a55de2c/manifest.json").read_bytes()
    manifest = json.loads(raw)
    build = {
        "source": SOURCE,
        "digest": manifest["digest"],
        "inventory": manifest["inventory"],
        "target": "isolated-test",
        "profile": "pinned",
        "recipe": manifest["recipe"].copy(),
        "tools": manifest["tools"].copy(),
        "materials": manifest["materials"].copy(),
        "sbom": manifest["files"]["python.cdx.json"],
        "testInputs": manifest["tests"],
        "checks": {"dashboard": 26, "releaseSmoke": 4},
        "python": {"direct": 11, "distributions": 534, "transitive": 108},
        "approved": False,
        "authenticatedBuilder": False,
        "promotion": "HOLD",
    }
    report = encode(build)
    assert digest(report) == manifest["pinnedRecord"]
    (tmp_path / "manifest.json").write_bytes(raw)
    (tmp_path / "build.json").write_bytes(report)
    return manifest, build


def encode(build):
    return (json.dumps(build, sort_keys=True) + "\n").encode()


def compare(folder, *, revision=SOURCE, manifest_pin=None, build_pin=None):
    manifest, build = folder / "manifest.json", folder / "build.json"
    return subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            "-B",
            CHECKER,
            "--build",
            manifest,
            manifest_pin or digest(manifest.read_bytes()),
            build,
            build_pin or digest(build.read_bytes()),
            revision,
        ],
        capture_output=True,
        timeout=10,
        check=False,
    )


def denied(result):
    assert result.returncode == 1 and not result.stdout
    assert (
        result.stderr == b"Developer comparison failed. Check archives and reports locally. HOLD.\n"
    )


def rehash_and_reject(folder, manifest, build):
    report = encode(build)
    manifest["pinnedRecord"] = digest(report)
    (folder / "build.json").write_bytes(report)
    (folder / "manifest.json").write_bytes(encode(manifest))
    denied(compare(folder))


def test_exact_report_retains_hold(tmp_path, pair):
    manifest, _ = pair
    result = compare(tmp_path)
    assert result.returncode == 0 and not result.stderr
    assert json.loads(result.stdout) == {
        "source": SOURCE,
        "manifestSha256": digest((tmp_path / "manifest.json").read_bytes()),
        "buildSha256": manifest["pinnedRecord"],
        "promotion": "HOLD",
    }


@pytest.mark.parametrize("defect", ["source", "manifest-pin", "build-pin", "mixed", "duplicate"])
def test_trust_inputs_are_distinct(tmp_path, pair, defect):
    manifest, _ = pair
    if defect == "source":
        denied(compare(tmp_path, revision="0" * 40))
    elif defect == "manifest-pin":
        denied(compare(tmp_path, manifest_pin="0" * 64))
    elif defect == "build-pin":
        denied(compare(tmp_path, build_pin="0" * 64))
    else:
        if defect == "mixed":
            manifest["pinnedRecord"] = "f" * 64
        raw = encode(manifest)
        if defect == "duplicate":
            raw = b'{"approved":true,' + raw[1:]
        (tmp_path / "manifest.json").write_bytes(raw)
        denied(compare(tmp_path))


@pytest.mark.parametrize(
    "field, value",
    [
        ("source", "a" * 40),
        ("digest", "b" * 64),
        ("inventory", "c" * 64),
        ("sbom", "d" * 64),
        ("testInputs", "e" * 64),
        ("recipe/.github/workflows/rei-ci.yml", "f" * 64),
        ("materials/uv.lock", "1" * 64),
        ("tools/node", "2" * 64),
        ("profile", "portable"),
        ("target", "other"),
        ("approved", 0),
        ("authenticatedBuilder", True),
        ("promotion", "PASS"),
        ("checks/dashboard", 25),
        ("checks/releaseSmoke", 0),
        ("python/direct", 10),
        ("extra", "private-marker"),
    ],
)
def test_rehashed_report_must_agree_with_manifest(tmp_path, pair, field, value):
    manifest, build = pair
    group, _, name = field.partition("/")
    if name:
        build[group][name] = value
    else:
        build[group] = value
    rehash_and_reject(tmp_path, manifest, build)


@pytest.mark.parametrize(
    "defect", ["recipe", "tools", "materials", "tests", "lock", "terraformLock", "status"]
)
def test_rehashed_pair_still_needs_complete_inputs(tmp_path, pair, defect):
    manifest, build = pair
    if defect in {"recipe", "tools", "materials"}:
        key = next(iter(build[defect]))
        del build[defect][key], manifest[defect][key]
    elif defect == "tests":
        build["testInputs"] = manifest["tests"] = "missing"
    elif defect == "status":
        build["approved"] = manifest["approved"] = True
    else:
        manifest[defect] = "a" * 64
    rehash_and_reject(tmp_path, manifest, build)


@pytest.mark.parametrize("name", ["manifest.json", "build.json"])
def test_rejects_linked_inputs(tmp_path, pair, name):
    path = tmp_path / name
    path.symlink_to(path.rename(tmp_path / "copy"))
    denied(compare(tmp_path))
