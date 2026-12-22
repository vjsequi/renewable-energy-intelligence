"""Stage 5 offline evidence. No real approval, release, grant or advisory input."""

from datetime import timedelta

from ops.verify_release import CHECKS, Candidate, inventory, inventory_digest, sha, verify
from tests.fixtures.release import scan_reports

REVIEWERS = {"builder", "other-reviewer"}
GATES = {"current_grants": True, "settings_verified": True, "evidence_available": True}


def fixture(folder, label, version):
    """Two releases can use the same dependency without sharing an artifact."""
    binary = folder / label
    binary.write_text(f"fixture build {label}")
    lock = folder / (label + ".lock")
    lock.write_text(
        f'''[[package]]
name = "rei-synthetic-dependency"
version = "{version}"
source = {{ registry = "https://pypi.org/simple" }}
sdist = {{ url = "https://files.pythonhosted.org/fixture-{version}.tar.gz", hash = "sha256:{"a" * 64}" }}
'''
    )
    reports, digests = scan_reports(sha(binary))
    pin = {
        "report_digests": digests,
        "source": label * 40,
        "digest": sha(binary),
        "lock": sha(lock),
        "inventory": inventory_digest(lock),
        "target": "isolated-test",
        "builder": "builder",
    }
    record = pin | {
        "checks": dict.fromkeys(CHECKS, "passed"),
        "reviewer": "other-reviewer",
        "approved": True,
    }
    return Candidate(binary, lock, pin, REVIEWERS, "owner"), record, reports


def test_st10b_builder_cannot_review_own_build_even_if_on_reviewer_roster(tmp_path):
    candidate, record, reports = fixture(tmp_path, "a", "1.0")
    args = candidate.binary, candidate.lock, candidate.pin
    assert verify(*args, record, REVIEWERS, reports=reports)
    assert record["builder"] in REVIEWERS
    assert not verify(*args, record | {"reviewer": record["builder"]}, REVIEWERS, reports=reports)


def test_st10d_review_distinct_rollback_after_inventory_match(tmp_path, start):
    previous, first, second = [
        fixture(tmp_path, name, ver) for name, ver in [("a", "1.0"), ("b", "2.0"), ("c", "2.0")]
    ]
    baseline, prior_review, original = previous
    gates = GATES | {"reports": original}
    assert baseline.verify(prior_review, start, **gates)
    event = start + timedelta(minutes=5)
    advisory = ("rei-synthetic-dependency", "2.0")
    affected = []
    for candidate, review, reports in (previous, first, second):
        if advisory in inventory(candidate.lock):
            affected.append(candidate.pin["digest"])
            candidate.hold("synthetic advisory", event, compromised=True)
            failed = review | {"checks": review["checks"] | {"dependency": "failed"}}
            assert not candidate.verify(failed, event, owner="owner", reports=reports, **GATES)
            assert not candidate.verify(
                prior_review, event, owner="owner", reports=reports, **GATES
            )
    assert len(set(affected)) == 2 and baseline.pin["digest"] not in affected
    assert first[0].pin["inventory"] == second[0].pin["inventory"]

    # Test the original artifact, lock and settings again while affected builds remain held.
    baseline.hold("review fallback during incident", event, compromised=True)
    review_time = event + timedelta(minutes=23)
    assert not baseline.verify(first[1], review_time, owner="owner", **gates)
    assert not baseline.verify(prior_review, review_time, **gates)
    assert not baseline.verify(
        prior_review, review_time, owner="owner", **(gates | {"current_grants": False})
    )
    assert baseline.verify(prior_review, review_time, owner="owner", **gates)
    assert baseline.events[-1]["elapsed_seconds"] == 23 * 60
    assert baseline.events[-1]["digest"] == sha(baseline.binary)
    for candidate, _, _ in (first, second):
        assert candidate.compromised and candidate.since == event
        assert [row["outcome"] for row in candidate.events] == ["hold", "denied", "denied"]


def test_st10d_review_cannot_clear_a_later_hold(tmp_path, start):
    candidate, record, reports = fixture(tmp_path, "a", "1.0")
    gates = GATES | {"owner": "owner", "reports": reports}
    candidate.hold("writer unavailable", start)
    incident = start + timedelta(minutes=61)
    candidate.hold("advisory", incident, compromised=True)
    # A late notification can move the start earlier, never the latest decision back.
    candidate.hold("delayed notice", start + timedelta(minutes=5))
    assert candidate.events[-1]["out_of_order"]
    for minute in (55, 59):
        assert not candidate.verify(record, start + timedelta(minutes=minute), **gates)
        assert candidate.compromised and candidate.since == start
        assert candidate.events[-1]["out_of_order"]
        assert not candidate.events[-1]["within_hour"]
    assert candidate.verify(record, incident, **gates)
    assert candidate.events[-1]["elapsed_seconds"] == 61 * 60
    assert not candidate.events[-1]["within_hour"]
    assert [e["outcome"] for e in candidate.events] == ["hold"] * 3 + ["denied"] * 2 + ["verified"]


def test_st10d_recovery_cannot_predate_missing_evidence(tmp_path, start):
    candidate, record, reports = fixture(tmp_path, "a", "1.0")
    candidate.hold("verification pending", start)
    latest = start + timedelta(minutes=60)
    assert not candidate.verify(record, latest, **GATES)
    assert not candidate.verify(record, start, reports=reports, **GATES)
    assert candidate.since == start and candidate.events[-1]["out_of_order"]
    assert candidate.verify(record, latest, reports=reports, **GATES)
    assert candidate.events[-1]["elapsed_seconds"] == 3600
    assert candidate.events[-1]["within_hour"] and not candidate.events[-1]["out_of_order"]
