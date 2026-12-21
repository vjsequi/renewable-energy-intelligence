from datetime import timedelta

import pytest


def test_c83_scope_and_revoke(start, clock, evidence):
    from services.read.grants import Grants, Session
    from services.read.query import Reader
    from services.summary.publish import Cache

    grants = Grants(clock)
    user = Session("user", True, start + timedelta(days=1))
    grants.replace("user", {"generation_overview": {"S01", "S02"}})
    calls = []

    def select(action, sites):
        calls.append(sites)
        return sum({"S01": 6, "S02": 7}[s] for s in sites)

    reader = Reader(grants, select, Cache(), evidence.append)
    args = (user, "generation_overview")
    for route in ["direct", "cache"]:
        assert reader.query(*args, path=route)["value"] == 13
    old = reader.query(*args)
    grants.replace("user", {"generation_overview": {"S01"}})
    new = reader.query(*args, known_version=old["version"])
    assert new["value"] == 6 and new["version"] != old["version"]
    with pytest.raises(PermissionError):
        reader.query(*args, sites=["S02"])
    with pytest.raises(PermissionError):
        reader.query(user, "command")
    with pytest.raises(PermissionError):
        reader.query(None, "generation_overview")
    with pytest.raises(PermissionError):
        reader.query(Session("user", False, user.expires), args[1])
    grants.available = False
    with pytest.raises(ConnectionError):
        reader.query(*args)
    assert len(calls) == 3
    assert "user" not in repr(evidence)


def test_recheck_at_disclosure(start, clock, evidence):
    from services.read.grants import Grants, Session
    from services.read.query import Reader
    from services.summary.publish import Cache

    g = Grants(clock)
    g.replace("user", {"solar_investigations": {"S01"}})

    def read(action, sites):
        g.replace("user", {})
        return [1]

    with pytest.raises(PermissionError):
        Reader(g, read, Cache(), evidence.append).query(
            Session("user", True, start + timedelta(days=1)), "solar_investigations"
        )
