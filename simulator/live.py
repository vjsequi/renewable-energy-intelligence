"""Build the authorized S01 solar exercise from synthetic events and dbt views."""

import argparse
import json
import os
import subprocess
from bisect import bisect_right
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import duckdb
from astral import Observer
from astral.sun import elevation

from analytics.fixture import prepare, stage_generation
from services.calendar import GRACE, MADRID, STEP, utc
from services.config.sites import ROOT, SITES, primary
from services.evidence.record import Ledger
from services.evidence.transitions import reconcile
from services.intake.accept import Intake
from services.intake.delivery import Publisher
from services.intake.identity import Bindings
from services.intake.monitor import Monitor
from services.read.grants import Grants, Session
from services.read.overview import overview
from services.read.query import Reader
from services.read.solar import assess
from services.read.versions import version
from services.read.warehouse import local, records, to_slot
from services.summary.deadlines import Schedule, midnight, weather_expiry
from services.summary.publish import Cache
from simulator.delivery import TOPIC, FixtureBroker

SITE = "S01"


def instant(hm):
    return utc(datetime.fromisoformat("2026-12-19T" + hm + ":00+01:00"))


@dataclass(frozen=True)
class Event:
    kind: str
    measured: datetime
    value: float


def scenario():
    """Only inputs are scripted. The detector and refresh worker derive all results."""
    # Mean MW, independent station W/m². A quiet station sends no new sample.
    for hm, mw, radiation in [
        ("09:15", 4.1, 500),
        ("09:20", 4.4, 540),
        ("09:25", 4.75, 570),
        ("09:30", 4.91, 590),
        ("09:35", 5.0, 600),
        ("09:40", 3.2, 600),
        ("09:45", 3.2, 640),
        ("09:50", 3.2, 680),
        ("09:55", 3.2, 720),
        ("10:00", 3.2, 760),
        ("10:05", 3.2, 800),
        ("10:10", 4.624, None),
        ("10:15", 6.2, None),
        ("10:20", 6.2, None),
        ("10:21", None, 800),
        ("10:25", 6.2, 800),
        ("10:30", 4.9, 800),
        ("10:35", 4.4, 800),
        ("10:40", 4.624, 800),
        ("10:45", 6.2, 800),
        ("10:50", None, 800),
        ("10:55", 6.46, 800),
    ]:
        now = instant(hm)
        if radiation is not None:
            measured = instant({"10:05": "10:02", "10:21": "10:19"}.get(hm, hm))
            yield now, Event("weather", measured, radiation)
        if mw is not None:
            yield now, Event("generation", now, mw)
    late = Event("generation", instant("10:50"), 6.3)
    yield instant("10:58"), late
    yield instant("10:58"), late


