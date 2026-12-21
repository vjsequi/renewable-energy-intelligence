from datetime import timedelta
from decimal import Decimal as D

import pytest

from services.calendar import STEP
from services.read.solar import Rules, Slot, assess


def line(start, n, power="2.4", radiation=600):
    return Slot(start + n * STEP, D(power), D("0.0085") * radiation, D(radiation))


def test_c51_c53_intersections_and_revisions(start):
    from services.read.maintenance import Schedule, Window

    def change(a, b, rev=1, **kw):
        return Window(
            "M",
            "S01",
            start + timedelta(seconds=a),
            start + timedelta(seconds=b),
            start - STEP,
            rev,
            **kw,
        )

    for a, b, overlap in [
        (120, 720, [1, 2, 3]),
        (300, 600, [2]),
        (299, 301, [1, 2]),
        (0, 1800, [1, 2, 3, 4, 5, 6]),
    ]:
        window = change(a, b)
        plan = Schedule([window, window])
        assert [i for i in range(8) if plan.overlaps("S01", start + i * STEP)] == overlap
        assert not plan.overlaps("S02", start + STEP)
        assert (
            plan.next_eligible("S01", start + timedelta(seconds=a))
            == start + (max(overlap) + 1) * STEP
        )
        assert plan.deadline(("S01",), start - STEP) == window.start
        assert plan.deadline(("S01",), window.start) == window.end
        assert plan.deadline(("S02",), start) is None
        assert not Schedule([change(a, b, 2, cancelled=True), window]).overlaps(
            "S01", start + max(overlap) * STEP
        )
    with pytest.raises(ValueError):
        Schedule([change(0, 300), change(0, 301)])
    with pytest.raises(ValueError):
        change(301, 300)
    slots = [line(start, i, radiation=400 + 40 * ((i - 1) % 6)) for i in range(-1, 13)]
    result = Schedule([change(0, 1800)]).evaluate("S01", slots, slots[-1].end)
    assert [c["at"] for c in result.history] == [start + 9 * STEP, start + 12 * STEP]


def test_c52_c62_timer_no_report_and_overlapping_reasons(start):
    from services.read.maintenance import Schedule, Window

    slots = [line(start, i - 5, radiation=400 + i * 40) for i in range(6)]
    plan = Schedule(
        [Window("M", "S01", start + timedelta(minutes=2), start + 2 * STEP, start - STEP, 1)]
    )

    def at(minutes):
        return plan.evaluate("S01", slots, start + timedelta(minutes=minutes)).warnings

    assert [w["state"] for w in at(0)] == ["active"] * 2
    waiting = at(2)
    assert [w["state"] for w in waiting] == ["pending"] * 2
    assert [w["next_assessment_at"] for w in waiting] == [start + 3 * STEP] * 2
    slots.append(
        Slot(
            start + STEP,
            None,
            D("5.1"),
            D(600),
            reasons=("missing",),
            assessed_at=start + timedelta(minutes=7),
        )
    )
    both = at(7)
    assert len(both) == 2
    for w in both:
        assert set(w["reasons"]) == {"maintenance", "missing"}
        assert w["pending_since"] == start + timedelta(minutes=2)
        assert w["last_valid_assessment_at"] == start
        assert w["progress"] == 0
    assert both[0]["shortfall"] is None
    assert both[0]["last_shortfall_fraction"] == D("2.7") / D("5.1")
    assert both[1]["frozen_mw"] == D("2.4")
    slots.extend([line(start, i, "5.1") for i in (2, 3, 4)])
    assert [w["state"] for w in at(10)] == ["pending"] * 2
    resumed = at(15)
    assert len(resumed) == 1 and resumed[0]["progress"] == 1 and not resumed[0]["reasons"]
    assert resumed[0]["pending_since"] == both[0]["pending_since"]
    assert resumed[0]["shortfall"] == 0 and at(20) == []


def test_c52_timer_at_measurement_boundary(start):
    from dataclasses import replace

    from services.read.maintenance import Schedule, Window

    slots = [line(start, i - 6, radiation=400 + i * 40) for i in range(6)]
    rule = Rules(meter_recover_n=2)
    slots.extend(line(start, i, "6.2", 800) for i in range(9))
    slots = [replace(x, rules=rule) for x in slots]
    plan = Schedule([Window("M", "S01", start, start + 6 * STEP, start - STEP, 1)])
    for i, progress in [(0, 0), (6, 0), (7, 1)]:
        result = plan.evaluate("S01", slots, start + i * STEP)
        assert [(w["progress"], w["pending_since"]) for w in result.warnings] == [
            (progress, start)
        ] * 2
    assert not plan.evaluate("S01", slots, start + 8 * STEP).warnings


def test_c54_c55_c56_midpoint_and_minimum(start):
    from services.read.maintenance import elevation_at, eligibility

    for angle, reason in [(-0.001, "night"), (0, "night"), (0.001, None)]:

        def sun(observer, when, angle=angle, **kwargs):
            assert when == start - timedelta(seconds=150)
            return angle

        assert eligibility(elevation_at("S01", start, sun), D(1), D(1)) == reason
    assert eligibility(0.001, D("0.99992"), D(1)) == "low_light"
    assert eligibility(0.001, D(1), D(1)) is None
    assert eligibility(None, D(2), D(1)) == "unknown_daylight"
    with pytest.raises(ValueError):
        elevation_at("S01", start + timedelta(seconds=1))
    slots = []
    for i, r in enumerate([400, 500] + [0] * 6 + [D("124.99"), 125, 165, 205, 245, 285, 325]):
        expected = D("0.008") * r
        reason = eligibility(1 if r else -1, expected, D(1))
        slots.append(
            Slot(start + i * STEP, D(0), expected, D(r), reasons=(reason,) if reason else ())
        )
    result = assess(slots)
    assert [c["at"] for c in result.history] == [start + 11 * STEP, start + 14 * STEP]
    assert result.warnings[1]["confidence"] == "lower"
