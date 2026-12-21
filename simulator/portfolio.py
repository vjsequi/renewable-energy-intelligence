"""Offline solar, wind planning and combined dashboard fixtures."""

import argparse
import json
import os
import subprocess
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from analytics.fixture import prepare as warehouse
from clients.dashboard.render import snapshot
from services.calendar import STEP
from services.config.sites import ROOT, SITES, primary
from services.evidence.record import Ledger
from services.read.grants import Grants, Session
from services.read.maintenance import Schedule, Window
from services.read.pilot import Pilot
from services.read.requests import dispatch
from simulator import wind
from simulator.demo import encode

END = datetime(2026, 12, 19, 10, tzinfo=UTC)
SCOPES = {
    "operator": (["S01", "S02"], []),
    "manager": (["S01", "S02", "S03"], []),
    "portfolio": (["S01", "S02", "S03"], ["W01", "W02", "W03"]),
    "planner": ([], ["W01"]),
}


def scenario(db):
    for site, mw in [("S01", 2.4), ("S02", 12), ("S03", 3.2)]:
        db.execute(
            "update raw.attempts set power=? where site=? and power>=0 and slot_end>?",
            [mw, site, END - 6 * STEP],
        )
        for i in range(6):
            radiation = 800 if site == "S03" else 400 + i * 40
            db.execute(
                "update raw.observations set radiation=? where station=? and measured=?",
                [radiation, primary(site, END - (6 - i) * STEP), END - (5 - i) * STEP],
            )
    return Schedule(
        [Window("planned", "S03", END - timedelta(minutes=8), END + 3 * STEP, END - 10 * STEP, 1)]
    )


def prepare(db, role):
    if role not in SCOPES:
        raise ValueError("fixture role required")
    plan = scenario(db)

    def clock():
        return END

    grants = Grants(clock)
    operator = Session(role, True, END + timedelta(hours=1))
    solar, farms = SCOPES[role]
    grants.replace(
        role,
        {
            "generation_overview": solar + farms,
            "generation_energy": solar + farms,
            "solar_investigations": solar,
            "wind_windows": farms,
        },
    )
    pilot = Pilot(
        db, grants, Ledger(clock).append, plan=plan, wind=wind.forecasts(db) if farms else None
    )
    pilot.comparisons = wind.seed(pilot, operator, farms) if farms else {}
    return pilot, operator


def dashboard(pilot, user):
    def read(action, **options):
        return dispatch(pilot.reader, user, {"query": action, **options})

    generation = read("generation_overview")["value"]
    scope = [s["site"] for s in generation["sites"]]
    # Ask the same scoped reader for each technology. Energy is integrated
    # across the hour, so a last-interval power split cannot reproduce it.
    subsets = {}
    technologies = {SITES[site]["tech"] for site in scope}
    if len(technologies) > 1:
        for tech in sorted(technologies):
            sites = [s for s in scope if SITES[s]["tech"] == tech]
            subsets[tech] = {
                "overview": read("generation_overview", sites=sites)["value"],
                "energy": read("generation_energy", sites=sites)["value"],
            }
    solar = [s for s in scope if SITES[s]["tech"] == "solar"]
    result = read("solar_investigations", sites=solar) if solar else {"value": []}
    forecasts = {}
    for site, ref in pilot.comparisons.items():
        if site in scope:
            opts = {"sites": [site], "comparison_id": ref, "page_size": 50}
            forecasts[site] = (
                read("wind_windows", **opts)["value"],
                read("wind_windows", **opts, refresh=True)["value"],
            )
    return snapshot(
        result
        | {
            "overview": generation,
            "subsets": subsets,
            "energy": read("generation_energy", sites=scope)["value"],
            "scope": scope,
            "wind": forecasts,
        }
    )


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def response(pilot, user, data):
    if len(data) > 16384:
        return 413, b"{}"
    try:
        request = json.loads(data.decode("utf-8"), object_pairs_hook=unique)
        answer = dispatch(pilot.reader, user, request)
        return 200, json.dumps(answer, default=encode, allow_nan=False).encode()
    except PermissionError:
        return 403, b"{}"
    except (ValueError, TypeError, OverflowError, RecursionError):
        return 400, b"{}"
    except OSError:
        return 503, b"{}"


def serve(pilot, user, port):
    """Fixed synthetic role. Never bind this HTTP fixture to an external interface."""
    host = f"127.0.0.1:{port}"

    class Handler(BaseHTTPRequestHandler):
        timeout = 5

        def log_message(self, *args):
            pass

        def local(self):
            return (
                self.headers.get_all("Host") == [host]
                and self.headers.get("Sec-Fetch-Site", "none") in ("same-origin", "none")
                and self.headers.get_all("Origin", ["http://" + host]) == ["http://" + host]
            )

        def send(self, status, data=b"{}", kind="application/json"):
            self.send_response(status)
            for name, value in {
                "Content-Type": kind + "; charset=utf-8",
                "Cache-Control": "no-store",
                "Cross-Origin-Resource-Policy": "same-origin",
                "X-Frame-Options": "DENY",
                "X-Content-Type-Options": "nosniff",
                "Content-Length": str(len(data)),
            }.items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if not self.local():
                return self.send(403)
            if self.path != "/":
                return self.send(404)
            try:
                return self.send(200, dashboard(pilot, user).encode(), "text/html")
            except PermissionError:
                return self.send(403)
            except OSError:
                return self.send(503)

        def do_POST(self):
            if not self.local():
                return self.send(403)
            if self.path != "/v1/decisions/query":
                return self.send(404)
            if self.headers.get_content_type() != "application/json":
                return self.send(415)
            sizes = self.headers.get_all("Content-Length", [])
            if (
                "Transfer-Encoding" in self.headers
                or len(sizes) != 1
                or not sizes[0].isascii()
                or not sizes[0].isdigit()
            ):
                return self.send(400)
            if len(sizes[0]) > 5 or int(sizes[0]) > 16384:
                return self.send(413)
            return self.send(*response(pilot, user, self.rfile.read(int(sizes[0]))))

    with HTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"Local {user.subject} simulation at http://{host}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", choices=tuple(SCOPES), required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--html", type=Path)
    mode.add_argument("--serve", action="store_true")
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or (args.html and args.html.exists()):
        parser.error("use an unprivileged port and a new output file")
    with TemporaryDirectory() as work:
        path = Path(work) / "pilot.duckdb"
        warehouse(path)
        subprocess.run(
            ["dbt", "build", "--target", "offline", "--no-partial-parse", "--quiet"],
            cwd=ROOT / "analytics",
            env=dict(
                os.environ,
                REI_DB=str(path),
                DBT_PROFILES_DIR=str(ROOT / "analytics"),
                DBT_SEND_ANONYMOUS_USAGE_STATS="false",
                DBT_TARGET_PATH=work + "/build",
                DBT_LOG_PATH=work + "/logs",
            ),
            check=True,
        )
        with duckdb.connect(str(path)) as db:
            db.execute("set TimeZone='UTC'")
            pilot, user = prepare(db, args.role)
            try:
                if args.html:
                    with args.html.open("x", encoding="utf-8") as file:
                        file.write(dashboard(pilot, user))
                else:
                    serve(pilot, user, args.port)
            finally:
                pilot.close()


if __name__ == "__main__":
    main()
