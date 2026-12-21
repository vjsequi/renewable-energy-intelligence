from datetime import timedelta

import pytest


def test_st09_integrity_hold_and_expiry(start, clock):
    from services.evidence.integrity import Notices
    from services.evidence.record import Ledger

    book = Ledger(clock)
    flags = Notices(book.append)
    assert flags.version({"s"}) == ()
    n = flags.set("s", "disputed", "report")
    assert flags.version({"s"}) == (n,)
    assert flags.version({"w"}) == ()
    with pytest.raises(PermissionError):
        flags.set("s", "cleared", None, n)
    flags.set("s", "cleared", "review", n)
    assert flags.version({"s"}) != (n,)
    with pytest.raises(ValueError):
        book.append({"chat": "sensitive"})
    clock.now += timedelta(days=31)
    assert not book.recent()


def test_st05_fail_closed_on_audit_loss(start, clock, broken_writer):
    from services.read.grants import Grants, Session
    from services.read.query import Reader
    from services.summary.publish import Cache

    g = Grants(clock)
    g.replace("u", {"solar_investigations": {"S01"}})
    r = Reader(g, lambda *_: [], Cache(), broken_writer)
    with pytest.raises(OSError):
        r.query(Session("u", True, start + timedelta(minutes=1)), "solar_investigations")


def test_st03_admin_review(start, clock, evidence):
    from services.admin.grants import change
    from services.read.grants import Grants, Session

    g = Grants(clock)
    a = Session("editor", True, start + timedelta(minutes=1))
    args = {
        "admin": a,
        "subject": "op",
        "actions": {"generation_overview": {"S01"}},
        "reason": "duty",
        "version": 0,
        "reviewer": "peer",
        "fresh_mfa": True,
        "owners": {"editor"},
        "audit": evidence.append,
    }
    for bad in [
        {"fresh_mfa": False},
        {"reviewer": "editor"},
        {"subject": "editor"},
        {"version": 1},
    ]:
        with pytest.raises(PermissionError):
            change(g, **(args | bad))
    change(g, **args)
    assert g.version == 1


def test_disposition_changes_blocked_sites(evidence):
    from services.evidence.integrity import Notices

    n = Notices(evidence.append)
    original = n.set("S01", "disputed", "opened")
    assert n.blocked(["S01"]) and not n.blocked(["S02"])
    confirmed = n.set("S01", "confirmed", "evidence", original)
    assert n.blocked(["S01"])
    n.set("S01", "cleared", "review", confirmed)
    assert not n.blocked(["S01"])
