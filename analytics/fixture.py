"""Build the isolated warehouse inputs. All instants are UTC."""

import json
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import duckdb
from astral import Observer
from astral.sun import elevation

from services.calendar import MADRID, STEP, utc
from services.config.sites import ASSIGNMENTS, SITES, STATIONS
from services.intake.accept import Intake
from services.intake.identity import Bindings


def prepare(path, *, scenario="hour"):
    start = datetime(2026, 12, 19, 9, 5, tzinfo=UTC)
    with duckdb.connect(str(path)) as db:
        db.execute("set TimeZone='UTC'")
        db.execute("create schema raw")
        db.execute("""create table raw.attempts(attempt_id varchar, producer varchar, site varchar,
          submission varchar, received_at timestamp, schema_version integer, body_id varchar,
          slot_end timestamp, power decimal(24,9), authorization_id varchar)""")
        db.execute("""create table raw.expected(site varchar, slot_end timestamp, slot_start timestamp,
          local_day date, rating_mw decimal(12,5), factor decimal(9,6), technology varchar,
          sun_elevation double, maintenance boolean, assessed_at timestamp, absence_proven boolean, processing boolean)""")
        db.execute(
            "create table raw.stations(station varchar, name varchar, provider varchar, external_id varchar, latitude double, longitude double)"
        )
        db.execute(
            "create table raw.assignments(site varchar, station varchar, since timestamp, until_at timestamp, revision varchar, priority int)"
        )
        db.execute("""create table raw.observations(station varchar, measured timestamp, first_seen timestamp,
                      radiation decimal(16,6), quality varchar, sample_id varchar, revision integer)""")
        db.execute("""create table raw.transitions(site varchar, case_id varchar, detector varchar,
             effective_at timestamp, state varchar, revision varchar, evidence varchar)""")
        for code, row in STATIONS.items():
            db.execute(
                "insert into raw.stations values (?,?,?,?,?,?)",
                [
                    code,
                    row["name"],
                    row["provider"],
                    row["external_id"],
                    row["latitude"],
                    row["longitude"],
                ],
            )
        for a in ASSIGNMENTS:
            db.execute(
                "insert into raw.assignments values (?,?,?,?,?,?)",
                [
                    a["site"],
                    a["station"],
                    utc(a["since"]),
                    utc(a["until"]) if a["until"] else None,
                    a["revision"],
                    a["priority"],
                ],
            )
        actors = {"job-" + s: (s, "generation") for s in SITES}
        recorded = []
        audit = []
        intake = Intake(
            lambda: now,
            lambda token: (token, "test"),
            Bindings("test", actors),
            recorded.append,
            audit.append,
        )
        for i in range(12):
            end = start + i * STEP
            now = end
            for site, cfg in SITES.items():
                angle = elevation(Observer(*cfg["location"]), end - STEP / 2, with_refraction=False)
                db.execute(
                    "insert into raw.expected values (?,?,?,?,?,?,?,?,?,?,false,false)",
                    [
                        site,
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
                mw = 6
                radiation = 600
                if scenario == "solar" and site == "S01":
                    mw = 2.4
                    radiation = [400, 440, 480, 520, 560, 600][i % 6]
                if scenario == "solar" and site == "S02":
                    mw = 6.528
                    radiation = 800
                station = next(a["station"] for a in ASSIGNMENTS if a["site"] == site)
                db.execute(
                    "insert into raw.observations values (?,?,?,?,?,?,?)",
                    [station, end, end, radiation, "original-valid", f"{station}-{i}", 1],
                )
                body = {
                    "schema": 1,
                    "kind": "generation",
                    "submission": f"slot-{i}",
                    "payload": {
                        "scenario": "synthetic-01",
                        "end": end.isoformat(),
                        "site": site,
                        "power_mw": mw,
                    },
                }
                raw = json.dumps(body).encode()
                if intake.accept("job-" + site, raw)[0] != 202:
                    raise ValueError("fixture refused")
                if i == 0 and site == "S01":
                    recorded.append(recorded[-1])
                    now += timedelta(seconds=1)
                    intake.accept("job-" + site, raw)
                    body["submission"] = "bad"
                    body["payload"]["power_mw"] = -1
                    intake.accept("job-" + site, json.dumps(body).encode())
                    now = end
        for r in recorded:
            body = json.loads(r.body, parse_float=Decimal)
            p = body["payload"]
            db.execute(
                "insert into raw.attempts values (?,?,?,?,?,?,?,?,?,?)",
                [
                    r.id,
                    r.producer,
                    p["site"],
                    r.submission,
                    r.at,
                    body["schema"],
                    r.body_id,
                    utc(p["end"]),
                    p["power_mw"],
                    r.authorization,
                ],
            )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--scenario", choices=["hour", "solar"], default="hour")
    args = parser.parse_args()
    if args.path.exists():
        parser.error("choose a new database path")
    prepare(args.path, scenario=args.scenario)
