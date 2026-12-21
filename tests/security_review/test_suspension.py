"""ST-01C supplemental developer exercise using the in-process authorization policy."""

from datetime import timedelta

from services.intake.accept import Intake
from services.intake.identity import Bindings
from tests.contract.test_intake import envelope


def test_suspending_one_sender_keeps_five_active_and_an_outage_stops_all(clock, start, evidence):
    sites = ("S01", "S02", "S03", "W01", "W02", "W03")
    policy = Bindings("test", {s: (s, "generation") for s in sites})
    sent = []

    def publish(receipt):
        sent.append(receipt.producer)
        return receipt.id

    intake = Intake(clock, lambda s: (s, "test"), policy, publish, evidence.append)
    assert intake.accept("S01", envelope("S01", start))[0] == 202
    policy.suspend("S01")
    clock.now += timedelta(microseconds=1)
    assert intake.accept("S01", envelope("S01", start))[0] == 403
    for site in sites[1:]:
        assert intake.accept(site, envelope(site, start))[0] == 202
    assert sent == ["S01", "S02", "S03", "W01", "W02", "W03"]
    policy.available = False
    for site in sites:
        assert intake.accept(site, envelope(site, start, "next"))[0] == 503
    assert len(sent) == 6
    assert [entry["status"] for entry in evidence if "status" in entry] == [403] + [503] * 6
