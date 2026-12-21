import json
from datetime import timedelta
from pathlib import Path

import pytest
import yaml


def test_transport_contract():
    config = Path("ops/delivery.yaml")
    assert config.exists(), "missing Terraform and simulator delivery contract"
    contract = yaml.safe_load(config.read_text())
    assert contract["replay_hours"] == 24
    assert contract["retention_seconds"] > 86400
    assert contract["receipt_version"] == 1
    assert contract["region"] == "europe-southwest1"


def test_publication_requires_a_confirmed_reference(start, clock, evidence):
    from services.intake.accept import Intake
    from services.intake.identity import Bindings

    policy = Bindings("test", {"actor": ("S01", "generation")})
    intake = Intake(clock, lambda _: ("actor", "test"), policy, lambda _: None, evidence.append)
    raw = json.dumps(
        {
            "kind": "generation",
            "schema": 1,
            "submission": "s",
            "payload": {"site": "S01", "end": start.isoformat(), "scenario": "a", "power_mw": 4.2},
        }
    ).encode()
    status, body = intake.accept("verified", raw)
    assert status == 503
    assert "publication" not in body


def test_original_receipt_survives_redelivery(start):
    from services.intake.accept import Receipt
    from services.intake.delivery import decode, encode, fingerprint

    event = {
        "kind": "generation",
        "schema": 1,
        "submission": "s",
        "payload": {"site": "S01", "end": start.isoformat(), "scenario": "a", "power_mw": 4.2},
    }
    raw = json.dumps(event, indent=2).encode()
    receipt = Receipt("attempt-1", "s", "S01", start, fingerprint(event), raw, "policy-1")
    payload = encode(receipt)
    assert decode(payload) == receipt
    assert decode(payload).at == start
    assert json.loads(payload)["kind"] == "generation"
    for field in (
        "version",
        "schema",
        "producer",
        "body_id",
        "submission",
        "kind",
        "at",
        "authorization",
    ):
        tampered = json.loads(payload)
        tampered[field] = None
        with pytest.raises(ValueError):
            decode(json.dumps(tampered).encode())


def test_st06_gap_regression_cannot_prove_absence(start):
    from services.intake.progress import Progress

    p = Progress({"old", "new"})
    deadline = start + timedelta(minutes=2)
    p.close("old", deadline, [(1, "S01", start, start, "a")], 1)
    p.observe("a", "S01", start, start)
    p.close("new", deadline, [], 0)
    assert p.status("W01", start, deadline) == "Unavailable"
    p.close("old", deadline + timedelta(seconds=5), [], 0)
    assert p.status("W01", start, deadline + timedelta(seconds=5)) == "Delayed"
    assert p.status("S01", start, deadline) == "Processing"


def test_st06_unsettled_attempt_prevents_silence(start):
    from services.intake.progress import Progress

    p = Progress({"epoch"})
    deadline = start + timedelta(minutes=2)
    p.close("epoch", deadline, [(1, None, start, None, "pending")], 1)
    assert p.status("W01", start, deadline) == "Delayed"
    p.close("epoch", deadline, [(1, "S01", start, deadline, "pending")], 1)
    p.observe("pending", "S01", start, deadline)
    assert p.status("W01", start, deadline) == "Unavailable"
    assert p.status("S01", start, deadline) == "Processing"