class Exercise:
    """One bounded run. Only the worker accesses the writer or advances the rules."""

    def __init__(self, db, folder):
        self.db = db
        self.folder = folder
        self.now = instant("09:15")
        self.next_slot = self.now
        self.waiting = None
        self.weather = None
        self.interruptions = []
        self.queue = Schedule()
        self.frames = []
        self.inputs = set()
        self.broker = FixtureBroker(lambda: self.now)
        self.audit = []
        self.bindings = Bindings("test", {"sender": (SITE, "generation")})

    def intake(self, window):
        return Intake(
            lambda: self.now,
            lambda token: (token, "test"),
            self.bindings,
            Publisher(self.broker, TOPIC),
            self.audit.append,
            window=window,
        )

    def advance_slot(self):
        end = self.next_slot
        cfg = SITES[SITE]
        angle = elevation(Observer(*cfg["location"]), end - STEP / 2, with_refraction=False)
        self.db.execute(
            "insert into raw.expected values (?,?,?,?,?,?,?,?,?,?,false,false)",
            [
                SITE,
                end,
                end - STEP,
                (end - STEP).astimezone(MADRID).date(),
                cfg["rating_mw"],
                cfg["performance_factor"],
                cfg["tech"],
                angle,
                False,
                end,
            ],
        )
        # Register the entire simulated lane before accepting this interval.
        monitor = Monitor.create(
            self.folder / ("slot-" + end.strftime("%Y%m%d%H%M") + ".sqlite"),
            lambda: self.now,
            end,
            {SITE: ["instance"]},
        )
        self.waiting = monitor, monitor.start("instance"), end + GRACE
        self.next_slot += STEP

    def apply(self, event):
        at = event.measured
        if event.kind == "weather":
            self.weather = at
            self.db.execute(
                "insert into raw.observations values (?,?,?,?,?,?,?)",
                [
                    primary(SITE, self.next_slot - 2 * STEP),
                    at,
                    self.now,
                    event.value,
                    "original-valid",
                    at.isoformat(),
                    1,
                ],
            )
            if self.now != self.next_slot - STEP:
                self.db.execute(
                    "update raw.expected set assessed_at=? where site=? and slot_end=?",
                    [self.now, SITE, self.next_slot - STEP],
                )
            return
        body = {
            "kind": "generation",
            "schema": 1,
            "submission": at.isoformat().replace("+", "_"),
            "payload": {
                "site": SITE,
                "end": at.isoformat(),
                "scenario": "solar-01",
                "power_mw": event.value,
            },
        }
        window = self.waiting[1] if self.waiting and self.waiting[1].end == at else None
        if self.intake(window).accept("sender", json.dumps(body).encode())[0] != 202:
            raise RuntimeError("exercise submission refused")
        if window is not None:
            self.waiting[0].observe(self.broker.changes[-1])
            self.db.execute(
                "update raw.expected set assessed_at=? where site=? and slot_end=?",
                [self.now, SITE, at],
            )
        row = self.broker.warehouse[-1]
        self.db.execute("insert into raw.receipt_export values (?,?,?,?,?)", row)
        stage_generation(self.db, row[3])

    def build(self, batch, events):
        now = self.now = batch.at
        new_slot = now == self.next_slot
        if new_slot:
            self.advance_slot()
        for event in events:
            self.apply(event)
        late = next(
            (e.measured for e in events if e.kind == "generation" and e.measured + GRACE < now),
            None,
        )
        cause = "Late report" if late else "Generation received"
        if not new_slot and events and all(e.kind == "weather" for e in events):
            cause = "Weather restored"
        if self.waiting:
            monitor, window, deadline = self.waiting
            if monitor.snapshot().accepted[SITE]:
                monitor.receive("instance", window.close())
                self.waiting = None
            elif now == deadline:
                monitor.receive("instance", window.close())
                if monitor.check_grace().states[SITE] != "Unavailable":
                    raise RuntimeError("absence not proven")
                self.db.execute(
                    "update raw.expected set assessed_at=?, absence_proven=true where site=? and slot_end=?",
                    [now, SITE, window.end],
                )
                self.waiting = None
                cause = "Report missing"
            elif new_slot:
                cause = "Report due"
        expiry = weather_expiry(self.weather)
        if now == expiry:
            self.interruptions.append((now, ("outdated",)))
            cause = "Weather expired"
        boundaries = [self.next_slot, midnight(now)]
        if self.waiting:
            boundaries.append(self.waiting[2])
        if expiry > now:
            boundaries.append(expiry)
        next_at = min(boundaries)
        frame = self.frame(cause, late)
        if not self.queue.complete(batch, next_at):
            raise RuntimeError("superseded exercise batch")
        self.frames.append(frame)

    def frame(self, cause, late):
        rows = records(self.db, [SITE])[SITE]
        current = rows[-1]
        result = assess([to_slot(row) for row in rows], interruptions=self.interruptions)
        stale = self.now >= weather_expiry(self.weather)
        for w in result.warnings:
            if w["type"] == "shortfall" and (stale or current["exclusion"]):
                w["shortfall"] = None
        energy = sum((r["power_mw"] for r in rows if r["power_mw"] is not None), Decimal(0)) / 12
        summary = overview(self.db, [SITE])
        trace = [
            {
                "end": local(r["slot_end"]),
                "mw": r["power_mw"],
                "expected": r["expected_mw"] if not r["exclusion"] else None,
            }
            for r in rows
        ]
        state = {
            "at": self.now.astimezone(MADRID),
            "cause": cause,
            "late": {"end": late, "energy_delta": energy - self.frames[-1]["energy"]}
            if late
            else None,
            "site": SITE,
            "overview": summary,
            "energy": energy,
            "weather": {
                "measured": local(current["measured"]),
                "radiation": current["radiation"],
                "status": "Outdated" if stale else "Current",
            },
            "expected": None if stale or current["exclusion"] else current["expected_mw"],
            "rating": current["rating_mw"],
            "factor": current["factor"],
            "warnings": result.warnings,
            "history": result.history,
            "trace": trace,
        }
        revision = version(
            (SITE, current["rule_version"], current["assignment"], sorted(self.inputs)), state
        )
        self.db.begin()
        try:
            reconcile(self.db, SITE, result.history, revision, self.now)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        return state | {"version": revision}

    def run(self):
        for at, group in groupby(scenario(), lambda pair: pair[0]):
            while (due := self.queue.next_due()) is not None and due < at:
                self.build(self.queue.claim(due), [])
            events = []
            for _, event in group:
                identity = version((event.kind, event.measured), event.value)
                self.queue.notify(SITE, identity, at, deadline=at)
                # Preserve actual retries for dbt while coalescing change notices.
                if identity not in self.inputs or event.kind == "generation":
                    events.append(event)
                self.inputs.add(identity)
            if batch := self.queue.claim(at):
                self.build(batch, events)
            else:
                self.now = at
                for event in events:
                    self.apply(event)
        return self.frames


