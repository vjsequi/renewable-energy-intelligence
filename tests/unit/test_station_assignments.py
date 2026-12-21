from datetime import timedelta

import pytest


def test_c28_single_primary(start):
    from services.config.sites import ASSIGNMENTS, primary

    assert primary("S01", start) == "m19027"
    with pytest.raises(ValueError):
        primary("S01", start, ASSIGNMENTS * 2)
    with pytest.raises(ValueError):
        primary("other", start)
    closed = ASSIGNMENTS[0] | {"until": start.isoformat()}
    rows = [
        closed,
        ASSIGNMENTS[0] | {"since": start.isoformat(), "station": "m10099", "revision": "a2"},
    ]
    assert primary("S01", start - timedelta(minutes=1), rows) == "m19027"
    assert primary("S01", start, rows) == "m10099"
