import json
from datetime import timedelta
from decimal import Decimal as D

import pytest


def test_c27_tick_manifest_and_transport(start, tmp_path):
    from services.calendar import STEP
    from services.config.sites import SITES
    from simulator.gateways import generate, tick

    frozen = generate("S01", start, 7, fault="frozen", previous=3.1234)
    assert frozen[0]["payload"]["power_mw"] == 3.1234
    first = tick(
        tmp_path, start, 7, drivers={"S02": ("driver-id", [0.8] * 5)}, faults={"S01": "shortfall"}
    )
    assert len(first) == 6 and first == tick(
        tmp_path, start, 7, drivers={"S02": ("driver-id", [0.8] * 5)}, faults={"S01": "shortfall"}
    )
    assert {e["payload"]["site"] for e in first} == SITES.keys()
    assert "driver-id" not in repr(first) and "shortfall" not in repr(first)
    truth = json.loads(next(tmp_path.glob("*.json")).read_text())
    assert truth["sites"]["S02"]["driver"] == "driver-id"
    assert truth["sites"]["S01"]["driver"] == "independent"
    for event in first:
        site = event["payload"]["site"]
        assert event["payload"]["power_mw"] == round(sum(truth["sites"][site]["minutes"]) / 5, 6)
    with pytest.raises(ValueError):
        tick(tmp_path, start, 8)
    with pytest.raises(ValueError):
        tick(tmp_path, start + timedelta(seconds=1), 8)
    assert len(tick(tmp_path, start + STEP, 8)) == 6


def test_c31_c32_c33_schema_retirement(start, clock, evidence):
    from services.intake.accept import Intake, SchemaPolicy
    from services.intake.identity import Bindings

    policy = SchemaPolicy()
    output = []

    def publish(r):
        output.append(r)
        return "ok"

    intake = Intake(
        clock,
        lambda t: (t, "test"),
        Bindings("test", {"sender": ("S01", "generation")}),
        publish,
        evidence.append,
        schemas=policy,
    )

    def submit(major):
        body = {
            "kind": "generation",
            "schema": major,
            "submission": "s" + str(major),
            "payload": {
                "scenario": "x",
                "site": "S01",
                "end": start.isoformat(),
                "power_mw": 4.2,
                "power_kw": 4200,
                "inverter_temperature_c": 42.5,
            },
        }
        if major is None:
            del body["schema"]
        return intake.accept("sender", json.dumps(body).encode())

    for bad in (None, True, 0, 3, "1"):
        status, body = submit(bad)
        assert status == 400 and body["reason"] == "unsupported_schema"
    assert not output
    assert submit(1)[0] == submit(2)[0] == 202
    with pytest.raises(ValueError):
        policy.retire("generation", 1, migrated=True, outstanding=1)
    policy.retire("generation", 1, migrated=True, outstanding=0)
    assert submit(1)[0] == 400 and submit(2)[0] == 202
    assert policy.enabled("observation", 1) and output[0].schema == 1
    assert json.loads(output[0].body)["payload"]["inverter_temperature_c"] == 42.5


def test_c10_c28_c30_c67_trust_and_variable_history(start):
    from collectors.provenance import Origin
    from collectors.stations import StationBook

    origin = Origin("MeteoGalicia", "servizos.meteogalicia.gal", "fixture-1")
    book = StationBook(origin)

    def observe(value, revision, seen, **kw):
        evidence = origin.attest(
            ["https://servizos.meteogalicia.gal/test"],
            verified=True,
            body=str(value).encode(),
            at=seen,
        )
        return book.add(
            **(
                {
                    "station": "19027",
                    "measured": start,
                    "variable": "radiation",
                    "value": value,
                    "unit": "W/m2",
                    "quality": "original-valid",
                    "revision": revision,
                    "evidence": evidence,
                }
                | kw
            )
        )

    first = observe(800, 1, start)
    corrected = observe(640, 2, start + timedelta(minutes=1))
    observe(800, 1, start + timedelta(minutes=2))
    assert book.latest("m19027", "radiation", start, start) == first
    assert book.latest("m19027", "radiation", start, start + timedelta(minutes=2)) == corrected
    observe(640, 3, start + timedelta(minutes=3), quality="invalid")
    assert (
        book.latest("m19027", "radiation", start, start + timedelta(minutes=4)).quality == "invalid"
    )
    assert observe(-2, 1, start, variable="temperature", unit="C").value == -2
    assert observe(36, 1, start, variable="wind10", unit="km/h").value == 10
    for extra in ({"station": "wrong"}, {"unit": "MW"}, {"quality": "unknown"}):
        with pytest.raises(ValueError):
            observe(610, 4, start, **extra)
    for path in (
        ["http://servizos.meteogalicia.gal/"],
        ["https://servizos.meteogalicia.gal/", "https://other.invalid"],
    ):
        with pytest.raises(PermissionError):
            origin.attest(path, verified=True, body=b"x", at=start)
    with pytest.raises(PermissionError):
        origin.attest(["https://servizos.meteogalicia.gal"], verified=False, body=b"x", at=start)
    origin.available = False
    with pytest.raises(ConnectionError):
        book.latest("m19027", "radiation", start, start)


