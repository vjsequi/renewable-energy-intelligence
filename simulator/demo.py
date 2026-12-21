"""Run one private, offline synthetic demonstration. No network or provider inputs."""

import argparse
import json
import os
import subprocess
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from analytics.fixture import prepare
from clients.chat.questions import ask
from clients.mcp.tools import call
from services.config.sites import ROOT, SITES
from services.evidence.record import Ledger
from services.read.grants import Grants, Session
from services.read.query import Reader
from services.read.versions import version
from services.read.warehouse import evaluate, portfolio, records, select
from services.summary.publish import Cache

__all__ = ["portfolio", "rebuild"]


def rebuild(conn):
    """Only the model writer appends transitions. A reader never calls this path."""
    conn.execute("set TimeZone='UTC'")
    existing = set(conn.sql("select distinct site,revision from raw.transitions").fetchall())
    batch = []
    for site, rows in records(conn, list(SITES)).items():
        revision = version(site, rows)
        if (site, revision) in existing:
            continue
        for change in evaluate(rows).history:
            batch.append(
                [
                    site,
                    site + "/" + change["case_id"],
                    change["type"],
                    change["at"],
                    change["state"],
                    revision,
                    json.dumps(change, default=str),
                ]
            )
    if batch:
        conn.begin()
        try:
            conn.executemany("insert into raw.transitions values (?,?,?,?,?,?,?)", batch)
            conn.commit()
        except Exception:
            conn.rollback()
            raise


def demonstrate(db, role):
    now = datetime(2026, 12, 19, 10, tzinfo=UTC)

    def clock():
        return now

    grants = Grants(clock)
    scope = ["S01"] if role == "operator" else list(SITES)
    grants.replace(
        role,
        {
            name: scope
            for name in ("generation_overview", "generation_energy", "solar_investigations")
        },
    )
    user = Session(role, True, now + timedelta(hours=1))
    audit = Ledger(clock)
    reader = Reader(grants, lambda action, sites: select(db, action, sites), Cache(), audit.append)
    op = "solar_investigations"
    dashboard = reader.query(user, op, path="direct")
    if ask(reader, user, op) != dashboard or call(reader, user, op) != dashboard:
        raise RuntimeError("channel mismatch")
    return dashboard | {
        "overview": reader.query(user, "generation_overview")["value"],
        "energy": reader.query(user, "generation_energy")["value"],
        "scope": scope,
        "simulation": True,
    }


def encode(x):
    if isinstance(x, Decimal):
        return format(x.normalize(), "f")
    return x.isoformat()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", choices=["manager", "operator"], default="manager")
    parser.add_argument(
        "--html", type=Path, help="write an offline simulation snapshot to a new file"
    )
    args = parser.parse_args()
    with TemporaryDirectory() as work:
        path = Path(work) / "pilot.duckdb"
        prepare(path, scenario="solar")
        env = dict(
            os.environ,
            REI_DB=str(path),
            DBT_PROFILES_DIR=str(ROOT / "analytics"),
            DBT_SEND_ANONYMOUS_USAGE_STATS="false",
            DBT_TARGET_PATH=work + "/build",
            DBT_LOG_PATH=work + "/logs",
        )
        subprocess.run(
            ["dbt", "build", "--target", "offline", "--quiet"],
            cwd=ROOT / "analytics",
            env=env,
            check=True,
        )
        with duckdb.connect(str(path)) as writer:
            rebuild(writer)
        with duckdb.connect(str(path), read_only=True) as db:
            result = demonstrate(db, args.role)
        if args.html:
            from clients.dashboard.render import snapshot

            with args.html.open("x", encoding="utf-8") as output:
                output.write(snapshot(result))
        print(json.dumps(result, default=encode, indent=2))


if __name__ == "__main__":
    main()