def test_unknown_broker_ack_and_reconciliation(start, clock, evidence):
    from services.intake.accept import Intake
    from services.intake.delivery import Publisher, decode, reconcile
    from services.intake.identity import Bindings

    class Broker:
        def __init__(self):
            self.messages = []

        def publish(self, topic, data):
            assert topic == "projects/rei-synthetic-test/topics/rei-test-receipts"
            self.messages.append(data)
            return self

        def result(self, timeout):
            assert 0 < timeout <= 5
            if len(self.messages) == 1:
                raise TimeoutError
            return str(len(self.messages))

    broker = Broker()
    publish = Publisher(broker, "projects/rei-synthetic-test/topics/rei-test-receipts")
    intake = Intake(
        clock,
        lambda principal: (principal, "test"),
        Bindings("test", {"actor": ("S01", "generation")}),
        publish,
        evidence.append,
    )
    raw = json.dumps(
        {
            "kind": "generation",
            "schema": 1,
            "submission": "s",
            "payload": {"site": "S01", "end": start.isoformat(), "scenario": "a", "power_mw": 4.2},
        }
    ).encode()
    assert intake.accept("actor", raw)[0] == 503
    clock.now += timedelta(seconds=30)
    status, confirmation = intake.accept("actor", raw)
    assert status == 202 and confirmation["publication"] == "2"
    a, b = broker.messages
    first, second = map(decode, [a, b])
    assert first.id != second.id and first.body_id == second.body_id
    assert (first.kind, first.schema) == ("generation", 1)
    # Independent closure has since resolved the timed-out dispatch.
    confirmed = {first.id, second.id}
    result = reconcile([a, b], [b, a, a], [b], confirmed=confirmed)
    assert result.missing_archive == {first.id}
    assert not result.complete
    assert result.deadlines["S01", "s"] == start + timedelta(seconds=60)
    assert reconcile([a, b], [b, a], [b, a, a], confirmed=confirmed).complete
    assert reconcile([a], [a, b], [a], confirmed={first.id}).unexpected == {second.id}
    assert not reconcile([a, b], [b], [a, b], confirmed=confirmed).complete
    altered = json.loads(a)
    altered["authorization"] = "changed"
    with pytest.raises(ValueError):
        reconcile([a], [a], [json.dumps(altered).encode()], confirmed={first.id})


def test_late_epoch_does_not_override_seen_history(start):
    from services.intake.progress import Progress

    p = Progress({"new"})
    deadline = start + timedelta(minutes=2)
    a = (1, "S01", start, start, "a")
    p.observe("a", "S01", start, start)
    p.close("new", deadline, [a], 1)
    p.close("new", deadline + timedelta(seconds=1), [(1, "S02", start, start, "a")], 1)
    assert p.status("W01", start, deadline + timedelta(seconds=2)) == "Delayed"
    assert p.status("S02", start, deadline + timedelta(seconds=2)) == "Delayed"
    assert p.status("S01", start, deadline) == "Processing"
    with pytest.raises(PermissionError):
        p.close("other", deadline, [], 0)


def test_independent_change_path_is_required(start):
    from services.intake.progress import Attempt, Progress

    p = Progress({"one"})
    deadline = start + timedelta(minutes=2)
    event = Attempt(1, "S01", start, start, "a")
    p.close("one", deadline, [event], 1)
    assert p.status("W01", start, deadline) == "Delayed"
    p.observe("a", "S01", start, start)
    assert p.status("S01", start, deadline) == "Processing"
    assert p.status("W01", start, deadline) == "Unavailable"
    p.observe("b", "W02", start, deadline)
    assert p.status("W01", start, deadline) == "Delayed"
    assert p.status("W02", start, deadline) == "Processing"
    p.close("one", deadline, [event, Attempt(2, "W02", start, deadline, "b")], 2)
    assert p.status("W01", start, deadline) == "Unavailable"


def test_unresolved_sequence_cannot_be_forgotten(start):
    from services.intake.progress import Progress

    p = Progress({"epoch"})
    deadline = start + timedelta(minutes=2)
    p.close("epoch", deadline, [(1, "S01", start, None, "pending")], 1)
    p.close("epoch", deadline, [], 0)
    assert p.status("S01", start, deadline) == "Delayed"
    p.close("epoch", deadline, [(1, None, start, deadline, "other")], 1)
    assert p.status("S01", start, deadline) == "Delayed"
    p.close("epoch", deadline, [(1, None, start, deadline, "pending")], 1)
    assert p.status("S01", start, deadline) == "Unavailable"


def test_an_incomplete_sequence_must_be_accounted_for(start):
    from services.intake.progress import Progress

    p = Progress({"epoch"})
    deadline = start + timedelta(minutes=2)
    p.close("epoch", deadline, [(2, None, start, start, "b")], 2)
    p.close("epoch", deadline, [(1, None, start, start, "a")], 1)
    assert p.status("W03", start, deadline) == "Delayed"
    p.close("epoch", deadline, [(1, None, start, start, "a"), (2, None, start, start, "b")], 2)
    assert p.status("W03", start, deadline) == "Unavailable"
