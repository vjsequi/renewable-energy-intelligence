"""Stage 5. Exercise the service as each authorized client, including disclosure races."""

from datetime import timedelta

import pytest

from clients.chat.questions import ask, question
from clients.mcp.tools import call, invoke
from services.read.grants import Grants, Session
from services.read.query import Reader
from services.read.requests import Delegations, dispatch
from services.summary.publish import Cache

ACTION = "generation_overview"


@pytest.mark.parametrize("path", ["direct", "cache"])
def test_mixed_scope_revalidation(dbt_hour, clock, evidence, path):
    from services.read.pilot import Pilot
    from simulator.wind import forecasts

    clock.now += timedelta(minutes=55)
    grants = Grants(clock)
    user = Session("mixed", True, clock() + timedelta(minutes=2))
    policy = {ACTION: ["S01", "W01"], "solar_investigations": ["S01"], "wind_windows": ["W01"]}
    grants.replace(user.subject, policy)
    authority = Delegations(clock)
    pilot = Pilot(dbt_hour, grants, evidence.append, wind=forecasts(dbt_hour))
    try:
        reader = pilot.reader
        expected = dispatch(reader, user, {"query": ACTION}, path=path)
        assert [r["site"] for r in expected["value"]["sites"]] == ["S01", "W01"]
        assert expected["value"]["expected"] == 2
        for client in (ask, call):
            assert client(reader, user, ACTION, path=path) == expected
        chat = authority.issue(user, "chat", ACTION, policy[ACTION])
        mcp = authority.issue(user, "mcp", ACTION, policy[ACTION])
        assert question(reader, authority, chat, "current generation") == expected
        assert "clarify" in question(reader, authority, chat, "power")
        assert invoke(reader, authority, mcp, ACTION, {}) == expected
        assert reader.query(user, "wind_windows", path=path)["value"]["windows"]
        assert reader.query(user, "solar_investigations", path=path)["value"] is not None
        for action, args in [
            ("forecast_accuracy", {}),
            ("wind_windows", {"sites": ["W02"]}),
            ("grant", {}),
            ("solar_investigations", {"sites": ["S02"], "evidence": "old"}),
        ]:
            with pytest.raises(PermissionError):
                reader.query(user, action, path=path, **args)
        with pytest.raises(PermissionError):
            invoke(reader, authority, mcp, "change_grant", {})
        page = reader.query(user, ACTION, path=path, page_size=1)
        grants.replace(user.subject, {ACTION: ["S01"]})
        for client in (ask, call):
            with pytest.raises(PermissionError):
                client(reader, user, ACTION, path=path, page_size=1, page_token=page["next_page"])
        for read in (
            lambda: question(reader, authority, chat, "current generation"),
            lambda: invoke(reader, authority, mcp, ACTION, {}),
        ):
            with pytest.raises(PermissionError):
                read()
        fresh = reader.query(user, ACTION, path=path, known_version=expected["version"])
        assert fresh["value"]["expected"] == 1 and "W01" not in repr(fresh)
        grants.available = False
        with pytest.raises(ConnectionError):
            reader.query(user, ACTION, path=path, known_version=fresh["version"])
        grants.available = True
        clock.now = user.expires
        with pytest.raises(PermissionError):
            reader.query(user, ACTION, path=path)
        assert "current generation" not in repr(evidence)
    finally:
        pilot.close()


@pytest.mark.parametrize("client", ["dashboard", "chat", "mcp"])
@pytest.mark.parametrize("path", ["direct", "cache"])
def test_c83_revoke_during_disclosure(clock, client, path):
    grants = Grants(clock)
    user = Session("operator", True, clock() + timedelta(minutes=1))
    manager = Session("manager", True, user.expires)
    mw = {"S01": 6, "S02": 7, "S03": 5, "W01": 8, "W02": 10, "W03": 11.5}
    grants.replace(manager.subject, {ACTION: list(mw)})
    grants.replace(user.subject, {ACTION: ["S01", "S02"]})

    def select(action, scope):
        return {"mw": sum(mw[s] for s in scope), "expected": len(scope), "sites": list(scope)}

    def audit(row):
        if revoke and row["action"] == ACTION:
            grants.replace(user.subject, {ACTION: ["S01"]})

    reader = Reader(grants, select, Cache(), audit)

    def read(who=user, **fields):
        if client == "dashboard":
            return dispatch(reader, who, {"query": ACTION, **fields}, path=path)
        return (ask if client == "chat" else call)(reader, who, ACTION, path=path, **fields)

    revoke = False
    wide = read(manager, page_size=1)
    assert wide["value"]["mw"] == 47.5 and wide["total"] == 6
    with pytest.raises(PermissionError):
        read(page_token=wide["next_page"], page_size=1)
    first = read(page_size=1)
    assert first["value"]["mw"] == 13 and first["total"] == 2
    revoke = True
    with pytest.raises(PermissionError):
        read(known_version=first["version"], page_size=1)
    revoke = False
    with pytest.raises(PermissionError):
        read(page_token=first["next_page"], page_size=1)
    with pytest.raises(PermissionError):
        read(sites=["S02"])
    fresh = read(known_version=first["version"], page_size=1)
    assert fresh["value"] == {"mw": 6, "expected": 1, "sites": ["S01"]}
    grants.available = False
    with pytest.raises(ConnectionError):
        read(known_version=fresh["version"], page_size=1)


def test_c79_deny_if_evidence_fails_and_no_page_on_expiry(clock):
    grants = Grants(clock)
    user = Session("user", True, clock() + timedelta(seconds=5))
    grants.replace(user.subject, {ACTION: ["S01", "W01"]})

    def audit(row):
        if offline:
            raise ConnectionError

    offline = False
    reader = Reader(grants, lambda action, scope: {"sites": list(scope)}, Cache(), audit)
    first = reader.query(user, ACTION, page_size=1)
    offline = True
    with pytest.raises(ConnectionError):
        reader.query(user, ACTION, page_size=1, known_version=first["version"])
    offline = False
    clock.now = user.expires
    with pytest.raises(PermissionError):
        reader.query(user, ACTION, page_size=1, page_token=first["next_page"])
