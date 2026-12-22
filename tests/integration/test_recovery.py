"""Isolated drills. No live pointer, authorization or release action."""

import json
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal

import pytest

from ops.verify_release import CHECKS, Candidate, inventory_digest, sha
from services.calendar import MADRID, STEP, utc
from services.config.sites import SITES
from services.intake.accept import Intake, Receipt, SchemaPolicy, fingerprint
from services.intake.delivery import encode, reconcile
from services.intake.identity import Bindings
from services.intake.replay import restore
from services.intake.staging import Reading, winners
from services.read.grants import Grants, Session
from services.read.query import Reader
from services.summary.publish import Cache
from tests.fixtures.release import scan_reports


def generation(site, end, submission, power, major=1, delay=0):
    field = "power_kw" if major == 2 else "power_mw"
    body = {
        "kind": "generation",
        "schema": major,
        "submission": submission,
        "payload": {"scenario": "drill", "site": site, "end": end.isoformat(), field: power},
    }
    return Receipt(
        submission,
        submission,
        site,
        end + timedelta(seconds=delay),
        fingerprint(body),
        json.dumps(body).encode(),
        "fixture-policy",
    )


def rebuild(recovered):
    assert not recovered.withheld
    readings = []
    for r in recovered.receipts:
        payload = json.loads(r.body)["payload"]
        value = payload["power_mw" if r.schema == 1 else "power_kw"]
        readings.append(
            Reading(
                r.producer, utc(payload["end"]), r.submission, r.at, r.schema, Decimal(str(value))
            )
        )
    result = winners(readings)
    assert not result.rejections and not result.delayed
    return result


def test_c24_st07d_closed_day_reconcile_and_revoke(evidence):
    start = utc("2026-10-24T22:00Z")
    ends = [start + STEP * i for i in range(1, 289)]
    assert {t.astimezone(MADRID).fold for t in ends} == {0, 1}
    rows = [generation(site, t, f"{site}-{i}", 3) for site in SITES for i, t in enumerate(ends)]
    rows.extend(
        [
            generation("S01", ends[0], "correction", 6000, 2, delay=60),
            replace(rows[0], id="retry", at=ends[0] + 2 * STEP),
        ]
    )
    messages = list(map(encode, rows))
    ids = {r.id for r in rows}
    warehouse = messages[::-1] + [messages[0]]
    broken = reconcile(messages, warehouse, messages[1:], confirmed=ids)
    assert not broken.complete and broken.missing_archive == {rows[0].id}
    fixed = reconcile(messages, warehouse, messages, confirmed=ids)
    assert fixed.complete and fixed.deadlines["S01", rows[0].submission] == ends[0] + timedelta(
        seconds=60
    )
    now = ends[-1] + STEP
    recovered = restore(warehouse, now, {})
    assert {r.id for r in recovered.receipts} == ids
    result = rebuild(recovered)
    assert len(result.values) == 1728 and result.duplicates == 1
    assert result.values["S01", ends[0]].mw == 6
    assert sum(r.mw for r in result.values.values()) / 12 == Decimal("432.25")
    grants = Grants(lambda: now)
    action = "generation_overview"
    user = Session("operator", True, now + STEP)
    grants.replace(user.subject, {action: ["S01", "S02"]})

    def select(_, scope):
        return {"sites": [{"site": s, "mw": result.values[s, ends[0]].mw} for s in scope]}

    reader = Reader(grants, select, Cache(), evidence.append)
    page = reader.query(user, action, page_size=1)
    grants.replace(user.subject, {action: ["S02"]})
    reader.cache = Cache()
    for path in ("direct", "cache"):
        with pytest.raises(PermissionError):
            reader.query(user, action, path=path, page_size=1, page_token=page["next_page"])
        assert reader.query(user, action, path=path)["value"]["sites"] == [{"site": "S02", "mw": 3}]


