from datetime import timedelta
from decimal import Decimal as D

import pytest


def series(start, values, radiation=None, **kw):
    from services.read.solar import Slot

    return [
        Slot(
            end=start + i * timedelta(minutes=5),
            actual=D(str(v)) if v is not None else None,
            expected=D("6.8"),
            radiation=D(str(radiation[i] if radiation else 800)),
            **kw,
        )
        for i, v in enumerate(values)
    ]


def test_c11_c12_strict_recovery(start):
    from services.read.solar import assess

    slots = series(start, [5.44] * 3 + [5.78, 6.12, 6.2, 6.46])
    assert not assess(slots[:2]).warnings
    assert assess(slots[:3]).warnings[0]["shortfall"] == D("0.20")
    assert assess(slots[:5]).warnings[0]["progress"] == 0
    assert assess(slots[:6]).warnings[0]["progress"] == 1
    assert not assess(slots).warnings
    assert [t["state"] for t in assess(slots).history] == ["active", "resolved"]
    assert not assess(series(start, [5.441] * 3)).warnings


@pytest.mark.parametrize(
    "reason", ["night", "low_light", "outdated", "missing", "maintenance", "invalid"]
)
def test_c49_c55_interrupt(start, reason):
    from dataclasses import replace

    from services.read.solar import assess

    slots = series(start, [5.44] * 3 + [6.2] * 4)
    slots[4] = replace(slots[4], reasons=(reason,))
    pause = assess(slots[:5]).warnings[0]
    assert pause["state"] == "pending" and pause["progress"] == 0
    assert pause["last_valid_assessment_at"] == slots[3].end
    current = assess(slots[:6]).warnings[0]
    assert current["pending_since"] == slots[4].end and current["progress"] == 1
    assert not assess(slots).warnings


def test_c50_absence_and_revision(start):
    from dataclasses import replace

    from services.read.solar import assess

    slots = series(start, [5.44] * 3 + [6.2, None, 6.46])
    assert assess(slots).warnings[0]["progress"] == 1
    assert not assess([*slots[:4], replace(slots[4], actual=D("6.3")), slots[5]]).warnings
    revised = assess([*slots[:4], replace(slots[4], actual=D("5.44")), slots[5]])
    assert revised.warnings[0]["state"] == "active"
    assert revised.warnings[0]["progress"] == 1
    with pytest.raises(ValueError):
        assess([slots[0], slots[0]])


def test_c57_rank(start):
    from services.read.solar import assess, ranked

    results = {
        s: assess(series(start, [n] * k))
        for s, n, k in [("S01", 5.44, 4), ("S02", 5.44, 5), ("S03", 5.43999, 3)]
    }
    assert [row["site"] for row in ranked(results)] == ["S03", "S02", "S01"]


def test_unresolved_delivery_cannot_create_a_weather_pause(start):
    from dataclasses import replace

    from services.read.solar import assess

    rows = series(start, [5.44] * 3 + [6.2, None])
    for status in ("delayed", "processing", "awaiting"):
        result = assess([*rows[:-1], replace(rows[-1], reasons=(status,))])
        assert result.warnings[0]["state"] == "active"
        assert result.warnings[0]["progress"] == 1
