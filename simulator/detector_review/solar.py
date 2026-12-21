"""Offline five-minute S01 inputs only. Expected warnings stay in the test harness."""

from datetime import date, timedelta
from decimal import Decimal as D

from services.calendar import GRACE, day_ends, utc
from services.read.maintenance import elevation_at, eligibility
from services.read.solar import Slot

# Local day of each month -> paired MW and W/m² from the interval ending 12:05.
RAMP = (400, 440, 480, 520, 560, 600)
NOON = {
    1: (("5.44", "5.44", "5.44", "6.12", "6.2", None, "6.2", "6.46"), (800,) * 8),
    4: (("5.441",) * 6, (800,) * 6),
    8: (("4.2",) * 6, RAMP),
    11: (("4.2",) * 6, (*RAMP[:-1], 599)),
    15: ((0,) * 6 + ("0.8",), (*RAMP, 100)),
    18: ((0, 0, None, None, 0, 0), RAMP),
    22: ((10,) * 6, RAMP),
    25: ((0,) * 6, (400, 440, 100, 100, 560, 600)),
}


def readings(end, angle):
    if end.hour == 12 and end.day in NOON:
        power, radiation = NOON[end.day]
        index = end.minute // 5 - 1
        if 0 <= index < len(power):
            return power[index], radiation[index]
    # Coarse synthetic daylight bands, with normal output varying within each band.
    if angle <= 0:
        return 0, 0
    if angle < 10:
        return "0.8", 100
    if angle < 20:
        return ("3.3" if end.minute % 10 else "3.4"), 400
    return ("6.7" if end.minute % 10 else "6.8"), 800


def slots():
    day = date(2026, 2, 1)
    while day < date(2026, 8, 1):
        for end in day_ends(day):
            angle = elevation_at("S01", end)
            mw, radiation = readings(end, angle)
            expected = D("0.0085") * radiation  # 10 MW × 0.85 / 1,000, always below rating
            reason = eligibility(angle, expected, D(1))
            yield Slot(
                end=utc(end),
                actual=D(mw) if mw is not None else None,
                expected=expected,
                radiation=D(radiation),
                reasons=(reason,) if reason else (),
                assessed_at=utc(end) + GRACE if mw is None else utc(end),
            )
        day += timedelta(days=1)
