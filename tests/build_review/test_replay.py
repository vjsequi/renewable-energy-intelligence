"""ST-10. Exercise the local CLI with the developer record and no release identity."""

import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "ci/replay.py"
SOURCE = "7b20d847eb271fa5419cb16ff5509d2c4a37ee89"
PIN = "0e1dd65fed1aac3c3578e02d83dfc8dd1ffc183fef7cc7b72f56656916579aa0"
ARCHIVE = "302fc8b9bee9bdd6a2ba42b847b00d80aeb83c50ce31ee801242fec20e976c9c"
SBOM = "1cb32e3a2279cfe4d9fbdc49095ff6f9ed885d723b76133d9ab7bfcfed1c4f1d"


def replay(mode, output, *, pin=PIN, script=SCRIPT):
    return subprocess.run(
        [sys.executable, "-I", "-S", script, mode, output, "--manifest-sha256", pin],
        check=False,
        cwd=output.parent,
        capture_output=True,
        text=True,
        timeout=30,
    )


@pytest.fixture(scope="module")
def pinned_builder():
    """The general pilot suite also runs on workstations outside the replay platform."""
    from ci.replay import TOOLS

    for name, (_, expected) in TOOLS.items():
        binary = sys.executable if name == "python" else shutil.which(name)
        if binary:
            with Path(binary).open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() == expected:
                    continue
        pytest.skip(f"ST-10 replay requires the pinned Linux amd64 {name} executable")


def test_st10a_reproduces_historical_source_and_sbom_twice(tmp_path, monkeypatch, pinned_builder):
    # A default to HEAD, a live checkout, Git overrides or volatile SBOM fields breaks this.
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "missing"))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "tar.umask")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "0777")
    monkeypatch.setenv("UV_PROJECT", str(tmp_path))
    outputs = [tmp_path / "first", tmp_path / "second"]
    for folder in outputs:
        result = replay("build", folder)
        assert result.returncode == 0, result.stderr
        assert "HOLD" in result.stdout
        assert hashlib.sha256((folder / "source.tar").read_bytes()).hexdigest() == ARCHIVE
        assert hashlib.sha256((folder / "python.cdx.json").read_bytes()).hexdigest() == SBOM
        with tarfile.open(folder / "source.tar") as archive:
            assert archive.pax_headers["comment"] == SOURCE
            assert sum(item.isfile() for item in archive) == 140
        record = json.loads((folder / "review.json").read_text())
        assert record["source"] == SOURCE and record["target"] == "isolated-test"
        assert record["manifestSha256"] == PIN
        assert record["digest"] == ARCHIVE and record["files"]["python.cdx.json"] == SBOM
        assert record["promotion"] == "HOLD" and record["authenticatedBuilder"] is False
        assert record["approved"] is False
        assert record["python"] == {"direct": 11, "transitive": 108, "distributions": 534}
        check = replay("verify", folder)
        assert check.returncode == 0, check.stderr
        assert "HOLD" in check.stdout
    assert (outputs[0] / "review.json").read_bytes() == (outputs[1] / "review.json").read_bytes()


def test_st10b_requires_separately_provided_digest(tmp_path):
    destination = tmp_path / "unused"
    result = replay("build", destination, pin="0" * 64)
    assert result.returncode != 0 and "HOLD" in result.stderr
    assert not destination.exists()


def test_st10b_refuses_an_existing_destination(tmp_path, pinned_builder):
    destination = tmp_path / "previous"
    destination.mkdir()
    original = destination / "source.tar"
    original.write_bytes(b"preserve")
    result = replay("build", destination)
    assert result.returncode != 0 and "HOLD" in result.stderr
    assert original.read_bytes() == b"preserve"


def test_st10b_rejects_replaced_tool_before_running_it(tmp_path, monkeypatch, pinned_builder):
    marker = tmp_path / "executed"
    fake = tmp_path / "git"
    fake.write_text(f"#!/bin/sh\n: > '{marker}'\nexit 1\n")
    fake.chmod(0o700)
    monkeypatch.setenv("PATH", str(tmp_path))
    result = replay("build", tmp_path / "out")
    assert result.returncode != 0 and "git" in result.stderr and "HOLD" in result.stderr
    assert not marker.exists()


@pytest.fixture(scope="module")
def bundle(tmp_path_factory, pinned_builder):
    path = tmp_path_factory.mktemp("packet") / "original"
    result = replay("build", path)
    assert result.returncode == 0, result.stderr
    return path


@pytest.mark.parametrize(
    "defect", ["source.tar", "python.cdx.json", "review.json", "link", "extra"]
)
def test_st10b_denies_changed_output_or_self_approval(tmp_path, bundle, defect):
    path = shutil.copytree(bundle, tmp_path / "copy")
    review = path / "review.json"
    if defect == "review.json":
        record = json.loads(review.read_text())
        record.update(approved=True, authenticatedBuilder=True, promotion="RELEASE")
        review.write_text(json.dumps(record))
    elif defect == "link":
        review.unlink()
        review.symlink_to(bundle / "review.json")
    else:
        (path / defect).write_bytes(b"substitution")
    result = replay("verify", path)
    assert result.returncode != 0 and "HOLD" in result.stderr


@pytest.mark.parametrize("defect", ["report", "manifest", "checker"])
def test_st10c_missing_or_altered_evidence_is_fatal(tmp_path, bundle, defect):
    # Recheck the existing bundle with a private copy of the verifier and developer packet.
    script = tmp_path / "ci/replay.py"
    script.parent.mkdir()
    shutil.copyfile(SCRIPT, script)
    evidence = shutil.copytree(ROOT / "ops/evidence", tmp_path / "ops/evidence")
    packet = evidence / "7b20d84"
    pin = PIN
    if defect == "report":
        (packet / "terraform.json").unlink()
    elif defect == "manifest":
        # Even a new matching digest from the replacement packet cannot change this candidate.
        path = packet / "manifest.json"
        path.write_text(path.read_text().replace("isolated-test", "production"))
        pin = hashlib.sha256(path.read_bytes()).hexdigest()
    else:
        (evidence / "recheck.py").write_text("raise SystemExit(0)\n")
    result = replay("verify", bundle, pin=pin, script=script)
    assert result.returncode != 0 and "HOLD" in result.stderr
    if defect == "report":
        assert "packet" in result.stderr
