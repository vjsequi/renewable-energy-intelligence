"""Synthetic offline comparison of a review with the exact reports supplied for it."""

from hashlib import sha256
from types import MappingProxyType

import pytest

from ops.verify_release import CHECKS, Candidate, inventory_digest, sha, verify
from tests.fixtures.release import scan_reports


@pytest.fixture
def reviewed(tmp_path):
    artifact = tmp_path / "isolated"
    artifact.write_bytes(b"synthetic artifact")
    lock = "uv.lock"
    reports, digests = scan_reports(sha(artifact))
    pin = {
        "digest": sha(artifact),
        "source": "f" * 40,
        "lock": sha(lock),
        "inventory": inventory_digest(lock),
        "builder": "builder",
        "target": "isolated-test",
        "report_digests": digests,
    }
    record = pin | {
        "report_digests": digests.copy(),
        "checks": dict.fromkeys(CHECKS, "passed"),
        "reviewer": "peer",
        "approved": True,
    }
    return artifact, lock, pin, record, reports


def test_st10c_status_alone_is_insufficient(reviewed):
    artifact, lock, pin, record, reports = reviewed
    assert not verify(artifact, lock, pin, record, {"peer"})
    del pin["report_digests"], record["report_digests"]
    assert not verify(artifact, lock, pin, record, {"peer"}, reports=reports)
    assert not verify(artifact, lock, pin, record, {"peer"})


@pytest.mark.parametrize("check", sorted(CHECKS))
def test_st10c_each_report_must_be_present_and_match(reviewed, check):
    artifact, lock, pin, record, reports = reviewed
    args = artifact, lock, pin, record, {"peer"}
    assert verify(*args, reports=reports)
    for changed in (b"replacement", None, "wrong type"):
        assert not verify(*args, reports=reports | {check: changed})
    del reports[check]
    assert not verify(*args, reports=reports)


def test_st10b_report_must_match_both_trusted_pin_and_review(reviewed):
    artifact, lock, pin, record, reports = reviewed
    replacement, hashes = scan_reports("other build")
    args = artifact, lock
    changed = {"report_digests": hashes}
    assert not verify(*args, pin | changed, record, {"peer"}, reports=replacement)
    assert not verify(*args, pin, record | changed, {"peer"}, reports=replacement)
    assert not verify(*args, pin, record, {"peer"}, reports=reports | {"extra": b"unknown"})
    record["checks"]["unexpected"] = "failed"
    assert not verify(*args, pin, record, {"peer"}, reports=reports)


def test_st10b_reviewer_roster_must_contain_complete_identities(reviewed):
    artifact, lock, pin, record, reports = reviewed
    for invalid in ("another-peer", ["peer", None], ["peer", ""], {"peer": False}):
        assert not verify(artifact, lock, pin, record, invalid, reports=reports)


def test_st10c_even_matching_hashes_cannot_replace_missing_evidence(reviewed):
    artifact, lock, pin, record, reports = reviewed
    for raw in (b"", b"  \n"):
        reports["secrets"] = raw
        empty_digest = sha256(raw).hexdigest()
        pin["report_digests"]["secrets"] = empty_digest
        record["report_digests"]["secrets"] = empty_digest
        assert not verify(artifact, lock, pin, record, {"peer"}, reports=reports)
    del reports["secrets"], pin["report_digests"]["secrets"], record["report_digests"]["secrets"]
    assert not verify(artifact, lock, pin, record, {"peer"}, reports=reports)


@pytest.mark.parametrize("use_proxy", [True, False])
def test_st10d_recovery_rechecks_reports_against_original_pin(reviewed, start, use_proxy):
    artifact, lock, pin, record, reports = reviewed
    digests = pin["report_digests"]
    original = MappingProxyType(digests) if use_proxy else digests
    candidate = Candidate(artifact, lock, pin | {"report_digests": original}, {"peer"}, "owner")
    candidate.hold("synthetic advisory", start, compromised=True)
    gates = {
        "current_grants": True,
        "settings_verified": True,
        "evidence_available": True,
        "owner": "owner",
    }
    replacement, hashes = scan_reports("different candidate")
    digests.update(hashes)
    assert not candidate.verify(record, start, **gates)
    assert not candidate.verify(
        record | {"report_digests": hashes}, start, reports=replacement, **gates
    )
    assert candidate.compromised and candidate.since == start
    assert candidate.verify(record, start, reports=reports, **gates)
    assert [e["outcome"] for e in candidate.events] == ["hold", "denied", "denied", "verified"]
    assert not any("reports" in e or "report_digests" in e for e in candidate.events)


@pytest.mark.parametrize("missing", ["bytes", "status", "digest", "service", "failed"])
def test_st10c_missing_evidence_is_visible_without_report_contents(reviewed, start, missing):
    artifact, lock, pin, record, reports = reviewed
    candidate = Candidate(artifact, lock, pin, {"peer"}, "owner")
    candidate.hold("verification pending", start)
    if missing == "bytes":
        del reports["secrets"]
    if missing == "status":
        del record["checks"]["secrets"]
    if missing == "digest":
        del record["report_digests"]["secrets"]
    if missing == "failed":
        record["checks"]["secrets"] = "failed"
    assert not candidate.verify(
        record,
        start,
        current_grants=True,
        settings_verified=True,
        reports=reports,
        evidence_available=missing != "service",
    )
    event = candidate.events[-1]
    assert candidate.since == start and event["outcome"] == "denied"
    assert event["missing_checks"] == ([] if missing in {"service", "failed"} else ["secrets"])
    assert event["verification_unavailable"] is (missing == "service")
    assert "synthetic" not in str(event)


@pytest.mark.parametrize("identity", ["   ", True, "builder ", " peer", "owner\n", "a\x00b"])
def test_st10d_compromise_requires_a_distinct_owner_identity(reviewed, start, identity):
    artifact, lock, pin, record, reports = reviewed
    candidate = Candidate(artifact, lock, pin, {"peer"}, identity)
    candidate.hold("synthetic incident", start, compromised=True)
    assert not candidate.verify(
        record,
        start,
        current_grants=True,
        settings_verified=True,
        evidence_available=True,
        reports=reports,
        owner=identity,
    )
    assert candidate.compromised and candidate.since == start


@pytest.mark.parametrize("role", ["builder", "reviewer", "roster"])
def test_st10b_padded_identities_cannot_establish_separation(reviewed, role):
    artifact, lock, pin, record, reports = reviewed
    reviewers = {"peer"}
    if role == "builder":
        pin["builder"] = record["builder"] = "peer "
    elif role == "reviewer":
        record["reviewer"] = " builder"
        reviewers = {" builder"}
    else:
        reviewers.add(" builder")
    assert not verify(artifact, lock, pin, record, reviewers, reports=reports)
