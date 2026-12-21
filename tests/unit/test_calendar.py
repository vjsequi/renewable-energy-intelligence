from datetime import date

import pytest


@pytest.mark.parametrize(
    "day,expected", [("2026-03-29", 276), ("2026-07-01", 288), ("2026-10-25", 300)]
)
def test_c08_madrid(day, expected):
    from services.calendar import day_ends

    times = list(day_ends(date.fromisoformat(day)))
    assert len({t.isoformat() for t in times}) == expected
    assert times[-1].hour == times[-1].minute == 0
    assert (
        len([t for t in times if (t.hour, t.minute) == (2, 30)])
        == {276: 0, 288: 1, 300: 2}[expected]
    )
