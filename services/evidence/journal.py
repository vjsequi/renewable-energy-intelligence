"""Local restricted evidence port. Backups must come from the trusted recovery path."""

import calendar
import json
import sqlite3
from datetime import timedelta
from uuid import uuid4

from services.calendar import utc
from services.evidence.record import FIELDS
from services.read.versions import version


def expiry(at, kind):
    if kind == "technical":
        return at + timedelta(days=30)
    if kind != "business":
        raise ValueError("unrecognized retention class")
    year, month = divmod(at.month - 1 + 13, 12)
    year += at.year
    month += 1
    return at.replace(year=year, month=month, day=min(at.day, calendar.monthrange(year, month)[1]))


class Journal:
    def __init__(self, path, clock, *, writer, reader, expiry, release):
        if not all((writer, reader, expiry)) or len({writer, reader, expiry}) != 3:
            raise PermissionError
        if not isinstance(release, str) or not release.strip() or not release.isprintable():
            raise ValueError("missing or invalid journal release")
        self._release = release
        self.clock = clock
        self._roles = writer, reader, expiry
        self._db = sqlite3.connect(path)
        self._db.execute("pragma secure_delete=on")
        self._db.execute("""create table if not exists records(
            id text primary key, at text not null, deadline text not null, kind text not null,
            data text not null, digest text not null)""")

    def close(self):
        self._db.close()

    def now(self):
        return utc(self.clock())

    def append(self, actor, data, *, kind="technical", provider_until=None):
        if actor != self._roles[0]:
            raise PermissionError
        return self._append(data, kind=kind, provider_until=provider_until)

    def _append(self, data, *, kind="technical", provider_until=None):
        if not data.get("action") or not set(data) <= FIELDS or "at" in data:
            raise ValueError("invalid evidence")
        at = self.now()
        deadline = expiry(at, kind)
        if provider_until is not None:
            deadline = min(deadline, utc(provider_until))
        if deadline <= at:
            raise ValueError("expired evidence")
        row = (
            uuid4().hex,
            at.isoformat(timespec="microseconds"),
            deadline.isoformat(timespec="microseconds"),
            kind,
            json.dumps(data, sort_keys=True, allow_nan=False, default=str),
        )
        with self._db:
            self._db.execute(
                "insert into records values(?,?,?,?,?,?)", (*row, version("journal", row))
            )
        return row[0]

    def _checked(self, row):
        identity, at, deadline, kind, data, digest = row
        if (
            version("journal", row[:-1]) != digest
            or utc(deadline) > expiry(utc(at), kind)
            or not set(json.loads(data)) <= FIELDS
            or not identity
        ):
            raise ConnectionError("evidence reconciliation failed")
        return utc(deadline) > self.now()

    def review(self, actor):
        if actor != self._roles[1]:
            raise PermissionError
        return [
            r
            for r in self._db.execute("select * from records order by at,rowid")
            if self._checked(r)
        ]

    def expire(self, actor):
        if actor != self._roles[2]:
            raise PermissionError
        with self._db:
            return self._db.execute(
                "delete from records where deadline<=?",
                [self.now().isoformat(timespec="microseconds")],
            ).rowcount

    def restore(self, actor, rows):
        if actor != self._roles[2]:
            # Record the refusal before touching any caller-supplied backup rows.
            self._append(
                {
                    "action": "restore",
                    "attempt": uuid4().hex,
                    "subject": version("actor", actor if type(actor) is str else None),
                    "scope": "journal",
                    "policy": version("journal-roles", self._roles),
                    "release": self._release,
                    "decision": "denied",
                    "reason": "expiry_role_required",
                }
            )
            raise PermissionError
        with self._db:
            for row in rows:
                if self._checked(row):
                    self._db.execute("insert or ignore into records values(?,?,?,?,?,?)", row)
                    existing = self._db.execute(
                        "select * from records where id=?", [row[0]]
                    ).fetchone()
                    if tuple(row) != existing:
                        raise ConnectionError("conflicting record")
