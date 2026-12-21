"""Build the isolated warehouse inputs. All instants are UTC."""

import json
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import duckdb
from astral import Observer
from astral.sun import elevation

from services.calendar import MADRID, STEP, utc
from services.config.sites import ASSIGNMENTS, SITES, STATIONS, primary
from services.intake.accept import Intake
from services.intake.delivery import Publisher, decode, reconcile
from services.intake.identity import Bindings
from simulator.delivery import TOPIC, FixtureBroker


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
        db.execute("""create table raw.weather_items(provider varchar, external_id varchar,
          variable varchar,value decimal(16,6),unit varchar,measured timestamp,first_seen timestamp,
          revision integer,quality varchar,sample_id varchar,registration varchar)""")
        db.execute("""create table raw.run_parts(run_id varchar,source varchar,registration varchar,
              model varchar,site varchar,issued timestamp,first_seen timestamp,part int,parts int,
              submission varchar,content_id varchar,received_at timestamp,available_at timestamp,
              disputed boolean)""")
        db.execute("""create table raw.cutoff_manifests(target date primary key,
                    evaluated timestamptz, inputs json)""")
        db.execute("""create table raw.outlook_revisions(publication varchar primary key,
                    target date, kind varchar, evaluated timestamptz, created timestamptz, items json)""")
        db.execute("""create table raw.actual_revisions(site varchar, target date, revision int,
                    evidence varchar primary key, available timestamptz, digest varchar,
                    mwh decimal(25,12), slots json, unique(site,target,revision))""")
        db.execute("""create table raw.score_revisions(evidence varchar primary key,
                    group_id varchar, target date, pair json)""")
        # Each read uses its own DuckDB cursor. Bind one authorized UTC grid
        # without writing a request, grant or forecast into the shared warehouse.
        db.execute("""create view raw.wind_inputs as
          select getvariable('wind_request')::json as payload
          where getvariable('wind_request') is not null""")
        db.execute("""create table raw.releases(site varchar, revision varchar primary key,
          parent varchar, since timestamp, until_at timestamp, station varchar, factor decimal(9,6),
          opening_readings integer,shortfall_recovery_readings integer,consecutive_readings integer,
          meter_recovery_readings integer,min_expected_fraction decimal(12,9),opening_shortfall_fraction decimal(12,9),
          recovery_shortfall_fraction decimal(12,9), min_radiation_range_w_m2 decimal(16,6),
          alert_w_m2 decimal(16,6), unique(site,since))""")
        db.execute("""create table raw.transitions(site varchar, case_id varchar, detector varchar,
             effective_at timestamp, state varchar, revision varchar primary key, evidence varchar,
             identity varchar, supersedes varchar, detected_at timestamp, sequence bigint unique,
             sensor_confidence varchar, rule_version varchar, open_end timestamp)""")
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
        db.execute("""create table raw.receipt_export(subscription_name varchar, message_id varchar,
                    publish_time timestamp, data blob, attributes varchar)""")
        if scenario == "empty":
            return
        broker = FixtureBroker(lambda: now)
        audit = []
        intake = Intake(
            lambda: now,
            lambda token: (token, "test"),
            Bindings("test", actors),
            Publisher(broker, TOPIC),
            audit.append,
        )
        confirmed = set()

        def submit(site, raw):
            status, response = intake.accept("job-" + site, raw)
            if status != 202:
                raise ValueError("fixture refused")
            confirmed.add(response["attempt"])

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
                station = primary(site, end - STEP)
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
                submit(site, raw)
                if i == 0 and site == "S01":
                    broker.warehouse.append(broker.warehouse[-1])
                    now += timedelta(seconds=1)
                    submit(site, raw)
                    body["submission"] = "bad"
                    body["payload"]["power_mw"] = -1
                    submit(site, json.dumps(body).encode())
                    now = end
        db.executemany("insert into raw.receipt_export values (?,?,?,?,?)", broker.warehouse)
        exported = [row[0] for row in db.sql("select data from raw.receipt_export").fetchall()]
        for payload in exported:
            stage_generation(db, payload)
        # Observe delivery differences independently of building the warehouse input.
        return reconcile(broker.changes, exported, broker.archive, confirmed=confirmed)


def stage_generation(db, payload):
    """Decode the raw export in the isolated warehouse session."""
    r = decode(payload)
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
            p["power_mw" if r.schema == 1 else "power_kw"],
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