def test_c16_c68_c78_horizon_completeness(start):
    from collectors.forecasts import Assembly, choose, normalize
    from collectors.provenance import Origin

    origin = Origin("Open-Meteo", "fixture.invalid", "r1")

    def add(run, i, now, rows, submission):
        proof = origin.attest(
            ["https://fixture.invalid/test"], verified=True, body=json.dumps(rows).encode(), at=now
        )
        run.add(i, submission, rows, proof)

    start = start.replace(minute=0)
    row = {
        "site": "W01",
        "start": (start + timedelta(hours=12)).isoformat(),
        "hub_wind": 5,
        "wind10": 3,
        "gust": None,
        "rain": 1,
        "radiation": None,
    }
    a = Assembly("a", origin, "model", "W01", start, None, 1)
    add(a, 1, start, [row], "a1")
    cutoff = start + timedelta(hours=6)
    b = Assembly(
        "b", origin, "model", "W01", cutoff - timedelta(minutes=2), cutoff - timedelta(minutes=5), 2
    )
    add(b, 1, cutoff, [row], "b1")
    add(b, 1, cutoff, [row], "b1")
    assert choose([a, b], cutoff) is a and a.inferred
    assert b.available_at is None
    after = cutoff + timedelta(minutes=1)
    later = row | {"start": (start + timedelta(hours=13)).isoformat()}
    add(b, 2, after, [later], "b2")
    assert choose([a, b], cutoff) is a and choose([a, b], after) is b
    assert b.available_at == after and len(b.hours) == 2
    assert b.hours["W01", start + timedelta(hours=12)]["gust"] is None
    with pytest.raises(ValueError):
        add(b, 1, after, [row | {"hub_wind": 6}], "b1")
    assert not b.usable(after)
    assert normalize("wind10", 36, "km/h", 10, "mean") == D(10)
    for defect in [(2, "m/s", 100, "mean"), (3, "m/s", 10, "instant"), (-1, "m/s", 10, "mean")]:
        with pytest.raises(ValueError):
            normalize("wind10", *defect)


def test_c07_c27_generation_uses_the_effective_site(start, clock, evidence):
    from services.intake.accept import Intake
    from services.intake.identity import Bindings
    from simulator.gateways import generate

    calls = []

    def send(receipt):
        calls.append(receipt)
        return "published"

    port = Intake(
        clock,
        lambda token: (token, "test"),
        Bindings("test", {"s": ("S01", "generation")}),
        send,
        evidence.append,
    )
    event = generate("S01", start, 7)[0]
    event["payload"]["end"] = "2025-12-31T12:00:00Z"
    assert port.accept("s", json.dumps(event).encode())[0] == 403
    assert not calls


def test_c25_qualification_never_invents_coverage():
    from datetime import date

    from collectors.provenance import qualification

    first = date(2026, 12, 16)
    checks = {
        first + timedelta(days=n): ([True] * 6 + [False] * 4, [True] * 19 + [False])
        for n in range(7)
    }
    result = qualification(checks)
    assert result["targets_met"] and result["station"] == 0.6 and result["forecast"] == 0.95
    assert result["station_streak"] == 6 and result["forecast_streak"] == 19
    assert not result["authorized"]
    del checks[first]
    assert not qualification(checks)["targets_met"]
