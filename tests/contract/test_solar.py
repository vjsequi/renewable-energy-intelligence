from datetime import timedelta

import pytest


def test_c66_adapters(clock, start, evidence):
    from clients.chat.questions import ask
    from clients.mcp.tools import call
    from services.read.grants import Grants, Session
    from services.read.query import Reader
    from services.summary.publish import Cache

    g = Grants(clock)
    g.replace("user", {"solar_investigations": {"S01"}})
    user = Session("user", True, start + timedelta(minutes=10))
    r = Reader(g, lambda a, s: list(s), Cache(), evidence.append)
    op = "solar_investigations"
    assert ask(r, user, op) == call(r, user, op) == r.query(user, op)
    for client in (ask, call):
        with pytest.raises(PermissionError):
            client(r, user, op, sites=["S02"])
        with pytest.raises(PermissionError):
            client(r, None, op)
        with pytest.raises(PermissionError):
            client(r, user, "apply_grant")
