import json
from datetime import UTC, datetime, timedelta

import pytest

from services.intake.accept import Receipt, fingerprint
from services.intake.delivery import encode


def sample(at, attempt="first", source=False):
    payload = {"site": "S01", "end": at.isoformat(), "scenario": "demo", "power_mw": 4.2}
    if source:
        payload = {
            "source": "synthetic",
            "station": "ref",
            "measured": at.isoformat(),
            "first_seen": at.isoformat(),
            "variable": "radiation",
            "value": 500,
            "quality": "valid",
        }
    event = {
        "kind": "observation" if source else "generation",
        "schema": 1,
        "submission": "slot",
        "payload": payload,
    }
    return Receipt(
        attempt,
        "slot",
        "synthetic" if source else "S01",
        at,
        fingerprint(event),
        json.dumps(event).encode(),
        "policy",
    )


def test_st09d_recovery_respects_calendar_and_original_receipt():
    from dataclasses import replace

    from services.intake.replay import restore

    at = datetime(2023, 1, 31, 10, 5, tzinfo=UTC)
    expiry = datetime(2024, 2, 29, 10, 5, tzinfo=UTC)
    first = sample(at)
    retry = replace(first, id="retry", at=at + timedelta(minutes=3))
    batch = list(map(encode, [retry, first, retry]))
    recent = restore(batch, expiry - timedelta(microseconds=1), {})
    assert recent.receipts == (first, retry)
    assert recent.withheld == {}
    old = restore(batch, expiry, {})
    assert not old.receipts
    assert old.withheld == {"first": "expired", "retry": "expired"}
    assert "power_mw" not in repr(old)


def test_c79_restore_requires_unexpired_source_rights(start):
    from services.intake.replay import restore

    receipt = sample(start, "source-ref", source=True)
    records = [encode(receipt), encode(sample(start))]
    expiry = start + timedelta(hours=4)
    permissions = {receipt.id: expiry}
    assert restore(records, start, {}).withheld == {receipt.id: "rights unverified"}
    assert receipt in restore(records, start, permissions).receipts
    result = restore(records, expiry, permissions)
    assert result.receipts == (sample(start),)
    assert result.withheld == {receipt.id: "expired"}
    assert "radiation" not in repr(result)
    with pytest.raises(ValueError):
        restore(records, start, {receipt.id: expiry.replace(tzinfo=None)})


def test_replay_rejects_conflicting_copies(start):
    from services.intake.replay import restore

    a, b = sample(start), sample(start + timedelta(seconds=1))
    with pytest.raises(ValueError):
        restore([encode(a), encode(b)], start + timedelta(seconds=2), {})


def test_retries_cannot_extend_source_permission(start):
    from dataclasses import replace

    from services.intake.replay import restore

    a = sample(start, "original", source=True)
    b = replace(a, id="retry", at=start + timedelta(minutes=2))
    expiry = start + timedelta(hours=4)
    restored = restore(
        [encode(b), encode(a)], expiry, {a.id: expiry, b.id: expiry + timedelta(minutes=2)}
    )
    assert not restored.receipts
    assert restored.withheld == {a.id: "expired", b.id: "expired"}
