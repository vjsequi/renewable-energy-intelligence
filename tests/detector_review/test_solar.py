"""Hidden R27/R52 calendar labels for the offline S01 detector challenge."""

from collections import Counter
from datetime import UTC, datetime, timedelta
from decimal import Decimal as D
from itertools import pairwise
from zoneinfo import ZoneInfo

import pytest

from services.read.solar import assess

MADRID = ZoneInfo("Europe/Madrid")


@pytest.fixture(scope="module")
def timeline():
    from simulator.detector_review.solar import slots

    return list(slots())


def test_complete_madrid_calendar(timeline):
    assert len(timeline) == 52_116
    assert timeline[0].end == datetime(2026, 1, 31, 23, 5, tzinfo=UTC)
    assert timeline[-1].end == datetime(2026, 7, 31, 22, tzinfo=UTC)
    step = timedelta(minutes=5)
    assert all(b.end - a.end == step for a, b in pairwise(timeline))
    days = Counter((s.end - step).astimezone(MADRID).date() for s in timeline)
    assert Counter(days.values()) == {288: 180, 276: 1}
    assert days[datetime(2026, 3, 29).date()] == 276


def test_controls_reach_the_detector(timeline):
    # Removing a negative example must fail even when the warning counts stay zero.
    for month in range(2, 8):
        noon = {
            (end.day, end.minute): s
            for s in timeline
            if (end := s.end.astimezone(MADRID)).month == month and end.hour == 12
        }
        assert noon
        minutes = range(5, 31, 5)
        assert [noon[4, m].actual for m in minutes] == [D("5.441")] * 6
        assert [noon[11, m].actual for m in minutes] == [D("4.2")] * 6
        assert [noon[11, m].radiation for m in minutes] == [400, 440, 480, 520, 560, 599]
        assert [noon[18, m].actual for m in minutes] == [0, 0, None, None, 0, 0]
        assert [noon[25, m].actual for m in minutes] == [0] * 6
        assert [noon[25, m].reasons for m in minutes] == [
            (),
            (),
            ("low_light",),
            ("low_light",),
            (),
            (),
        ]


def labels():
    # Local minutes after noon. Neither the injection code nor detector settings supply truth.
    for month in range(2, 8):
        for day, kind, opened, pending, resolved, confidence in (
            (1, "shortfall", 15, 32, 40, None),
            (8, "frozen", 30, None, 35, "standard"),
            (15, "shortfall", 15, 35, 45, None),
            (15, "frozen", 30, 35, 40, "lower"),
            (22, "frozen", 30, None, 35, "lower"),
        ):
            noon = datetime(2026, month, day, 12, tzinfo=MADRID)
            start = noon + timedelta(minutes=opened)
            yield kind, "active", start, start, confidence
            if pending:
                yield kind, "pending", noon + timedelta(minutes=pending), start, confidence
            yield kind, "resolved", noon + timedelta(minutes=resolved), start, confidence


def openings(events, detector):
    return Counter(
        at
        for kind, state, at, start, _ in events.elements()
        if kind == detector and state == "active" and at == start
    )


def test_labelled_warning_histories(timeline):
    result = assess(timeline)
    observed = Counter(
        (e["type"], e["state"], e["at"], e["open_end"], e["sensor_confidence"])
        for e in result.history
    )
    expected = Counter(labels())
    for detector in ("shortfall", "frozen"):
        truth, found = openings(expected, detector), openings(observed, detector)
        print(
            f"{detector}: labels={truth.total()} detected={(truth & found).total()} "
            f"misses={(truth - found).total()} false_positives={(found - truth).total()}"
        )
    assert observed == expected
    assert result.warnings == []
