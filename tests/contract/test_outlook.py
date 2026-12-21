from datetime import date, timedelta

import pytest

from clients.chat.questions import question
from clients.mcp.tools import invoke
from services.read.grants import Grants, Session
from services.read.outlook import Outlook
from services.read.query import Reader
from services.read.requests import Delegations, dispatch
from services.summary.freeze import Archive, clock
from services.summary.publish import Cache
from simulator.outlook import issue


def test_c74_cutoff_and_c83_delegation(dbt_hour):
    target = date(2026, 6, 18)
    cut = clock(target)
    at = cut - timedelta(seconds=1)
    archive = Archive(dbt_hour)
    issue(archive, target, "W01", 1, [12] * 24)
    grants = Grants(lambda: at)
    actions = ["portfolio_outlook", "forecast_accuracy"]
    grants.replace("manager", {k: ["W01"] for k in actions})
    user = Session("manager", True, cut + timedelta(hours=1))
    reader = Reader(grants, None, Cache(), lambda row: None, outlook=Outlook(archive))
    auth = Delegations(grants.clock)

    def read(**kw):
        return reader.query(user, actions[0], **kw)

    before = read()
    assert before["value"]["status"] == "Awaiting cutoff"
    assert before["next_change"] == cut
    at = cut
    assert read(known_version=before["version"])["value"]["status"] == "Delayed"
    archive.capture(target, at)
    at += timedelta(minutes=4)
    archive.freeze(target, at)
    v = read()
    assert v["value"]["mwh"] == 480
    assert read(known_version=v["version"])["unchanged"]
    for action, phrase in zip(actions, ["tomorrow forecast", "forecast accuracy"], strict=True):
        token = auth.issue(user, "chat", action, ["W01"])
        mcp = auth.issue(user, "mcp", action, ["W01"])
        expected = dispatch(reader, user, {"query": action})["value"]
        assert question(reader, auth, token, phrase)["value"] == expected
        assert invoke(reader, auth, mcp, action, {})["value"] == expected
        assert "S01" not in str(expected)
        with pytest.raises(PermissionError):
            invoke(reader, auth, mcp, action, {"sites": ["S01"]})
    for bad in [
        {"sites": ["S01"]},
        {"kind": "tomorrow"},
        {"case": "invalid"},
        {"target": "2026-12-01"},
        {"sql": "read"},
    ]:
        with pytest.raises((ValueError, PermissionError)):
            read(**bad)
    grants.replace("manager", {})
    with pytest.raises(PermissionError):
        read(known_version=v["version"])


def test_forecast_does_not_reuse_unknown_sources_or_changed_scope(dbt_hour):
    target = date(2026, 6, 18)
    cut = clock(target)
    at = cut + timedelta(seconds=30)
    archive = Archive(dbt_hour)
    a = issue(archive, target, "W01", 1, [12] * 24)
    issue(archive, target, "W01", 2, [None] + [6] * 23)
    archive.freeze(target, cut)
    grants = Grants(lambda: at)
    grants.replace("manager", {"portfolio_outlook": ["W01"]})
    user = Session("manager", True, cut + timedelta(hours=1))
    reader = Reader(grants, None, Cache(), lambda row: None, outlook=Outlook(archive))

    def latest(**fields):
        return reader.query(user, "portfolio_outlook", kind="latest", **fields)

    first = latest()
    assert first["value"]["mwh"] == 480
    assert first["next_change"] <= cut + timedelta(minutes=1)
    at = cut + timedelta(minutes=1)
    current = latest(known_version=first["version"])
    assert current["value"]["status"] == "Partial" and current["value"]["eligible"] == 23
    assert current["value"]["hours"][0]["mwh"] is None
    archived = reader.query(user, "portfolio_outlook")
    assert archived["value"]["mwh"] == 480
    archive.notices.set(archive.frozen[target]["W01"]["rows"][0]["source"], "disputed", "check A")
    stale = reader.query(user, "portfolio_outlook", known_version=archived["version"])
    assert stale["value"]["warning"] and stale["value"]["mwh"] == 480
    assert not latest()["value"]["warning"]
    assert a.id != current["value"]["runs"]["W01"]["id"]
    archive.origin.available = False
    with pytest.raises(ConnectionError):
        latest()
    assert reader.query(user, "portfolio_outlook")["value"]["mwh"] == 480


def test_six_actions_keep_their_delegated_scopes(dbt_hour):
    from services.read.pilot import Pilot
    from services.read.requests import ACTIONS
    from simulator.portfolio import END
    from simulator.wind import forecasts

    at = END
    grants = Grants(lambda: at)
    account = Session("manager", True, at + timedelta(minutes=1))
    commands = {
        "generation_energy": "energy today",
        "generation_overview": "current generation",
        "solar_investigations": "solar investigations",
        "wind_windows": "wind windows W01",
        "portfolio_outlook": "tomorrow forecast",
        "forecast_accuracy": "forecast accuracy",
    }
    assert set(commands) == ACTIONS
    allowed = {q: ["W01"] if q == "wind_windows" else ["S01"] for q in commands}
    grants.replace(account.subject, allowed)
    authority = Delegations(grants.clock)
    log = []
    pilot = Pilot(
        dbt_hour, grants, log.append, wind=forecasts(dbt_hour), outlook=Outlook(Archive(dbt_hour))
    )
    try:
        reader = pilot.reader
        for action, phrase in commands.items():
            sites = allowed[action]
            chat = authority.issue(account, "chat", action, sites)
            mcp = authority.issue(account, "mcp", action, sites)
            request = {"query": action, "sites": sites}
            expected = dispatch(reader, account, request, path="cache")["value"]
            assert question(reader, authority, chat, phrase)["value"] == expected
            assert invoke(reader, authority, mcp, action, {})["value"] == expected
            with pytest.raises(PermissionError):
                invoke(reader, authority, chat, action, {})
            with pytest.raises(PermissionError):
                invoke(reader, authority, mcp, action, {"sites": ["W02"]})
            grants.replace(account.subject, {k: v for k, v in allowed.items() if k != action})
            with pytest.raises(PermissionError):
                invoke(reader, authority, mcp, action, {})
            grants.replace(account.subject, allowed)
    finally:
        pilot.close()
