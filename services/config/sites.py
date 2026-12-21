from pathlib import Path

import yaml

from services.calendar import aligned, utc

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


def validate_assignments(rows):
    if {r["site"] for r in rows} != SITES.keys():
        raise ValueError("incomplete site roster")
    for site, cfg in SITES.items():
        next_start = utc(cfg["since"])
        seen = set()
        for row in sorted((r for r in rows if r["site"] == site), key=lambda r: utc(r["since"])):
            start = utc(row["since"])
            stop = utc(row["until"]) if row["until"] else None
            if (
                start != next_start
                or not aligned(start)
                or not row["revision"]
                or row["revision"] in seen
                or row["priority"] != 1
                or row["station"] not in STATIONS
                or (stop and (stop <= start or not aligned(stop)))
            ):
                raise ValueError("invalid station timeline")
            seen.add(row["revision"])
            next_start = stop
        if next_start != (utc(cfg["until"]) if cfg["until"] else None):
            raise ValueError("incomplete station coverage")
    return True


validate_assignments(ASSIGNMENTS)
