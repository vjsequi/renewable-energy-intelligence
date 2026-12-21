from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event

import pytest

from services.config.sites import SITES
from services.read.grants import Grants, Session
from services.read.query import Reader
from services.read.requests import Admission
from services.summary.publish import Cache


def test_c23_deadlines_are_individual():
    from tests.load.portfolio import assess

    assert assess("dashboard", [1] * 19 + [3], [60])["pass"]
    assert not assess("dashboard", [1] * 19 + [3], [1] * 99 + [60.01])["pass"]
    assert not assess("mcp", [3.01], [1])["pass"]
    assert assess("chat", [9], [1])["pass"]
    with pytest.raises(ValueError):
        assess("chat", [], [1])


@pytest.mark.parametrize("route", ["cache", "direct"])
def test_c23_burst(route):
    from tests.load.portfolio import trial

    before = dict(SITES)
    result = trial(route, 6, 10, periods=1)
    assert result["pass"] and result["reports"] == 60
    assert all(v["reports"] == 60 for v in result["channels"].values())
    assert result["counters"]["denied"] == 1
    assert (result["counters"]["reused"] > 0) == (route == "cache")
    assert SITES == before


def test_st07_fifth_build_refused_and_quota_before_execution(clock, start, evidence):
    from datetime import timedelta

    users = Grants(clock)
    action = "generation_overview"
    sites = list(SITES)
    users.replace("operator", {action: sites})
    user = Session("operator", True, start + timedelta(minutes=5))
    barrier, release = Barrier(5), Event()
    calls = []

    def select(_, scope):
        calls.append(scope)
        barrier.wait(5)
        assert release.wait(5)
        return scope

    reader = Reader(users, select, Cache(), evidence.append, admission=Admission(requests=5))
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(reader.query, user, action, sites=[s]) for s in sites[:4]]
        try:
            barrier.wait(5)
            with pytest.raises(ConnectionError):
                reader.query(user, action, sites=[sites[4]])
            with pytest.raises(ConnectionError, match="budget"):
                reader.query(user, action, sites=[sites[5]], path="direct")
        finally:
            release.set()
        assert [f.result()["value"] for f in futures] == [(s,) for s in sites[:4]]
    assert len(calls) == 4
    assert sum(e.get("decision") == "denied" for e in evidence) == 2
