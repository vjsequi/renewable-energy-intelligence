import pytest

from clients.chat.questions import question
from clients.mcp.tools import invoke
from services.read.requests import Delegations, dispatch


def test_c77_single_wind_site_and_no_commands(planner):
    reader, user = planner.reader, planner.user

    def read(**fields):
        return dispatch(reader, user, {"query": "wind_windows", "sites": ["W01"]} | fields)

    report = read()
    assert report["total"] == 46 and len(report["value"]["windows"]) == 25
    body = report["value"]
    assert body["notice"] == "Simulation only. No work authorization."
    assert body["run"] is None and body["totals"] == {"Candidate": 0, "Failed": 0, "Unknown": 46}
    assert body["windows"][0]["rank"] is None and len(body["windows"][0]["gaps"]) == 9
    for bad in [
        {"sites": ["S01"]},
        {"sites": ["W02"]},
        {"sites": ["W01", "W02"]},
        {"query": "work_order"},
        {"command": "start"},
        {"at": "2026-12-15T10:00Z"},
        {"comparison_id": "not-mine"},
        {"query": "grant"},
        {"model": "other"},
    ]:
        with pytest.raises((ValueError, PermissionError)):
            read(**bad)

    auth = Delegations(planner.clock)
    chat = auth.issue(user, "chat", "wind_windows", ["W01"])
    mcp = auth.issue(user, "mcp", "wind_windows", ["W01"])
    assert question(reader, auth, chat, "wind windows")["value"] == body
    assert invoke(reader, auth, mcp, "wind_windows", {})["value"] == body
    for text in ["create work order", "start turbine", "wind windows and change grants"]:
        with pytest.raises(PermissionError):
            question(reader, auth, chat, text)
    with pytest.raises(PermissionError):
        invoke(reader, auth, mcp, "wind_windows", {"sites": ["W02"]})
    planner.grants.replace(user.subject, {"wind_windows": ["W02"]})
    for opts in (
        {"page_token": report["next_page"]},
        {"known_version": report["version"]},
        {"comparison_id": body["comparison_id"]},
    ):
        with pytest.raises(PermissionError):
            read(**opts)


def test_c15_no_backdated_pin_or_foreign_evidence(planner):
    from services.read.grants import Session

    planner.add("A", [10] * 4)
    report = planner.read()
    pin = report["comparison_id"]
    other = Session("other", True, planner.user.expires)
    planner.grants.replace("other", {"wind_windows": ["W01", "W02"]})
    for site in ("W01", "W02"):
        with pytest.raises(PermissionError):
            planner.reader.query(other, "wind_windows", sites=[site], comparison_id=pin)
    planner.advance(hours=6)
    assert not planner.read(comparison_id=pin)["expired"]
    planner.advance(microseconds=1)
    old = planner.read(comparison_id=pin)
    assert old["expired"] and old["historical"] and not any(w["current"] for w in old["windows"])
    assert planner.read()["run"] is None
    assert planner.read(comparison_id=pin, refresh=True)["comparison_id"] != pin


def test_st05a_clarifies_site_and_returns_delegated_candidate(planner):
    planner.add("A", [10, 12, 11])
    planner.grants.replace("planner", {"wind_windows": ["W01", "W02"]})
    authority = Delegations(planner.clock)

    def token(channel):
        return authority.issue(planner.user, channel, "wind_windows", ["W01", "W02"])

    chat = token("chat")
    prompt = question(planner.reader, authority, chat, "wind windows")
    assert set(prompt) == {"clarify"} and "site" in prompt["clarify"].lower()
    result = question(planner.reader, authority, chat, "wind windows W01")
    answer = invoke(planner.reader, authority, token("mcp"), "wind_windows", {"sites": ["W01"]})
    assert result["value"] == answer["value"] == planner.query(path="direct")["value"]
    assert result["value"]["windows"][0]["rank"] == 1
    assert result["value"]["notice"] == "Simulation only. No work authorization."
    with pytest.raises(PermissionError):
        question(planner.reader, authority, chat, "wind windows W03")


def test_pin_loses_elapsed_start_and_conditional_cache(planner):
    planner.add("A", [10] * 6)
    pin = planner.read()["comparison_id"]
    initial = planner.query(comparison_id=pin)
    assert planner.query(comparison_id=pin, known_version=initial["version"])["unchanged"]
    planner.advance(seconds=1)
    result = planner.query(comparison_id=pin, known_version=initial["version"])
    assert "unchanged" not in result
    old = result["value"]["windows"]
    assert old[0]["elapsed"] and not old[0]["current"] and old[1]["current"]
    assert old[0]["rank"] == 1
    with pytest.raises(PermissionError):
        planner.query(comparison_id=pin, page_token=initial["next_page"])
