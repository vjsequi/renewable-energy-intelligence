from datetime import UTC, datetime, timedelta

import pytest

from services.calendar import STEP


def trial(start):
    return {
        "scope": "S01",
        "since": start,
        "until": None,
        "author": "author",
        "reviewer": "peer",
        "reason": "test",
        "impact": "6.8 to 6.4 MW",
        "settings": {"factor": "0.80"},
        "parent": None,
    }


def test_st04_reviewed_bundle_and_incident(start, evidence):
    from services.config.publish import Publisher
    from services.config.release import ReleaseGate, defaults

    spec = defaults("S01")
    gate = ReleaseGate({"peer"}, "publisher")
    p = Publisher(evidence.append, gate=gate)
    change = trial(start) | {"settings": spec, "actor": "publisher"}
    for defect in (
        {"actor": "runner"},
        {"reviewer": "runner"},
        {"settings": spec | {"station": "unknown"}},
        {"settings": spec | {"threshold": 1}},
        {"settings": spec | {"opening_readings": 0}},
        {"settings": spec | {"consecutive_readings": 1}},
        {"settings": spec | {"factor": "NaN"}},
        {"settings": spec | {"opening_shortfall_fraction": ".1"}},
        {"settings": spec | {"alert_w_m2": 0}},
        {"settings": {"factor": ".8"}},
    ):
        with pytest.raises((ValueError, PermissionError)):
            p.publish(**(change | defect))
    assert p.at("S01", start) is None
    original = p.publish(**change)
    spec["factor"] = "0.80"
    assert p.at("S01", start)["factor"] == "0.85"
    gate.held = True
    with pytest.raises(PermissionError):
        p.publish(**(change | {"since": start + STEP, "parent": original}))
    gate.held = False
    new = p.publish(**(change | {"since": start + STEP, "parent": original}))
    assert p.at("S01", start + STEP)["factor"] == "0.80"
    assert p.at("S01", start)["factor"] == "0.85"
    assert new != original
    rollback = p.publish(
        **(change | {"since": start + 2 * STEP, "parent": new, "settings": defaults("S01")})
    )
    assert rollback not in {new, original}
    assert p.at("S01", start + 2 * STEP)["factor"] == "0.85"
    with pytest.raises(ValueError):
        p.publish(
            **(change | {"since": start + 4 * STEP, "parent": rollback, "until": start + 3 * STEP})
        )
    assert all("factor" not in repr(x) for x in evidence)


def test_st08_secret_cutover_and_effective_permissions(evidence):
    from services.admin.workloads import Versions, allowed

    versions = Versions("collector", "pilot", evidence.append)
    versions.rotate("v1", None, verified=True)
    assert versions.authorize("collector", "pilot", "v1", tls=True)
    for args in [
        ("sender", "pilot", "v1", True),
        ("collector", "pilot", "v1", False),
        ("collector", "test", "v1", True),
    ]:
        with pytest.raises(PermissionError):
            versions.authorize(*args)
    with pytest.raises(PermissionError):
        versions.rotate("v2", "v1", verified=False)
    versions.rotate("v2", "v1", verified=True)
    with pytest.raises(PermissionError):
        versions.authorize("collector", "pilot", "v1", True)
    versions.suspend()
    with pytest.raises(PermissionError):
        versions.authorize("collector", "pilot", "v2", True)
    versions.available = False
    with pytest.raises(ConnectionError):
        versions.rotate("v3", "v2", verified=True)
    for code in ("s01", "s02", "s03", "w01", "w02", "w03"):
        actor = "sender-" + code
        assert allowed(actor, "invoke_own_site_intake", site=code.upper())
        assert not allowed(actor, "invoke_own_site_intake", site="other")
        for verb in ("publish", "impersonate", "update_grant", "access_secret", "read_raw"):
            assert not allowed(actor, verb, site=code.upper())


def test_st09_retention_append_only_and_restore(tmp_path, clock, start):
    from services.evidence.journal import Journal

    book = Journal(
        tmp_path / "events.sqlite",
        clock,
        writer="writer",
        reader="reviewer",
        expiry="expiry",
        release="fixture-build",
    )

    def append(actor, kind="technical", **kw):
        return book.append(
            actor,
            {"action": "read", "subject": "id", "scope": "assigned", "revision": "r1"},
            kind=kind,
            **kw,
        )

    with pytest.raises(PermissionError):
        append("reader")
    with pytest.raises(ValueError):
        book.append("writer", {"action": "read", "chat": "sensitive"})
    append("writer")
    append("writer", "business")
    append("writer", "business", provider_until=start + STEP)
    with pytest.raises(PermissionError):
        book.review("writer")
    assert len(book.review("reviewer")) == 3
    backup = book.review("reviewer")
    clock.now += 2 * STEP
    assert len(book.review("reviewer")) == 2
    clock.now = start + timedelta(days=30)
    assert len(book.review("reviewer")) == 1
    with pytest.raises(PermissionError):
        book.expire("reviewer")
    assert book.expire("expiry") == 2
    book.restore("expiry", backup)
    assert len(book.review("reviewer")) == 1
    clock.now = datetime(2028, 1, 19, 9, 5, tzinfo=UTC)
    assert book.review("reviewer") == []
    assert book.expire("expiry") == 1
    book.restore("expiry", backup)
    assert book.review("reviewer") == []
    book.close()


def test_st10_deny_reports_and_recovery(tmp_path, start):
    from ops.verify_release import CHECKS, Candidate, inventory_digest, sha
    from tests.fixtures.release import scan_reports

    artifact = tmp_path / "fixture"
    artifact.write_text("candidate")
    reports, digests = scan_reports(sha(artifact))
    pin = {
        "report_digests": digests,
        "source": "1" * 40,
        "lock": sha("uv.lock"),
        "builder": "builder",
        "target": "isolated-test",
        "inventory": inventory_digest("uv.lock"),
        "digest": sha(artifact),
    }
    record = dict(pin, reviewer="peer", approved=True, checks={k: "passed" for k in CHECKS})
    gate = Candidate(artifact, "uv.lock", pin, {"peer"}, "owner")
    now = start

    def prove(**kw):
        return gate.verify(
            record,
            now,
            reports=reports,
            **(
                {"current_grants": True, "settings_verified": True, "evidence_available": True} | kw
            ),
        )

    assert prove()
    gate.hold("fixture advisory", start, compromised=True)
    now = start + timedelta(minutes=58)
    assert not prove()
    for defect in ("current_grants", "settings_verified", "evidence_available"):
        assert not prove(owner="owner", **{defect: False})
    record["checks"].pop("dependency")
    assert not prove(owner="owner")
    record["checks"]["dependency"] = "passed"
    assert not prove(owner="builder")
    assert prove(owner="owner")
    assert gate.events[-1]["elapsed_seconds"] == 3480
    assert any(e.get("reason") == "fixture advisory" for e in gate.events)
    artifact.write_text("changed")
    assert not prove()
