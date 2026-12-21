"""Seeded offline generator. Only the returned envelope crosses intake."""

import json
from hashlib import sha256
from math import isfinite
from random import Random

from services.calendar import aligned, utc
from services.config.sites import SITES
from services.read.maintenance import elevation_at


def generate(site, end, seed, *, fault=None, driver=None, previous=2.4, availability=None):
    end = utc(end)
    if not aligned(end) or site not in SITES or fault not in (None, "frozen", "stop", "shortfall"):
        raise ValueError("invalid scenario")
    if availability is None:
        availability = [1] * 5
    for series in (availability, driver):
        if series is not None and (
            len(series) != 5 or any(not isfinite(x) or not 0 <= x <= 1 for x in series)
        ):
            raise ValueError("expected five bounded minute fractions")
    cfg = SITES[site]
    rating = cfg["rating_mw"]
    if fault == "frozen" and not 0 <= previous <= rating:
        raise ValueError("invalid previous reading")
    identity = [site, end.isoformat(), seed, fault, driver, previous, availability, cfg]
    ref = sha256(json.dumps(identity, sort_keys=True, allow_nan=False).encode()).hexdigest()[:26]
    rand = Random(ref)
    light = cfg["tech"] != "solar" or elevation_at(site, end) > 0
    minutes = []
    for i in range(5):
        fraction = driver[i] if driver is not None else rand.uniform(0.35, 0.75)
        power = min(rating, rating * fraction * rand.uniform(0.97, 1.03)) if light else 0
        power *= availability[i]
        if fault == "frozen":
            power = previous
        if fault == "stop":
            power = 0
        if fault == "shortfall":
            power *= 0.5
        minutes.append(max(0, min(rating, power)))
    event = {
        "kind": "generation",
        "schema": 1,
        "submission": ref,
        "payload": {
            "site": site,
            "scenario": ref,
            "end": end.isoformat(),
            "power_mw": round(sum(minutes) / 5, 6),
        },
    }
    return event, {"seed": seed, "minutes": minutes, "fault": fault, "configuration": cfg}


def tick(folder, end, seed, *, drivers=None, faults=None, previous=None):
    """Persist the restricted manifest before allowing any of the six reports out."""
    end = utc(end)
    manifest = {"generator": "solar-v2", "at": end.isoformat(), "sites": {}}
    reports = []
    for site in SITES:
        ref, values = (drivers or {}).get(site, ("independent", None))
        fault = (faults or {}).get(site)
        if fault == "frozen" and site not in (previous or {}):
            raise ValueError("missing prior reading")
        report, truth = generate(
            site, end, seed, fault=fault, driver=values, previous=(previous or {}).get(site, 2.4)
        )
        manifest["sites"][site] = truth | {"driver": ref, "reference": report["submission"]}
        reports.append(report)
    target = folder / (end.strftime("%Y%m%dT%H%M") + "Z.json")
    data = json.dumps(manifest, sort_keys=True, allow_nan=False)
    try:
        with target.open("x", encoding="utf-8") as out:
            out.write(data)
    except FileExistsError:
        if target.read_text() != data:
            raise ValueError("manifest mismatch") from None
    return reports
