from datetime import datetime, timedelta
from decimal import Decimal

import pytest

from services.calendar import MADRID, utc


@pytest.mark.parametrize(
    "when,starts,end",
    [
        ("2026-03-29T01:00+01:00", 46, "05:00 +0200"),
        ("2026-10-25T01:00+02:00", 46, "03:00 +0100"),
        ("2026-12-19T10:10+01:00", 45, "14:00 +0100"),
    ],
)
def test_c70_elapsed_hours(when, starts, end):
    from services.read.windows import calendar

    at = utc(when)
    hours = calendar(at)
    assert len(hours) - 2 == starts
    assert at <= hours[0] < at + timedelta(hours=1)
    assert hours[0].minute == 0
    assert hours[-1] + timedelta(hours=1) <= at + timedelta(hours=48)
    assert hours[3].astimezone(MADRID).strftime("%H:%M %z") == end
    assert len(set(hours)) == len(hours)


def test_c14_c70_verified_conventions_only():
    import json

    from collectors.forecasts import Assembly
    from collectors.provenance import Origin

    at = datetime.fromisoformat("2026-12-19T10:00+01:00")
    origin = Origin("fixture", "fixture.invalid", "r1")
    run = Assembly("a", origin, "model", "W01", at, at, 1)

    def row(n, **data):
        return dict(
            start=(at + timedelta(hours=n)).isoformat(), site="W01", gust=13, rain=0.5, **data
        )

    rows = [
        row(0, wind10=8),
        row(1, wind10=7, support={"wind10": ["m/s", 10, "instant"]}),
        row(2, hub_wind=7),
        row(3, wind10=7, support={"wind10": ["knots", 10, "mean"]}),
        row(4, wind10=7, quality={"wind10": "invalid"}),
    ]
    proof = origin.attest(
        ["https://fixture.invalid/a"], verified=True, at=at, body=json.dumps(rows).encode()
    )
    run.add(1, "a-1", rows, proof)
    assert [r["wind10"] for r in run.hours.values()] == [Decimal(8), None, None, None, None]
    assert all(r["gust"] == 13 for r in run.hours.values())
    assert run.usable(at + timedelta(hours=6))
    assert not run.usable(at + timedelta(hours=6, microseconds=1))
