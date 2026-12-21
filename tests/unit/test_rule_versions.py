from dataclasses import replace
from decimal import Decimal as D

from services.calendar import STEP
from services.read.solar import Rules, Slot, assess


def test_detector_only_changes_do_not_break_the_other_window(start):
    old = Rules()
    meter = replace(old, meter_n=5)
    short = replace(old, open_n=4)
    line = [
        Slot(start + i * STEP, D("2.4"), D("5.1"), D(400 + i * 40), rules=old) for i in range(6)
    ]
    last = replace(line[2], rules=meter, version="new")
    assert [w["type"] for w in assess([*line[:2], last]).warnings] == ["shortfall"]
    last = replace(line[5], rules=short, version="new")
    assert [w["type"] for w in assess([*line[:5], last]).warnings] == ["shortfall", "frozen"]
    caller = replace(line[5], rules=short, version="new", assignment="new")
    assert [w["type"] for w in assess([*line[:5], caller]).warnings] == ["shortfall"]


def test_cutoff_deadlines_and_retries(start):
    from datetime import date, timedelta

    from services.summary.deadlines import Cutoffs, cutoff

    for day, hour in [(date(2026, 3, 29), 14), (date(2026, 10, 25), 15)]:
        at = cutoff(day)
        assert at.hour == hour
        clock = Cutoffs()
        assert not clock.due(at - timedelta(microseconds=1))
        assert clock.due(at) == at
        assert clock.due(at + STEP) == at
        assert clock.complete(day, at)
        assert not clock.complete(day, at)
        assert clock.due(at + STEP) is None
        assert clock.due(at + timedelta(days=1, minutes=4)) == cutoff(day + timedelta(days=1))


def test_attribute_clearing_does_not_repeat_progress(start):
    slots = [Slot(start + i * STEP, D("4.624"), D("6.8"), D(800)) for i in range(3)]
    latest = replace(
        slots[-1], end=start + 3 * STEP, actual=D("6.46"), assessed_at=start + 3 * STEP + STEP / 5
    )
    when = start + 3 * STEP + STEP.resolution
    state = assess([*slots, latest], interruptions=[(when, ("outdated",))]).warnings[0]
    assert state["pending_since"] == when and state["progress"] == 1
    assert state["last_valid_assessment_at"] == latest.assessed_at
    assert state["next_assessment_at"] == start + 4 * STEP
    assert state["shortfall"] == D(".05") and state["reasons"] == ()
