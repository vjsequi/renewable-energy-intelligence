from datetime import date, timedelta
from decimal import Decimal as D

import pytest

from services.calendar import MADRID, utc
from services.read.maintenance import Schedule, Window
from services.summary.freeze import Factor, clock, hours, project


@pytest.mark.parametrize("day,size", [("2026-03-29", 23), ("2026-07-12", 24), ("2026-10-25", 25)])
def test_c17_calendar(day, size):
    target = date.fromisoformat(day)
    grid = hours(target)
    assert len(set(grid)) == len(grid) == size
    assert {t.astimezone(MADRID).date() for t in grid} == {target}
    assert clock(target).astimezone(MADRID).hour == 16
    assert clock(target).astimezone(MADRID).date() == target - timedelta(days=1)


def test_c44_c71_segmented_factor_outages_and_cancellation():
    h = utc("2026-06-18T08:00Z")
    at = clock(h.date())
    later = at + timedelta(minutes=1)

    def m(offset):
        return h + timedelta(minutes=offset)

    updates = [Factor("S01", m(30), later, D(".80"))]
    assert project("S01", h, 800, at, changes=updates)[0] == D("6.8")
    assert project("S01", h, 800, later, changes=updates)[0] == D("6.6")
    changes = [Factor("S01", m(30), at, D(".80"))]
    plan = Schedule(
        [
            Window("a", "S01", m(15), m(30), at, 1),
            Window("b", "S01", m(20), m(45), at, 1),
            Window("b", "S01", m(20), m(45), later, 2, True),
        ]
    )
    assert project("S01", h, 800, at, plan, changes) == (D("3.3"), D("2.64"), D("3.96"))
    assert project("S01", h, 800, later, plan, changes)[0] == D("4.9")


def test_c72_cutout_darkness_and_coverage():
    h = utc("2026-06-18T00:00Z")
    at = clock(h.date())
    for speed, mwh in [(3, 0), (6, D(20) / 9), (12, 20), (24, 20), (25, 0)]:
        assert abs(project("W01", h, speed, at)[0] - mwh) < D("1e-12")
    assert project("W01", h, 24, at) == (20, 20, 0)
    assert project("S01", h, 800, at) == (0, 0, 0)
    assert project("S01", h, None, at) is None
    for minutes, expected in [(30, 10), (60, 0)]:
        plan = Schedule([Window("a", "W01", h, h + timedelta(minutes=minutes), at, 1)])
        assert project("W01", h, 12, at, plan)[0] == expected
        assert project("W01", h, None, at, plan) is None
