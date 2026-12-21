from datetime import timedelta

import pytest

from clients.chat.questions import ask
from clients.mcp.tools import call
from services.read.grants import Grants, Session
from services.read.query import Reader
from services.summary.publish import Cache

ACTION = "solar_investigations"


def reader(clock, evidence, **kw):
    grants = Grants(clock)
    for name in ("manager", "peer"):
        grants.replace(name, {ACTION: ["S03", "S01", "S02"]})
    grants.replace("op", {ACTION: ["S01", "S02"]})
    rev = [1]
    calls = []

    def select(action, scope):
        calls.append(scope)
        return [{"site": s} for s in ("S03", "S01", "S02") if s in scope]

    return Reader(grants, select, Cache(), evidence.append, lambda sites: rev[0], **kw), calls, rev


def test_c57_c83_page_binds_caller_scope_order_and_policy(clock, start, evidence):
    service, _, rev = reader(clock, evidence)
    m, op, peer = [Session(u, True, start + timedelta(days=1)) for u in ("manager", "op", "peer")]
    first = ask(service, m, ACTION, page_size=1)
    assert first["value"] == [{"site": "S03"}] and first["total"] == 3
    token = first["next_page"]
    assert token and "S03" not in token
    options = {"page_size": 1, "page_token": token}
    second = call(service, m, ACTION, path="direct", **options)
    assert second["value"] == [{"site": "S01"}] and second["version"] == first["version"]
    assert service.query(m, ACTION, **options)["value"] == second["value"]
    assert (
        service.query(m, ACTION, page_size=1, page_token=second["next_page"])["next_page"] is None
    )
    for user, extra in [
        (op, {}),
        (peer, {}),
        (m, {"sites": ["S02"]}),
        (m, {"page_size": 2}),
        (m, {"page_token": "bogus"}),
    ]:
        with pytest.raises(PermissionError):
            service.query(user, ACTION, **(options | extra))
    mine = service.query(op, ACTION, page_size=1)
    assert mine["total"] == 2 and "S03" not in repr(mine)
    rev[0] += 1
    with pytest.raises(PermissionError):
        call(service, m, ACTION, **options)
    token = service.query(m, ACTION, page_size=1)["next_page"]
    clock.now += timedelta(minutes=10)
    with pytest.raises(PermissionError):
        ask(service, m, ACTION, page_size=1, page_token=token)
    assert "manager" not in repr(evidence)


def test_st03_st05_st07_preflight_and_envelope(clock, start, evidence):
    from services.read.requests import Admission, dispatch

    service, calls, _ = reader(clock, evidence, admission=Admission(2, 8192))
    m = Session("manager", True, start + timedelta(days=1))
    for options in (
        {"sql": "select 1"},
        {"subject": "peer"},
        {"path": "direct"},
        {"sites": "S01"},
        {"sites": []},
        {"page_size": 51},
        {"page_size": True},
        {"page_size": 0},
        {"known_version": ["wrong"]},
        {"query": "command"},
        {"sites": [{}]},
    ):
        with pytest.raises((ValueError, PermissionError)):
            dispatch(service, m, {"query": ACTION} | options)
    with pytest.raises(PermissionError):
        dispatch(
            service, Session("manager", True, m.expires, environment="other"), {"query": ACTION}
        )
    assert not calls
    assert dispatch(service, m, {"query": ACTION, "sites": ["S01"]})["value"] == [{"site": "S01"}]
    dispatch(service, m, {"query": ACTION, "sites": ["S01"]})
    with pytest.raises(ConnectionError):
        dispatch(service, m, {"query": ACTION, "sites": ["S02"]})
    assert calls == [("S01",), ("S01",)]
    clock.now += timedelta(seconds=60)
    assert dispatch(service, m, {"query": ACTION, "sites": ["S02"]})["value"][0]["site"] == "S02"
    service, calls, _ = reader(clock, evidence, admission=Admission(2, 1))
    with pytest.raises(ConnectionError):
        service.query(m, ACTION)
    assert not calls


def test_c21_missing_part_never_serves_a_partial_result(clock, start, evidence):
    service, calls, _ = reader(clock, evidence)
    m = Session("manager", True, start + timedelta(days=1))
    expected = service.query(m, ACTION)
    key = next(iter(service.cache._parts))
    del service.cache._parts[key]
    assert service.query(m, ACTION) == expected
    assert len(calls) == 2
    assert len(service.cache._parts) == 1


def test_st05_strict_question_and_delegation(clock, start, evidence):
    from services.read.requests import Delegations

    service, calls, _ = reader(clock, evidence)
    m = Session("manager", True, start + timedelta(seconds=20))
    auth = Delegations(clock)
    token = auth.issue(m, "chat", ACTION, ("S01",))
    assert auth.read(service, token, "chat", {"query": ACTION})["value"] == [{"site": "S01"}]
    with pytest.raises(PermissionError):
        auth.read(service, token, "mcp", {"query": ACTION})
    with pytest.raises(PermissionError):
        auth.read(service, token, "chat", {"query": ACTION, "sites": ["S02"]})
    service.grants.replace("manager", {ACTION: ["S02"]})
    with pytest.raises(PermissionError):
        auth.read(service, token, "chat", {"query": ACTION})
    clock.now = m.expires
    with pytest.raises(PermissionError):
        auth.read(service, token, "chat", {"query": ACTION})
    assert len(calls) == 1 and token not in repr(evidence)


def test_c21_corrupt_or_overlarge_page(start):
    cache = Cache()
    key = "scope"
    epoch = cache.reserve(key)
    expiry = start + timedelta(seconds=30)
    value = {"value": [{"n": i} for i in range(52)]}
    assert cache.publish(key, epoch, value, expiry)
    assert len(cache._parts) == 3
    cache._parts[next(iter(cache._parts))][0]["n"] = 123
    assert cache.read(key, start) is None and not cache._parts
    with pytest.raises(ConnectionError):
        cache.publish(key, cache.reserve(key), {"value": ["x" * 1048576]}, expiry)
    assert cache.read(key, start) is None


def test_conditional_page_size_is_part_of_view(clock, start, evidence):
    service, _, _ = reader(clock, evidence)
    m = Session("manager", True, start + timedelta(days=1))
    first = service.query(m, ACTION, page_size=1)
    assert service.query(m, ACTION, page_size=2, known_version=first["version"])["total"] == 3
