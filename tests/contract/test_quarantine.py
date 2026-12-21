from datetime import timedelta
from decimal import Decimal


def test_c06_c09_c35_quarantine(start):
    from services.intake.staging import Reading, winners

    good = Reading("S01", start, "a", start, 1, Decimal(0))
    later = start + timedelta(seconds=2)
    bad = [
        good._replace(submission=str(i), received=later, **kw)
        for i, kw in enumerate(
            [{"power": Decimal(-3)}, {"power": Decimal(11)}, {"site": "other"}, {"end": later}]
        )
    ]
    result = winners([good, *bad])
    assert len(result.rejections) == 4
    assert result.values["S01", start].mw == 0
    conflict = good._replace(submission="new", power=Decimal("3.5"))
    assert not winners([good, conflict]).values
    assert ("S01", start) in winners([good, conflict]).delayed
    result = winners([good, good._replace(power=Decimal(2), received=later)])
    assert result.values["S01", start].mw == 0 and result.rejections
