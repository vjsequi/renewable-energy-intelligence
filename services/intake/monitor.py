"""Isolated SQLite adapter for the two trusted delivery-monitor inputs.

One file covers one due interval. The local harness registers the complete
site/instance roster up front. It never writes raw readings, credentials or
tokens here. Caller identity on the progress port comes from the transport.
"""

import json
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

from services.calendar import GRACE, aligned, utc
from services.config.sites import SITES
from services.intake.accept import ID
from services.intake.delivery import decode
from services.intake.progress import Attempt, Closure, IntakeWindow, Progress


@dataclass(frozen=True)
class Snapshot:
    end: datetime
    states: dict[str, str]
    accepted: dict[str, frozenset[str]]
    deadlines: dict[tuple[str, str], datetime]
    reconciled: frozenset[str]


@dataclass(frozen=True)
class Visibility:
    due: datetime
    visible: datetime | None
    missed: bool


@dataclass(frozen=True)
class GraceCheck:
    at: datetime
    states: dict[str, str]


class Monitor:
    def __init__(self, path, clock):
        self.path = Path(path)
        self.clock = clock

    @classmethod
    def create(cls, path, clock, end, roster):
        end = utc(end)
        rows = [(epoch, site) for site, epochs in roster.items() for epoch in epochs]
        if (
            not aligned(end)
            or not rows
            or not set(roster) <= SITES.keys()
            or {s for _, s in rows} != set(roster)
            or len({e for e, _ in rows}) != len(rows)
            or any(not ID.fullmatch(e) for e, _ in rows)
        ):
            raise ValueError("invalid interval roster")
        instance = cls(path, clock)
        instance.path.touch(mode=0o600, exist_ok=False)
        with instance._db(write=True) as db:
            db.execute("""create table visibility(site text, submission text, channel text, visible text,
                            primary key(site, submission, channel))""")
            db.execute("create table interval_config(slot_end text not null)")
            db.execute("insert into interval_config values (?)", (end.isoformat(),))
            db.execute(
                "create table roster(epoch text primary key,site text not null,started integer default 0)"
            )
            db.executemany("insert into roster(epoch,site) values (?,?)", rows)
            db.execute("""create table closures(epoch text, through_at text, sequence integer,
                    attempts text, unique(epoch,through_at,sequence,attempts))""")
            db.execute("""create table seen(attempt text primary key, site text, received text,
                    submission text, digest text)""")
            db.execute(
                "create table grace(id integer primary key check(id=1),checked text,states text)"
            )
        return instance

    @contextmanager
    def _db(self, *, write=False):
        mode = "rw" if write else "ro"
        try:
            db = sqlite3.connect(
                self.path.absolute().as_uri() + "?mode=" + mode, uri=True, timeout=1
            )
            try:
                with db:
                    db.execute("begin immediate" if write else "begin")
                    yield db
            finally:
                db.close()
        except sqlite3.Error as exc:
            raise ConnectionError("delivery evidence unavailable") from exc

    @staticmethod
    def _end(db):
        row = db.execute("select slot_end from interval_config").fetchone()
        if not row:
            raise ConnectionError("missing interval")
        return utc(row[0])

    def start(self, epoch):
        """An instance may claim its pre-registered lane once, even across restarts."""
        with self._db(write=True) as db:
            row = db.execute(
                "update roster set started=1 where epoch=? and started=0 returning site", (epoch,)
            ).fetchone()
            if not row:
                raise PermissionError
            return IntakeWindow(epoch, row[0], self._end(db), self.clock)

    def receive(self, authenticated_epoch, closure: Closure):
        """Receive a cumulative progress message separately from the change stream."""
        if closure.epoch != authenticated_epoch:
            raise PermissionError
        with self._db(write=True) as db:
            row = db.execute(
                "select site from roster where epoch=? and started=1", (authenticated_epoch,)
            ).fetchone()
            end = self._end(db)
            through = utc(closure.through)
            if not row or through > utc(self.clock()):
                raise PermissionError
            if type(closure.last_sequence) is not int or closure.last_sequence < 0:
                raise ValueError("invalid sequence")
            entries = []
            for a in closure.attempts:
                if a.site not in (row[0], None) or utc(a.end) != end:
                    raise PermissionError
                if type(a.sequence) is not int or a.sequence < 1 or not ID.fullmatch(a.attempt_id):
                    raise ValueError("invalid attempt")
                received = utc(a.received).isoformat() if a.received is not None else None
                if a.received is not None and utc(a.received) > through:
                    raise ValueError("receipt after closure")
                if (
                    a.received is not None
                    and a.site
                    and not (a.submission and ID.fullmatch(a.submission))
                ):
                    raise ValueError("missing submission identity")
                if a.submission is not None and not (a.site and a.received):
                    raise ValueError("unconfirmed submission")
                entries.append(
                    [a.sequence, a.site, end.isoformat(), received, a.attempt_id, a.submission]
                )
            db.execute(
                "insert into closures values (?,?,?,?) on conflict do nothing",
                (
                    authenticated_epoch,
                    through.isoformat(),
                    closure.last_sequence,
                    json.dumps(entries),
                ),
            )

    def observe(self, payload):
        """Use only the independent generation change stream. Keep original receipt time."""
        r = decode(payload)
        if r.kind != "generation":
            raise ValueError("generation required")
        end = utc(json.loads(r.body)["payload"]["end"])
        digest = sha256(payload).hexdigest()
        with self._db(write=True) as db:
            if (
                end != self._end(db)
                or r.at > utc(self.clock())
                or not db.execute("select 1 from roster where site=?", (r.producer,)).fetchone()
            ):
                raise PermissionError
            old = db.execute("select digest from seen where attempt=?", (r.id,)).fetchone()
            if old:
                if old[0] != digest:
                    raise ValueError("conflicting change")
                return
            db.execute(
                "insert into seen values (?,?,?,?,?)",
                (r.id, r.producer, r.at.isoformat(), r.submission, digest),
            )

    def _read(self, db, now):
        end = self._end(db)
        roster = dict(db.execute("select epoch,site from roster"))
        groups = {}
        for epoch, site in roster.items():
            groups.setdefault(site, []).append(epoch)
        if not groups:
            raise ConnectionError("missing registration")
        progress = {site: Progress(epochs) for site, epochs in groups.items()}
        for epoch, through, last, attempts in db.execute("select * from closures order by rowid"):
            rows = [Attempt(*a) for a in json.loads(attempts)]
            progress[roster[epoch]].close(epoch, utc(through), rows, last)
        deadlines = {}
        identities = {}

        def record(attempt, site, at, submission):
            if at > now:
                raise ConnectionError("receipt ahead of monitor clock")
            identity = site, at, submission
            if identities.setdefault(attempt, identity) != identity:
                raise ConnectionError("conflicting receipt identity")
            due = at + timedelta(seconds=60)
            key = (site, submission)
            deadlines[key] = min(deadlines.get(key, due), due)

        for group in progress.values():
            for a in group.confirmed():
                record(a.attempt_id, a.site, a.received, a.submission)
        for attempt, site, received, submission in db.execute(
            "select attempt,site,received,submission from seen"
        ):
            at = utc(received)
            progress[site].observe(attempt, site, end, at)
            record(attempt, site, at, submission)
        return Snapshot(
            end,
            {site: p.status(site, end, now) for site, p in progress.items()},
            {site: p.receipts(site, end, now) for site, p in progress.items()},
            deadlines,
            frozenset(site for site, p in progress.items() if p.reconciled(end)),
        )

    def snapshot(self):
        with self._db() as db:
            return self._read(db, utc(self.clock()))

    def check_grace(self):
        """Capture the first actual check, including delayed or late checks, once."""
        with self._db(write=True) as db:
            previous = db.execute("select checked,states from grace").fetchone()
            if previous:
                return GraceCheck(utc(previous[0]), json.loads(previous[1]))
            now = utc(self.clock())
            if now < self._end(db) + GRACE:
                raise ValueError("grace period is still open")
            states = self._read(db, now).states
            db.execute("insert into grace values (1,?,?)", (now.isoformat(), json.dumps(states)))
            return GraceCheck(now, states)

    def witness(self, site, submission, channel):
        """Only the isolated probe calls this port after verifying channel output."""
        return self._visibility(site, submission, channel, record=True)

    def visibility(self, site, submission, channel):
        """Read a channel obligation without acknowledging it."""
        return self._visibility(site, submission, channel, record=False)

    def _visibility(self, site, submission, channel, *, record):
        if channel not in {"dashboard", "chat", "mcp"}:
            raise PermissionError
        with self._db(write=record) as db:
            now = utc(self.clock())
            due = self._read(db, now).deadlines.get((site, submission))
            if due is None:
                raise ValueError("unverified submission")
            key = (site, submission, channel)
            if record:
                db.execute(
                    "insert into visibility values (?,?,?,?) on conflict do nothing",
                    (*key, now.isoformat()),
                )
            row = db.execute(
                "select visible from visibility where site=? and submission=? and channel=?", key
            ).fetchone()
            visible = utc(row[0]) if row else None
            return Visibility(due, visible, (visible or now) > due)
