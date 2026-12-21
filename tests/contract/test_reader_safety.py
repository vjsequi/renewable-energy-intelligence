from datetime import timedelta

import pytest


def test_c20_clarify_and_deny(start, clock, evidence):
    from clients.chat.questions import question
    from clients.mcp.tools import invoke
    from services.read.grants import Grants, Session
    from services.read.query import Reader
    from services.read.requests import Delegations
    from services.summary.publish import Cache

    auth = Delegations(clock)
    user = Session("me", True, start + timedelta(days=1))
    g = Grants(clock)
    g.replace("me", {"generation_overview": {"S01"}})
    reader = Reader(g, lambda a, s: list(s), Cache(), evidence.append)
    chat = auth.issue(user, "chat", "generation_overview", ["S01"])
    mcp = auth.issue(user, "mcp", "generation_overview", ["S01"])
    assert "clarify" in question(reader, auth, chat, "generation")
    assert question(reader, auth, chat, "current generation") == invoke(
        reader, auth, mcp, "generation_overview", {}
    )
    for text in ("write order", "grant access", "start turbine", "run sql SECRET"):
        with pytest.raises(PermissionError):
            question(reader, auth, chat, text)
    with pytest.raises(PermissionError):
        invoke(reader, auth, mcp, "update_plant", {})
    assert "SECRET" not in repr(evidence)


def test_wrong_admin_environment_is_denied(start, clock, evidence):
    from services.admin.grants import change
    from services.read.grants import Grants, Session

    g = Grants(clock)
    user = Session("admin", True, start + timedelta(minutes=1), environment="dev")
    with pytest.raises(PermissionError):
        change(
            g,
            admin=user,
            subject="op",
            actions={"generation_overview": {"S01"}},
            reason="duty",
            version=0,
            reviewer="other",
            fresh_mfa=True,
            owners={"admin"},
            audit=evidence.append,
        )
    assert g.version == 0
