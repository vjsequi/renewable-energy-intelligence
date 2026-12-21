import json
from datetime import timedelta


def envelope(site, start, submission="a", value=4.2):
    return json.dumps(
        {
            "kind": "generation",
            "submission": submission,
            "schema": 1,
            "payload": {
                "site": site,
                "end": start.isoformat(),
                "power_mw": value,
                "scenario": "id1",
            },
        }
    ).encode()


def test_st01_six_senders(start, clock, fixture, evidence):
    from services.intake.accept import Intake
    from services.intake.identity import Bindings

    published = []

    def publish(receipt):
        published.append(receipt)
        return f"ack-{len(published)}"

    sites = fixture["sites"]
    bindings = Bindings("test", {"job" + s: (s, "generation") for s in sites})
    intake = Intake(
        clock, lambda token: ("job" + token, "test"), bindings, publish, evidence.append
    )
    for site in sites:
        for claimed in sites:
            for uid, value in [("a", 4.2), ("b", 3.9), ("a", 4.2)]:
                status, body = intake.accept(site, envelope(claimed, start, uid, value))
                assert status == (202 if site == claimed else 403)
                if site != claimed:
                    assert claimed not in str(body)
                clock.now += timedelta(milliseconds=1)
    assert len(published) == 18
    assert published[0].at == start
    assert len({x.id for x in published}) == 18
    assert "power_mw" not in repr(evidence)
    bindings.suspend("jobS01")
    assert intake.accept("S01", envelope("S01", start))[0] == 403
    assert intake.accept("S02", envelope("S02", start))[0] == 202
    bindings.available = False
    assert intake.accept("S02", envelope("S02", start))[0] == 503
    assert len(published) == 19


def test_admission(clock, evidence, start, broken_writer):
    from services.intake.accept import Intake
    from services.intake.identity import Bindings

    i = Intake(
        clock,
        lambda t: ("actor", "test"),
        Bindings("test", {"actor": ("S01", "generation")}),
        broken_writer,
        evidence.append,
    )
    for raw, code in [
        (b"", 400),
        (b"a" * 262145, 413),
        (b"{}", 422),
        (envelope("S01", start, value=None), 422),
        (envelope("S01", start, value=True), 422),
        (envelope("S01", start), 503),
    ]:
        assert i.accept("id", raw)[0] == code
    assert i.accept("", envelope("S01", start))[0] == 401


def test_progress_distinguishes_silence(start):
    from services.intake.progress import Progress

    progress = Progress({"a", "b"})
    deadline = start + timedelta(minutes=2)
    assert progress.status("S01", start, start) == "Awaiting report"
    progress.close("a", deadline, [(1, "S01", start, deadline, "a-1")], 1)
    progress.observe("a-1", "S01", start, deadline)
    assert progress.status("S01", start, deadline) == "Processing"
    assert progress.status("S02", start, deadline) == "Delayed"
    progress.close("b", deadline, [], 0)
    assert progress.status("S02", start, deadline) == "Unavailable"
    progress.close("b", deadline, [(2, "W01", start, deadline, "b-2")], 2)
    assert progress.status("S02", start, deadline) == "Delayed"


def test_c27_simulator_repeats(start):
    from simulator.gateways import generate

    a, truth = generate("S01", start, seed=5, fault="frozen")
    assert (a, truth) == generate("S01", start, seed=5, fault="frozen")
    assert len(truth["minutes"]) == 5 and "frozen" not in str(a)
    assert a["payload"]["power_mw"] == 2.4
