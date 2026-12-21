import json
from datetime import timedelta
from decimal import Decimal


def test_c03_c05_replay_whole_day(start, fixture, clock, evidence):
    """Independently count acknowledged attempts, then remove one from all three paths."""
    from services.calendar import utc
    from services.intake.accept import Intake
    from services.intake.delivery import Publisher, reconcile
    from services.intake.identity import Bindings
    from services.intake.replay import restore
    from services.intake.staging import Reading, winners
    from simulator.delivery import TOPIC, FixtureBroker

    broker = FixtureBroker(clock)
    intake = Intake(
        clock,
        lambda actor: (actor, "test"),
        Bindings("test", {s: (s, "generation") for s in fixture["sites"]}),
        Publisher(broker, TOPIC),
        evidence.append,
    )
    accepted = set()

    def submit(site, index, value, submission):
        report = {
            "kind": "generation",
            "schema": 1,
            "submission": submission,
            "payload": {
                "site": site,
                "end": (start + timedelta(minutes=5 * index)).isoformat(),
                "power_mw": value,
                "scenario": "synthetic-01",
            },
        }
        code, result = intake.accept(site, json.dumps(report).encode())
        assert code == 202
        accepted.add(result["attempt"])
        return result["attempt"]

    for i in range(288):
        clock.now = start + timedelta(minutes=5 * i)
        for site in fixture["sites"]:
            submit(site, i, 6, f"slot-{i}")
    clock.now += timedelta(seconds=1)
    submit("S01", 0, 3, "correction")
    clock.now += timedelta(seconds=1)
    lost = submit("S01", 0, 6, "slot-0")
    assert len(accepted) == 1730
    data = [r[3] for r in broker.warehouse]
    gap = reconcile(broker.changes[:-1], data[:-1], broker.archive[:-1], confirmed=accepted)
    assert gap.missing_changes == gap.missing_warehouse == gap.missing_archive == {lost}
    assert not gap.complete

    replay = [*reversed(broker.archive), broker.archive[0]]
    result = reconcile(broker.changes, data, replay, confirmed=accepted)
    assert result.complete
    assert result.deadlines["S01", "slot-0"] == start + timedelta(seconds=60)
    restored = restore(replay, start + timedelta(hours=24), {})
    assert not restored.withheld
    assert {r.id for r in restored.receipts} == accepted

    def readings():
        for r in restored.receipts:
            payload = json.loads(r.body)["payload"]
            yield Reading(
                r.producer,
                utc(payload["end"]),
                r.submission,
                r.at,
                r.schema,
                Decimal(payload["power_mw"]),
            )

    resolved = winners(readings())
    assert len(resolved.values) == 1728
    assert resolved.duplicates == 1
    assert resolved.values["S01", start].mw == 3
    assert sum(r.mw for r in resolved.values.values()) / 12 == Decimal("863.75")
