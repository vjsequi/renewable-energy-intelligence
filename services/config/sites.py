from pathlib import Path

import yaml

from services.calendar import utc

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    return yaml.safe_load((ROOT / "config" / (name + ".yaml")).read_text())


SITES = load("sites")
STATIONS = load("stations")
ASSIGNMENTS = load("assignments")


def primary(site, at, rows=ASSIGNMENTS):
    found = [
        r
        for r in rows
        if r["site"] == site
        and utc(r["since"]) <= utc(at)
        and (not r["until"] or utc(at) < utc(r["until"]))
    ]
    if (
        site not in SITES
        or len(found) != 1
        or found[0]["priority"] != 1
        or found[0]["station"] not in STATIONS
    ):
        raise ValueError("no unique registered primary")
    return found[0]["station"]
