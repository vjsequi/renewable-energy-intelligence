import json
from datetime import timedelta
from pathlib import Path

import pytest

from services.calendar import STEP
from services.read.maintenance import Schedule, Window


def test_c27_private_transport_truth(start, tmp_path):
    from simulator.gateways import attempts, tick

    scenario = json.loads(Path("tests/fixtures/scenarios.json").read_text())
    reports = tick(
        tmp_path, start, scenario["seed"], faults=scenario["faults"], previous=scenario["prior"]
    )
    delivery = attempts(reports, scenario["attempt_seconds"])
    assert [r["payload"]["site"] for _, r in delivery] == ["S01", "W01", "W02", "W03", "S01", "S02"]
    assert delivery[0][1] == delivery[-2][1]
    assert delivery[0][1]["payload"]["power_mw"] == 4.2
    assert delivery[-2][0] == start + timedelta(seconds=9)
    assert delivery[-1][0] == start + timedelta(minutes=8)
    assert reports[2]["payload"]["power_mw"] == 0
    assert "frozen" not in repr(delivery) and "minutes" not in repr(delivery)
    delivery[0][1]["payload"]["power_mw"] = 0
    assert delivery[-2][1]["payload"]["power_mw"] == reports[0]["payload"]["power_mw"] == 4.2
    for invalid in ({"S01": [-1]}, {"unknown": [0]}, {"S02": [True]}):
        with pytest.raises(ValueError):
            attempts(reports, invalid)


def test_partial_minutes_use_union_and_known_revisions(start, tmp_path):
    from simulator.gateways import tick

    def change(name, a, b, rev=1, **kw):
        return Window(
            name,
            "S01",
            start + timedelta(seconds=a),
            start + timedelta(seconds=b),
            start - STEP,
            rev,
            **kw,
        )

    plan = Schedule(
        [
            change("A", 30, 90),
            change("B", 60, 150),
            change("C", 180, 300),
            change("C", 180, 300, 2, cancelled=True),
        ]
    )
    reports = tick(tmp_path, start + STEP, 1, plan=plan)
    data = json.loads(next(tmp_path.glob("*.json")).read_text())["sites"]
    assert data["S01"]["availability"] == [0.5, 0, 0.5, 1, 1]
    assert data["S02"]["availability"] == [1] * 5
    assert data["S01"]["minutes"][1] == 0
    assert reports[0]["payload"]["power_mw"] == round(sum(data["S01"]["minutes"]) / 5, 6)
    assert "availability" not in repr(reports)
    with pytest.raises(ValueError):
        tick(tmp_path, start + STEP, 1, plan=Schedule())
