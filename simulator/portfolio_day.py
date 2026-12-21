"""One Madrid day, from simulated HTTPS intake through dbt to the portfolio dashboard."""

import argparse
import csv
import json
import math
import re
from datetime import UTC, datetime, timedelta
from http.server import ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import RLock, Thread

import duckdb

from analytics.fixture import stage_generation
from services.calendar import MADRID, STEP, day_ends, utc
from services.config.sites import SITES, primary
from services.intake.delivery import index_batch
from services.read.grants import Grants, Session
from services.read.maintenance import elevation_at
from services.read.solar import assess
from services.read.warehouse import records, to_slot
from simulator import site_replay
from simulator.live import LocalHandler, build_views
from simulator.portfolio import SCOPES

START = utc(datetime(2026, 6, 18, tzinfo=MADRID))
ENDS = tuple(utc(t) for t in day_ends(START.astimezone(MADRID).date()))
SOLAR = [s for s, cfg in SITES.items() if cfg["tech"] == "solar"]


def weather_file(path):
    """Invent hourly inputs for the private generator. Include a cloud over La Mancha."""
    with path.open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(site_replay.FIELDS)
        for h in range(24):
            hour = START + timedelta(hours=h)
            source = hour.replace(year=2024).strftime("%Y-%m-%dT%H:00:00Z")
            for site in SOLAR:
                scale = 480 if site == "S02" and h == 12 else 925
                light = [
                    max(0, math.sin(math.radians(elevation_at(site, hour + i * STEP))))
                    for i in range(1, 13)
                ]
                writer.writerow([source, site, round(scale * sum(light) / 12, 3), ""])
            for i, site in enumerate(["W01", "W02", "W03"]):
                speed = 6.5 + 2 * i + 3 * math.sin(math.pi * (h + 2 * i) / 12)
                writer.writerow([source, site, "", round(speed, 3)])


def faults_at(end):
    time = end.astimezone(MADRID).strftime("%H:%M")
    if "10:00" <= time <= "10:40":
        return {"S01": "shortfall"}
    if "11:50" <= time <= "12:20":
        return {"S02": "frozen"}
    if "15:10" <= time <= "15:50":
        return {"S03": "shortfall"}
    return {}


def station_sample(site, end, angle):
    """Separate synthetic station channel. Never inspect sender drivers or faults."""
    local = end.astimezone(MADRID)
    if site == "S03" and "15:30" <= local.strftime("%H:%M") < "16:00":
        return None
    scale = {"S01": 940, "S02": 910, "S03": 950}[site]
    if site == "S02" and (local - STEP).hour == 12:
        scale = 490
    return round(scale * max(0, math.sin(math.radians(angle))), 2)


def map_weather(site, end):
    """Illustrative site weather only. Never read private drivers or write station evidence."""
    local = (end - STEP).astimezone(MADRID)
    hour = local.hour + local.minute / 60
    phase = math.pi * hour / 12
    if site in SOLAR:
        offset = {"S01": 0.3, "S02": 1.7, "S03": 2.5}[site]
        cover = 13 + 8 * math.sin(phase * 2 + offset) + 4 * math.cos(phase * 5 + offset)
        if site == "S02" and local.hour == 12:
            cover += 62
        return {"cloud_pct": round(cover)}

    # A separate, smooth wind profile follows the same regional daily cycle.
    base, shift, bearing = {"W01": (6.5, 0, 115), "W02": (8.5, 2, 145), "W03": (10.5, 4, 275)}[site]
    speed = base + 3 * math.sin(phase + math.pi * shift / 12) + 0.3 * math.cos(5 * phase + shift)
    toward = bearing + 24 * math.sin(2 * phase + shift) + 9 * math.cos(3 * phase)
    return {"wind_ms": round(speed, 1), "toward_deg": round(toward) % 360}


def stage(db, end, batch):
    """Accept only a complete lab tick. The warehouse retains distinct retry receipts."""
    receipts = index_batch(batch)
    if {r.producer for r in receipts.values()} != SITES.keys() or any(
        r.kind != "generation" or utc(json.loads(r.body)["payload"]["end"]) != end
        for r in receipts.values()
    ):
        raise ValueError("incomplete or misaligned site batch")
    db.begin()
    try:
        for message in batch:
            stage_generation(db, message)
        for site, cfg in SITES.items():
            angle = elevation_at(site, end)
            db.execute(
                "insert into raw.expected values (?,?,?,?,?,?,?,?,false,?,false,false)",
                [
                    site,
                    end,
                    end - STEP,
                    (end - STEP).astimezone(MADRID).date(),
                    cfg["rating_mw"],
                    cfg["performance_factor"],
                    cfg["tech"],
                    angle,
                    end,
                ],
            )
            if site in SOLAR and (value := station_sample(site, end, angle)) is not None:
                db.execute(
                    "insert into raw.observations values (?,?,?,?,?,?,1)",
                    [
                        primary(site, end - STEP),
                        end,
                        end,
                        value,
                        "original-valid",
                        site + "/" + end.isoformat(),
                    ],
                )
        db.commit()
    except Exception:
        db.rollback()
        raise


