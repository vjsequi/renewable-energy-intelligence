"""ST-09B. Attempt changes through the only journal path accepting existing IDs."""

import json
from datetime import datetime, timedelta

import pytest

from services.evidence.journal import Journal
from services.read.versions import version


@pytest.fixture
def journal(tmp_path, clock):
    book = Journal(
        tmp_path / "events.sqlite",
        clock,
        writer="writer-private",
        reader="reviewer",
        expiry="expiry",
        release="journal-build-1",
    )
    try:
        yield book
    finally:
        book.close()


def conflicting_copy(original, target):
    # Keep a valid digest so a malformed backup cannot explain the refusal.
    identity, at, deadline, kind, data, _ = original
    if target == "deletion policy":
        earlier = datetime.fromisoformat(deadline) - timedelta(days=1)
        deadline = earlier.isoformat(timespec="microseconds")
    else:
        data = json.dumps(json.loads(data) | {"revision": "untrusted-replacement"})
    row = identity, at, deadline, kind, data
    return *row, version("journal", row)


@pytest.mark.parametrize("actor", ["client-private", "model-runner-private", "writer-private"])
@pytest.mark.parametrize("target", ["receipt", "evidence", "deletion policy"])
def test_st09b_denied_replacement_preserves_original_and_records_refusal(journal, actor, target):
    action = "receipt" if target == "receipt" else "decision"
    journal.append("writer-private", {"action": action, "revision": "original"}, kind="business")
    (original,) = journal.review("reviewer")
    replacement = conflicting_copy(original, target)
    with pytest.raises(PermissionError):
        journal.restore(actor, [replacement])

    rows = journal.review("reviewer")
    assert rows[0] == original
    assert len(rows) == 2
    denial = rows[1]
    assert denial[0] != original[0]
    assert denial[3] == "technical"
    event = json.loads(denial[4])
    assert event["action"] == "restore" and event["decision"] == "denied"
    assert event["subject"] == version("actor", actor)
    assert event["reason"] and event["attempt"] and event["policy"]
    assert event["scope"] == "journal"
    assert event["release"] == "journal-build-1"
    assert all(value not in denial[4] for value in (actor, original[0], "untrusted-replacement"))
    with pytest.raises(PermissionError):
        journal.review(actor)


def test_st09b_repeated_denials_precede_input_access_and_expire_separately(journal, clock):
    def untrusted():
        yield pytest.fail("Denied callers cannot submit rows for inspection")

    journal.append("writer-private", {"action": "receipt"}, kind="business")
    (original,) = journal.review("reviewer")
    for _ in range(2):
        with pytest.raises(PermissionError):
            journal.restore("client-private", untrusted())
    rows = journal.review("reviewer")
    assert len(rows) == 3
    assert len({json.loads(row[4])["attempt"] for row in rows[1:]}) == 2
    clock.now += timedelta(days=30)
    assert journal.expire("expiry") == 2
    journal.restore("expiry", rows)
    assert journal.review("reviewer") == [original]


@pytest.mark.parametrize("release", [None, "", " ", "control\ncharacter"])
def test_st09b_denial_needs_a_configured_release(tmp_path, clock, release):
    with pytest.raises(ValueError, match="release"):
        Journal(
            tmp_path / "events.sqlite",
            clock,
            writer="writer",
            reader="reviewer",
            expiry="expiry",
            release=release,
        )
