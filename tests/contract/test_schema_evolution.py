from datetime import timedelta
from decimal import Decimal

import pytest


def test_c05_c32_correction_order(start):
    from services.intake.staging import Reading, winners

    a = Reading("S01", start, "a", start, 1, Decimal("4.2"))
    b = Reading("S01", start, "b", start + timedelta(seconds=1), 2, Decimal(3900))
    c = Reading("S01", start, "c", start + timedelta(seconds=3), 1, Decimal("4.2"))
    retry = a._replace(received=start + timedelta(seconds=2))
    results = winners([retry, b, a, a])
    assert results.values["S01", start].mw == Decimal("3.9") and results.duplicates == 1
    assert winners([c, retry, a, b]).values["S01", start].mw == Decimal("4.2")
    with pytest.raises(ValueError):
        winners([a._replace(schema=3)])