def timeline(db, offset=0):
    """Assess each prefix only. Future recovery must never rewrite an earlier frame."""
    rows = records(db, SOLAR)
    slots = {site: [to_slot(x) for x in rows[site]] for site in SOLAR}
    power = db.sql("""select slot_end, site, power_mw,
        sum(power_mw) over(partition by site,local_day order by slot_end) as running
        from fct_slots order by slot_end,site""").fetchall()
    result = []
    for i in range(offset, len(power) // len(SITES)):
        end = ENDS[i]
        sites = {}
        for at, site, mw, total in power[i * len(SITES) : (i + 1) * len(SITES)]:
            if at != end.replace(tzinfo=None) or mw is None or site in sites:
                raise ValueError("incomplete generation")
            sample = {"mw": mw, "energy": total / 12, "weather": map_weather(site, end)}
            if site in SOLAR:
                slot = slots[site][i]
                if utc(slot.end) != end:
                    raise ValueError("misaligned assessment")
                warnings = assess(slots[site][: i + 1]).warnings
                sample.update(
                    expected=None if slot.reasons else slot.expected,
                    reason=slot.reasons[0] if slot.reasons else None,
                    radiation=slot.radiation,
                    measured=rows[site][i]["measured"].replace(tzinfo=UTC)
                    if rows[site][i]["measured"]
                    else None,
                    warnings=[
                        {
                            k: w[k]
                            for k in (
                                "type",
                                "state",
                                "progress",
                                "required",
                                "confidence",
                                "radiation_range",
                                "frozen_mw",
                                "below",
                                "last_shortfall_fraction",
                                "last_valid_assessment_at",
                                "pending_since",
                                "next_assessment_at",
                                "next_action",
                            )
                            if k in w
                        }
                        for w in warnings
                    ],
                )
            sites[site] = sample
        result.append({"at": end.astimezone(MADRID), "sites": sites})
    return result


def build(folder, *, publish=None, speed=0):
    path = folder / "weather.csv"
    weather_file(path)
    with duckdb.connect(str(build_views(folder))) as db:
        db.execute("set TimeZone='UTC'")
        frames = []

        def consume(end, batch):
            stage(db, end, batch)
            if publish is not None:
                update = timeline(db, len(frames))
                frames.extend(update)
                publish(update)

        site_replay.run(
            path,
            START,
            folder / "senders",
            speed=speed,
            lose_first_ack=True,
            faults_at=faults_at,
            on_batch=consume,
        )
        if publish is None:
            frames = timeline(db)
        if len(frames) != len(ENDS):
            raise ValueError("replay did not complete")
        return frames


class Feed:
    """One trusted synthetic role per lab. Check every data permission on each read."""

    def __init__(self, role):
        solar, wind = SCOPES[role]
        self.scope = tuple(sorted(solar + wind))
        self.frames = []
        self.failed = False
        self.lock = RLock()
        self.grants = Grants(lambda: datetime.now(UTC))
        self.session = Session(role, True, datetime.now(UTC) + timedelta(days=2))
        self.grants.replace(
            role,
            {
                "generation_overview": self.scope,
                "generation_energy": self.scope,
                "solar_investigations": solar,
            },
        )

    def check(self):
        for action in ("generation_overview", "generation_energy"):
            self.grants.scope(self.session, action, self.scope)
        if solar := set(self.scope).intersection(SOLAR):
            self.grants.scope(self.session, "solar_investigations", solar)
        if self.failed:
            raise ConnectionError("feed interrupted")

    def append(self, frames):
        with self.lock:
            for row in frames:
                if utc(row["at"]) != ENDS[len(self.frames)]:
                    raise ValueError("out of order replay")
                self.frames.append(
                    {"at": row["at"], "sites": {s: row["sites"][s] for s in self.scope}}
                )

    def fail(self):
        with self.lock:
            self.failed = True

    def read(self, after):
        with self.lock, self.grants.lock:
            self.check()
            if not 0 <= after <= len(self.frames):
                raise ValueError("invalid cursor")
            return {"frames": self.frames[after:], "done": len(self.frames) == len(ENDS)}

    def page(self, *, live=False):
        from clients.dashboard.day import page

        with self.lock, self.grants.lock:
            self.check()
            return page(
                self.scope, None if live else self.frames, day=START.astimezone(MADRID).date()
            )


def server(feed, port):
    from clients.dashboard.playback import serialize

    class Handler(LocalHandler):
        def do_GET(self):
            if not self.same_origin():
                return self.respond(403)
            try:
                if self.path == "/":
                    return self.respond(200, feed.page(live=True).encode(), "text/html")
                match = re.fullmatch(r"/api/day\?after=(0|[1-9][0-9]{0,2})", self.path)
                if not match:
                    return self.respond(404)
                data = feed.read(int(match[1]))
            except PermissionError:
                return self.respond(403)
            except ValueError:
                return self.respond(400)
            except ConnectionError:
                return self.respond(503)
            return self.respond(200, serialize(data).encode())

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--html", type=Path, help="write the complete replay to a new file")
    mode.add_argument("--serve", action="store_true", help="follow the lab senders on loopback")
    parser.add_argument("--role", choices=SCOPES, default="portfolio")
    parser.add_argument("--port", type=int, default=8767)
    parser.add_argument(
        "--speed",
        type=float,
        default=300,
        help="sender clock multiplier for --serve, 0 to run as fast as possible",
    )
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or (args.html and args.html.exists()):
        parser.error("use an unprivileged port and a new private output path")
    if not math.isfinite(args.speed) or (args.speed != 0 and args.speed < 1):
        parser.error("speed must be 0 or at least 1")
    feed = Feed(args.role)
    with TemporaryDirectory() as work:
        if args.html:
            feed.append(build(Path(work)))
            document = feed.page()
            with args.html.open("x", encoding="utf-8") as out:
                out.write(document)
            return
        with server(feed, args.port) as http:
            thread = Thread(target=http.serve_forever)
            thread.start()
            print(f"Local simulation at http://127.0.0.1:{args.port}/ · Ctrl+C to stop", flush=True)
            try:
                build(Path(work), publish=feed.append, speed=args.speed)
                print("Day complete · Replay available until stopped", flush=True)
                thread.join()
            except KeyboardInterrupt:
                pass
            finally:
                feed.fail()
                http.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
