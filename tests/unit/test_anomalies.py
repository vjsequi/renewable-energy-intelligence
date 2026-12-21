from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D

import pytest


def make(start, mw, values=(400, 440, 480, 520, 560, 600)):
    from services.read.solar import Slot

    return [
        Slot(
            end=start + i * timedelta(minutes=5),
            actual=D(str(mw)),
            radiation=D(r),
            expected=D("0.0085") * r,
        )
        for i, r in enumerate(values)
    ]


@pytest.mark.parametrize("value,confidence", [(0, "lower"), (10, "lower"), (4.2, "standard")])
def test_c36_c39_exact_window(start, value, confidence):
    from services.read.solar import Rules, assess

    slots = make(start, value)

    def meters(xs, rules=None):
        return [r for r in assess(xs, rules or Rules()).warnings if r["type"] == "frozen"]

    assert not meters(slots[:5])
    assert meters(slots)[0]["confidence"] == confidence
    assert not meters(slots, Rules(meter_range=D(201)))
    assert not meters(slots, Rules(meter_n=7))
    assert not meters(slots[:5] + [replace(slots[5], radiation=D(599))])
    assert not meters(slots[:5] + [replace(slots[5], actual=D(str(value)) + D(".0001"))])
    assert not meters(slots[:3] + [replace(s, assignment="next") for s in slots[3:]])
    assert not meters(
        slots + [replace(slots[-1], end=slots[-1].end + timedelta(minutes=5), actual=D(2))]
    )


def test_c38_c64_both(start):
    from services.read.solar import Rules, assess

    slots = make(start, 2.4)
    rules = Rules(recover_n=3, meter_recover_n=2, recover_below=D("0.08"))
    assert [r["type"] for r in assess(slots, rules).warnings] == ["shortfall", "frozen"]
    extra = make(start + timedelta(minutes=30), 6.46, [800, 800])
    extra[1] = replace(extra[1], actual=D("6.256"))
    assert [r["progress"] for r in assess(slots + extra[:1], rules).warnings] == [1, 1]
    result = assess(slots + extra, rules)
    assert len(result.warnings) == 1 and result.warnings[0]["progress"] == 0
    assert not assess(slots + extra).warnings


def test_c40_c46_invalid_settings():
    from services.read.solar import Rules

    for kw in [
        {"meter_n": 1},
        {"open_n": 0},
        {"recover_n": 1.5},
        {"meter_range": 0},
        {"recover_below": D(".2")},
    ]:
        with pytest.raises(ValueError):
            Rules(**kw)
