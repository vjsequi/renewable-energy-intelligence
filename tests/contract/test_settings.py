from datetime import timedelta

import pytest


def test_st04_review_and_rollback(start, evidence, broken_writer):
    from services.config.publish import Publisher

    p = Publisher(evidence.append)
    change = {
        "parent": None,
        "scope": "S01",
        "since": start,
        "until": None,
        "author": "author",
        "reviewer": "peer",
        "reason": "C43",
        "impact": "6.8 to 6.4 MW",
        "settings": {"factor": "0.80"},
    }
    for bad in [
        {"reviewer": "author"},
        {"reviewer": ""},
        {"impact": ""},
        {"settings": {"factor": 0}},
        {"since": start + timedelta(seconds=1)},
        {"meaning_changed": True},
        {"parent": "obsolete"},
    ]:
        with pytest.raises(ValueError):
            p.publish(**(change | bad))
    first = p.publish(**change)
    assert p.at("S01", start) == {"factor": "0.80"}
    with pytest.raises(ValueError):
        p.publish(**change)
    with pytest.raises(ValueError):
        p.publish(**(change | {"parent": first}))
    rollback = change | {
        "parent": first,
        "since": start + timedelta(minutes=5),
        "settings": {"factor": "0.85"},
    }
    p.audit = broken_writer
    with pytest.raises(OSError):
        p.publish(**rollback)
    assert p.at("S01", rollback["since"]) == change["settings"]
    p.audit = evidence.append
    assert p.publish(**rollback) != first
    assert p.at("S01", start) == change["settings"]
    assert p.at("S01", rollback["since"]) == rollback["settings"]
