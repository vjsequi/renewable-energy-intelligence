import json
import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from shutil import copyfile

import pytest


@pytest.fixture
def fixture():
    return json.loads((Path(__file__).parent / "fixtures/manifest.json").read_text())


@pytest.fixture
def start(fixture):
    return datetime.fromisoformat(fixture["base_utc"])


@pytest.fixture
def clock(start):
    class Clock:
        now = start

        def __call__(self):
            return self.now

    return Clock()


@pytest.fixture
def evidence():
    return []


@pytest.fixture
def broken_writer():
    def unavailable(*args):
        raise OSError("offline")

    return unavailable


@pytest.fixture(scope="session")
def built_hour(tmp_path_factory):
    """Build a closed warehouse template with real dbt views and synthetic rows."""
    tmp_path = tmp_path_factory.mktemp("dbt-template")

    from analytics.fixture import prepare

    path = tmp_path / "case.duckdb"
    prepare(path)
    subprocess.run(
        ["dbt", "build", "--no-partial-parse", "--quiet"],
        cwd="analytics",
        env=dict(
            os.environ,
            REI_DB=str(path),
            DBT_PROFILES_DIR=str(Path("analytics").resolve()),
            DBT_SEND_ANONYMOUS_USAGE_STATS="false",
            DBT_TARGET_PATH=str(tmp_path / "build"),
            DBT_LOG_PATH=str(tmp_path / "logs"),
        ),
        check=True,
    )
    return path


@pytest.fixture
def dbt_hour(tmp_path, built_hour):
    """Use a private copy so fixtures never share a mutable database."""
    import duckdb

    path = copyfile(built_hour, tmp_path / "case.duckdb")
    with duckdb.connect(str(path)) as db:
        db.execute("set TimeZone='UTC'")
        yield db


@pytest.fixture
def planner(dbt_hour, clock, evidence):
    from collectors.provenance import Origin
    from services.evidence.integrity import Notices
    from services.read.grants import Grants, Session
    from services.read.pilot import Pilot
    from services.read.windows import WindBook

    class Exercise:
        def advance(self, **steps):
            clock.now += timedelta(**steps)

        def query(self, **opts):
            return self.reader.query(self.user, "wind_windows", sites=["W01"], **opts)

        def read(self, **opts):
            return self.query(page_size=50, **opts)["value"]

        def add(
            self,
            name,
            gusts,
            *,
            changes=None,
            revision=1,
            inferred=False,
            seen=None,
            issued=None,
            last=None,
        ):
            from collectors.forecasts import Assembly

            run = Assembly(
                name,
                self.origin,
                "model",
                "W01",
                seen or clock.now,
                None if inferred else (issued or clock.now),
                2 if last else 1,
                revision=revision,
            )
            first = clock.now.replace(minute=0)
            rows = [
                {
                    "start": (first + timedelta(hours=i)).isoformat(),
                    "site": "W01",
                    "wind10": 7,
                    "gust": g,
                    "rain": 0.2,
                }
                | (changes or {}).get(i, {})
                for i, g in enumerate(gusts)
            ]

            def part(n, values, at):
                proof = self.origin.attest(
                    ["https://fixture.invalid/run"],
                    verified=True,
                    body=json.dumps(values).encode(),
                    at=at,
                )
                run.add(n, name + str(n), values, proof)

            if last:
                part(1, rows[:1], seen)
                part(1, rows[:1], seen)
                part(2, rows[1:], last)
            else:
                part(1, rows, clock.now)
            self.book.publish(run)
            return run

        def dispute(self, name, i, variable):
            key = self.book.input_key("W01", name, clock.now + timedelta(hours=i), variable)
            return self.notices.set(key, "disputed", "test evidence")

    p = Exercise()
    clock.now = clock.now.replace(minute=0)
    p.clock = clock
    p.grants = Grants(clock)
    p.grants.replace("planner", {"wind_windows": ["W01", "S01"]})
    p.user = Session("planner", True, clock.now + timedelta(days=2))
    p.origin = Origin("fixture", "fixture.invalid", "r1")
    p.notices = Notices(evidence.append)
    p.book = WindBook(dbt_hour, p.origin, "model", notices=p.notices)
    pilot = Pilot(dbt_hour, p.grants, evidence.append, wind=p.book)
    p.reader = pilot.reader
    try:
        yield p
    finally:
        pilot.close()
