import hashlib
from pathlib import Path

import pytest

from tests.fixtures.release import scan_reports


@pytest.mark.parametrize(
    "defect",
    ["", "artifact", "builder", "source", "lock", "missing", "advisory", "self", "approval"],
)
def test_st10_exact_candidate(tmp_path, defect):
    from ops.verify_release import CHECKS, inventory_digest, verify

    binary = tmp_path / "candidate"
    binary.write_bytes(b"fixture")
    lock = tmp_path / "lock"
    lock.write_bytes(Path("uv.lock").read_bytes())
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    reports, digests = scan_reports(digest(binary))
    pin = {
        "report_digests": digests,
        "source": "a" * 40,
        "digest": digest(binary),
        "lock": digest(lock),
        "builder": "worker",
        "inventory": inventory_digest(lock),
        "target": "isolated-test",
    }
    record = dict(pin, checks={k: "passed" for k in CHECKS}, reviewer="independent", approved=True)
    if defect == "artifact":
        binary.write_bytes(b"changed")
    if defect == "builder":
        record["builder"] = "unknown"
    if defect == "self":
        record["reviewer"] = "worker"
    if defect == "approval":
        record["approved"] = False
    if defect == "missing":
        record["checks"].pop("secrets")
    if defect == "advisory":
        record["checks"]["dependency"] = "failed"
    if defect == "source":
        record["source"] = "f" * 40
    if defect == "lock":
        lock.write_bytes(b"changed")
    assert verify(binary, lock, pin, record, {"independent"}, reports=reports) is (not defect)
    assert not verify(binary, lock, {}, {}, set(), reports=reports)


def test_st10_verifier_binds_real_inventory_target_and_builder(tmp_path):
    from ops.verify_release import CHECKS, inventory_digest, sha, verify

    binary = tmp_path / "candidate"
    binary.write_bytes(b"fixture")
    lock = "uv.lock"
    reports, digests = scan_reports(sha(binary))
    pin = {
        "report_digests": digests,
        "source": "1" * 40,
        "lock": sha(lock),
        "inventory": inventory_digest(lock),
        "digest": sha(binary),
        "builder": "worker",
        "target": "isolated-test",
    }
    record = dict(pin, reviewer="peer", approved=True, checks={k: "passed" for k in CHECKS})
    assert verify(binary, lock, pin, record, {"peer"}, reports=reports)
    changed = {"inventory": "0" * 64}
    assert not verify(binary, lock, pin | changed, record | changed, {"peer"}, reports=reports)
    assert not verify(
        binary, lock, pin, record | {"target": "different"}, {"peer"}, reports=reports
    )
    assert not verify(binary, lock, pin, record | {"checks": None}, {"peer"}, reports=reports)