def test_c33_st01e_retirement_preserves_archive_and_scoped_containment(start, clock, evidence):
    a = generation("S01", start, "a", 4.2)
    b = generation("S01", start, "b", 3900, 2, 1)
    retry = replace(a, id="retry", at=start + timedelta(seconds=2))
    other = generation("S02", start, "other", 6)
    c = generation("S01", start, "c", 4.2, 1, 3)
    policy = SchemaPolicy()
    senders = Bindings(
        "test",
        {
            "old": ("S01", "generation"),
            "other": ("S02", "generation"),
            "weather": ("sim", "observation"),
        },
    )
    accepted = []

    def publish(receipt):
        accepted.append(receipt)
        return receipt.id

    intake = Intake(
        clock,
        lambda principal: (principal, "test"),
        senders,
        publish,
        evidence.append,
        schemas=policy,
    )
    assert intake.accept("old", b.body)[0] == 202
    disputed = accepted[0]
    senders.suspend("old")
    assert intake.accept("old", c.body)[0] == 403
    assert intake.accept("other", other.body)[0] == 202
    assert accepted[0] == disputed and disputed.authorization
    policy.retire("generation", 1, migrated=True, outstanding=0)
    # Separate replacement binding in an isolated recovery fixture.
    intake.policy = Bindings("test", senders.entries | {"new": ("S01", "generation")})
    assert intake.accept("new", c.body)[0] == 400
    assert intake.accept("new", b.body)[0] == 202
    assert intake.accept("old", b.body)[0] == 403
    sample = {
        "kind": "observation",
        "submission": "sample",
        "schema": 1,
        "payload": {
            "source": "sim",
            "station": "sim-S01",
            "measured": start.isoformat(),
            "first_seen": start.isoformat(),
            "variable": "radiation",
            "value": 750,
            "quality": "original-valid",
        },
    }
    body = json.dumps(sample).encode()
    assert intake.accept("weather", body)[0] == 202
    obs = accepted[-1]
    assert restore([encode(obs)], start + STEP, {}).withheld == {obs.id: "rights unverified"}
    messages = list(map(encode, [other, retry, b, a]))
    as_of = start + STEP
    pre = rebuild(restore(messages, as_of, {}))
    assert len(pre.values) == 2 and sum(r.mw for r in pre.values.values()) / 12 == Decimal("0.825")
    messages.insert(0, encode(c))
    complete = restore(messages, as_of, {})
    assert rebuild(complete).values["S01", start].mw == Decimal("4.2")
    assert set(complete.receipts) == {a, b, c, other, retry}
    with pytest.raises(ValueError, match="decoder"):
        restore(messages, as_of, {}, decoders={("generation", 2)})


@pytest.mark.parametrize("minutes", [55, 61])
def test_c84_review_included_in_recovery_clock(tmp_path, start, minutes):
    artifact = tmp_path / "fixture"
    artifact.write_bytes(b"isolated test candidate")
    reports, digests = scan_reports(sha(artifact))
    pin = {
        "report_digests": digests,
        "digest": sha(artifact),
        "source": "a" * 40,
        "lock": sha("uv.lock"),
        "inventory": inventory_digest("uv.lock"),
        "builder": "builder",
        "target": "isolated-test",
    }
    candidate = Candidate(artifact, "uv.lock", pin, {"peer"}, "owner")
    record = pin | {"reviewer": "peer", "approved": True, "checks": dict.fromkeys(CHECKS, "passed")}
    candidate.hold("advisory", start, compromised=True)
    candidate.hold("writer unavailable", start + STEP)
    gates = {
        "current_grants": True,
        "settings_verified": True,
        "evidence_available": True,
        "reports": reports,
        "owner": "owner",
    }
    for field in gates:
        assert not candidate.verify(record, start + 2 * STEP, **(gates | {field: None}))
    for defect in ({"checks": {}}, {"reviewer": "builder"}, {"approved": False}):
        assert not candidate.verify(record | defect, start + 3 * STEP, **gates)
    assert candidate.compromised and candidate.since == start
    assert candidate.verify(record, start + timedelta(minutes=minutes), **gates)
    assert candidate.events[-1]["elapsed_seconds"] == minutes * 60
    assert candidate.events[-1]["within_hour"] == (minutes <= 60)
    assert [r["outcome"] for r in candidate.events] == ["hold"] * 2 + ["denied"] * 8 + ["verified"]
