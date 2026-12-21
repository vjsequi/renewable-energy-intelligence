"""Integrity checks only. The developer packet cannot authorize a release."""

import io
import json
import tarfile
from pathlib import Path

import pytest

from ops.evidence.recheck import REPORTS, digest, inventory, recheck

SOURCE = "7" * 40


def packet(folder):
    archive = io.BytesIO()
    packages = [{"name": "fixture", "version": "1"}]
    lock = (
        b'[[package]]\nname="fixture"\nversion="1"\nsource={registry="https://pypi.org/simple"}\n'
    )
    provider = b"fixture"
    with tarfile.open(fileobj=archive, mode="w", pax_headers={"comment": SOURCE}) as tar:
        for name, value in [("uv.lock", lock), ("terraform/.terraform.lock.hcl", provider)]:
            info = tarfile.TarInfo(name)
            info.size = len(value)
            tar.addfile(info, io.BytesIO(value))
    reports = {
        "secrets.json": {"head": SOURCE},
        "advisories.json": {"requirements": packages},
        "python.cdx.json": {"components": packages},
    }
    files = {}
    for name in REPORTS:
        content = json.dumps(reports.get(name, {})).encode()
        (folder / name).write_bytes(content)
        files[name] = digest(content)
    data = {
        "source": SOURCE,
        "schema": 1,
        "promotion": "HOLD",
        "files": files,
        "hashAlgorithm": "SHA-256",
        "digest": digest(archive.getvalue()),
        "fileCount": 2,
        "terraformLock": digest(provider),
        "lock": digest(lock),
        "inventory": inventory(packages),
    }
    archive.seek(0)
    return data, archive


@pytest.mark.parametrize(
    "defect", ["archive", "report", "omission", "pin", "source", "lock", "inventory", "promotion"]
)
def test_detached_integrity_checks(tmp_path, defect):
    data, archive = packet(tmp_path)
    path = tmp_path / "manifest.json"
    initial = json.dumps(data).encode()
    path.write_bytes(initial)
    assert recheck(path, digest(initial), archive) == SOURCE
    archive.seek(0)
    if defect == "archive":
        archive = io.BytesIO(b"replacement")
    elif defect == "report":
        (tmp_path / "source.json").write_bytes(b"edited")
    elif defect == "omission":
        del data["files"]["terraform.json"]
    elif defect != "pin":
        data[defect] = "changed"
    raw = json.dumps(data).encode()
    path.write_bytes(raw)
    with pytest.raises(ValueError):
        recheck(path, "0" * 64 if defect == "pin" else digest(raw), archive)


def test_stage5_record_is_unapproved():
    from ops.verify_release import verify

    folder = Path(__file__).resolve().parents[2] / "ops/evidence/7b20d84"
    record = json.loads((folder / "manifest.json").read_bytes())
    assert record["promotion"] == "HOLD" and not record["authenticatedBuilder"]
    assert set(record["files"]) == REPORTS
    for name, expected in record["files"].items():
        assert digest((folder / name).read_bytes()) == expected
    assert not verify(None, None, record, record, set())
