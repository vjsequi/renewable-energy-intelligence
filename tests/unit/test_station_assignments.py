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


def test_c29_check_complete_timeline(start):
    from services.config.sites import ASSIGNMENTS, validate_assignments

    first = ASSIGNMENTS[0]
    later = first | {"since": start.isoformat(), "revision": "a2"}
    closed = first | {"until": start.isoformat()}
    assert validate_assignments([closed, later, *ASSIGNMENTS[1:]])
    for offset in (-5, 2, 5):
        with pytest.raises(ValueError):
            validate_assignments(
                [
                    closed,
                    later | {"since": (start + timedelta(minutes=offset)).isoformat()},
                    *ASSIGNMENTS[1:],
                ]
            )
    for defect in [{"priority": 2}, {"station": "other"}]:
        with pytest.raises(ValueError):
            validate_assignments([first | defect, *ASSIGNMENTS[1:]])
