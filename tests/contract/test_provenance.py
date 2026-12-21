import hashlib

import pytest


@pytest.mark.parametrize(
    "defect",
    ["", "artifact", "builder", "source", "lock", "missing", "advisory", "self", "approval"],
)
def test_st10_exact_candidate(tmp_path, defect):
    from ops.verify_release import CHECKS, verify

    binary = tmp_path / "candidate"
    binary.write_bytes(b"fixture")
    lock = tmp_path / "lock"
    lock.write_bytes(b"locked")
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    pin = {
        "source": "a" * 40,
        "digest": digest(binary),
        "lock": digest(lock),
        "builder": "worker",
        "inventory": "b" * 64,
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
    assert verify(binary, lock, pin, record, {"independent"}) is (not defect)
    assert not verify(binary, lock, {}, {}, set())