def build_views(folder, *, filename="solar.duckdb"):
    """Compile the shared offline dbt views against an empty warehouse."""
    # dbt qualifies views with the file stem. Preserve the final catalog name.
    if not filename or filename != Path(filename).name or filename in (".", ".."):
        raise ValueError("expected a file name")
    path = folder / filename
    if path.exists():
        raise FileExistsError(path)
    prepare(path, scenario="empty")
    subprocess.run(
        ["dbt", "build", "--target", "offline", "--no-partial-parse", "--quiet"],
        cwd=ROOT / "analytics",
        check=True,
        env=dict(
            os.environ,
            REI_DB=str(path.resolve()),
            DBT_PROFILES_DIR=str(ROOT / "analytics"),
            DBT_TARGET_PATH=str((folder / "build").resolve()),
            DBT_LOG_PATH=str((folder / "logs").resolve()),
            DBT_SEND_ANONYMOUS_USAGE_STATS="false",
        ),
    )
    return path


def compile_replay(folder):
    path = build_views(folder)
    with duckdb.connect(str(path)) as db:
        db.execute("set TimeZone='UTC'")
        return Exercise(db, folder).run()


class Feed:
    """One synthetic operator and one server-controlled clock for every viewer."""

    action = "solar_investigations"

    def __init__(self, frames, clock):
        if not frames or any(f["site"] != SITE for f in frames):
            raise PermissionError
        self.frames = frames
        self.times = [utc(f["at"]) for f in frames]
        if self.times != sorted(set(self.times)):
            raise ValueError("invalid exercise clock")
        self.clock = clock
        self.grants = Grants(clock)
        self.grants.replace(
            "operator",
            {key: [SITE] for key in (self.action, "generation_overview", "generation_energy")},
        )
        self.user = Session("operator", True, self.times[-1] + timedelta(days=1))
        self.ledger = Ledger(clock)
        self.reader = Reader(
            self.grants, self.select, Cache(), self.ledger.append, self.revision, self.deadline
        )

    def index(self):
        index = bisect_right(self.times, utc(self.clock())) - 1
        if index < 0:
            raise ConnectionError
        return index

    def revision(self, scope):
        if scope != (SITE,):
            raise PermissionError
        for action in ("generation_overview", "generation_energy"):
            self.grants.scope(self.user, action, scope)
        return self.frames[self.index()]["version"]

    def deadline(self, scope):
        index = self.index() + 1
        return self.times[index] if index < len(self.times) else None

    def select(self, action, scope):
        if action != self.action or scope != (SITE,):
            raise PermissionError
        return deepcopy(self.frames[self.index()])

    def read(self, known=None, *, path="cache"):
        return self.reader.query(self.user, self.action, path=path, known_version=known)


class LocalHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, status, content=b"", kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.end_headers()
        self.wfile.write(content)

    def same_origin(self):
        host = f"127.0.0.1:{self.server.server_port}"
        origin = "http://" + host
        return (
            self.headers.get_all("Host") == [host]
            and self.headers.get_all("Origin", [origin]) == [origin]
            and self.headers.get_all("Sec-Fetch-Site", ["none"]) in (["none"], ["same-origin"])
        )


def serve(frames, port):
    """Loopback-only exercise. No user accounts, cloud clients or external listeners."""
    from clients.dashboard.playback import page, serialize

    origin = f"http://127.0.0.1:{port}"
    document = page(None).encode()
    started = monotonic()

    def clock():
        return min(
            utc(frames[-1]["at"]),
            instant("09:35") + timedelta(seconds=(monotonic() - started) * 60),
        )

    feed = Feed(frames, clock)

    class Handler(LocalHandler):
        def do_GET(self):
            if not self.same_origin():
                return self.respond(403)
            if self.path == "/":
                return self.respond(200, document, "text/html")
            if self.path != "/api/solar":
                return self.respond(404)
            try:
                reply = feed.read(self.headers.get("X-Known-Version"))
            except PermissionError:
                return self.respond(403)
            except (OSError, ValueError):
                return self.respond(503)
            return self.respond(200, serialize(reply).encode())

    with HTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"Local S01 simulation at {origin}/ · Press Ctrl+C to stop", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--html", type=Path, help="write a portable synthetic replay to a new file")
    mode.add_argument(
        "--serve", action="store_true", help="run the read-only local exercise at 60×"
    )
    parser.add_argument("--port", default=8765, type=int)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or (args.html and args.html.exists()):
        parser.error("use an unprivileged port and a new private output path")
    with TemporaryDirectory() as work:
        frames = compile_replay(Path(work))
    if args.html:
        from clients.dashboard.playback import page

        with args.html.open("x", encoding="utf-8") as out:
            out.write(page(frames))
    else:
        serve(frames, args.port)


if __name__ == "__main__":
    main()
