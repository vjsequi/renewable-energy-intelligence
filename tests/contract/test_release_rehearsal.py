"""Stage 5 offline evidence. No real approval, release, grant or advisory input."""

from datetime import timedelta

import pytest

from ops.verify_release import CHECKS, Candidate, inventory_digest, sha, verify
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
        outcome = candidate.check_advisory(*advisory, event)
        assert outcome == ("no_match" if candidate is baseline else "affected")
        if outcome == "affected":
            affected.append(candidate.pin["digest"])
            assert not candidate.verify(review, event, owner="owner", reports=reports, **GATES)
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
    assert baseline.events[-1]["quarantined"] is False
    assert baseline.events[-1]["digest"] == sha(baseline.binary)
    for candidate, _, _ in (first, second):
        assert candidate.compromised and candidate.since == event
        assert [row["outcome"] for row in candidate.events] == [
            "hold",
            "denied",
            "denied",
            "denied",
        ]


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


@pytest.mark.parametrize("defect", ["replacement", "missing", "changed", "inventory"])
def test_st10d_unverified_inventory_cannot_exclude_a_build(tmp_path, start, defect):
    candidate, record, reports = fixture(tmp_path, "b", "2.0")
    previous, _, _ = fixture(tmp_path, "a", "1.0")
    original = candidate.lock.read_bytes()
    if defect == "replacement":
        candidate.lock.write_bytes(previous.lock.read_bytes())
    elif defect == "missing":
        candidate.lock.unlink()
    elif defect == "changed":
        candidate.lock.write_bytes(original + b"\n")
    else:
        pin = dict(candidate.pin, inventory=previous.pin["inventory"])
        candidate = Candidate(candidate.binary, candidate.lock, pin, REVIEWERS, "owner")
    assert candidate.check_advisory("rei-synthetic-dependency", "2.0", start) == "unknown"
    assert candidate.compromised and candidate.since == start
    assert candidate.events[-1]["digest"] == record["digest"]
    candidate.lock.write_bytes(original)
    assert not candidate.verify(record, start, reports=reports, owner="owner", **GATES)
    assert candidate.events[-1]["outcome"] == "denied"
    assert candidate.events[-1]["quarantined"] is True


@pytest.mark.parametrize(
    ("name", "version", "expected"),
    [
        ("REI_Synthetic.Dependency", "2.0", "affected"),
        ("rei-synthetic-dependency", "2.0.0", "affected"),
        ("rei-synthetic-dependency", "2.0.post1", "no_match"),
        ("rei-synthetic-dependency", ">=2.0", "unknown"),
        ("", "2.0", "unknown"),
        ("rei-synthetic-dependency", None, "unknown"),
    ],
)
def test_st10d_advisory_scope_and_existing_holds(tmp_path, start, name, version, expected):
    candidate, record, reports = fixture(tmp_path, "a", "2.0")
    candidate.hold("prior hold", start)
    now = start + timedelta(minutes=5)
    assert candidate.check_advisory(name, version, now) == expected
    assert candidate.since == start
    if expected == "no_match":
        assert not candidate.compromised
        assert candidate.verify(record, now, reports=reports, **GATES)
    else:
        assert candidate.compromised
        assert not candidate.verify(record, now, reports=reports, owner="owner", **GATES)
        assert candidate.since == start
        assert "rei-synthetic" not in str(candidate.events)


@pytest.mark.parametrize("defect", ["missing", "replaced"])
def test_st10d_excluding_a_build_requires_its_original_artifact(tmp_path, start, defect):
    candidate, record, _ = fixture(tmp_path, "a", "1.0")
    if defect == "missing":
        candidate.binary.unlink()
    else:
        candidate.binary.write_bytes(b"fixture build b")
    assert candidate.check_advisory("rei-synthetic-dependency", "2.0", start) == "unknown"
    assert candidate.events[-1]["digest"] == record["digest"]
    assert candidate.since == start and candidate.compromised


@pytest.mark.parametrize("at", [None, "2026-12-22T15:00:00", "0001-01-01T00:00:00+01:00"])
@pytest.mark.parametrize(("version", "expected"), [("1.0", "affected"), (None, "unknown")])
def test_st10d_advisory_without_reliable_time_cannot_reuse_review(
    tmp_path, start, at, version, expected
):
    candidate, record, reports = fixture(tmp_path, "a", "1.0")
    assert candidate.verify(record, start, reports=reports, **GATES)
    assert candidate.check_advisory("rei-synthetic-dependency", version, at) == expected
    assert candidate.compromised and candidate.since is None
    hold = candidate.events[-1]
    assert hold["outcome"] == "hold" and hold["digest"] == record["digest"]
    assert hold["at"] is None and hold["time_unavailable"]
    assert hold["reason"] == f"dependency advisory: {expected}"
    for minutes in (1, 61):
        now = start + timedelta(minutes=minutes)
        assert not candidate.verify(record, now, owner="owner", reports=reports, **GATES)
        denial = candidate.events[-1]
        assert denial["quarantined"] and not denial["within_hour"]
        assert denial["elapsed_seconds"] is None


def test_st10d_untimed_hold_preserves_known_events_and_blocks_recovery(tmp_path, start):
    candidate, record, reports = fixture(tmp_path, "a", "1.0")
    candidate.hold("prior hold", start)
    first = candidate.events[0].copy()
    candidate.hold("clock failure", "sensitive invalid input", compromised=True)
    assert candidate.since == start and candidate.events[0] == first
    assert "sensitive" not in str(candidate.events)
    assert not candidate.verify(record, start, owner="owner", reports=reports, **GATES)
    assert candidate.events[-1]["elapsed_seconds"] is None
    assert not candidate.events[-1]["within_hour"]


@pytest.mark.parametrize("at", [None, "2026-12-22T15:00:00", "0001-01-01T00:00:00+01:00"])
def test_st10d_untimed_review_cannot_clear_hold_or_claim_recovery(tmp_path, start, at):
    candidate, record, reports = fixture(tmp_path, "a", "1.0")
    candidate.hold("under review", start, compromised=True)
    assert not candidate.verify(record, at, owner="owner", reports=reports, **GATES)
    denial = candidate.events[-1]
    assert denial["outcome"] == "denied" and denial["at"] is None
    assert denial["time_unavailable"] and denial["elapsed_seconds"] is None
    assert not denial["within_hour"] and candidate.compromised and candidate.since == start
    now = start + timedelta(minutes=61)
    assert candidate.verify(record, now, owner="owner", reports=reports, **GATES)
    assert not candidate.events[-1]["within_hour"]
