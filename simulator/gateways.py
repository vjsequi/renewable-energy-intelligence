"""Seeded offline generator. Only the returned envelope crosses intake."""

import json
from copy import deepcopy
from datetime import timedelta
from hashlib import sha256
from math import isfinite
from random import Random

from services.calendar import STEP, aligned, utc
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


def minute_fractions(plan, site, end):
    """Count unavailable time once, even when two active windows overlap."""
    windows = sorted(plan.current((site,), end), key=lambda w: w.start) if plan else ()
    result = []
    cursor = end - STEP
    for _ in range(5):
        stop = cursor + timedelta(minutes=1)
        available = timedelta()
        for window in windows:
            if window.start >= stop:
                break
            if window.end > cursor:
                available += max(window.start - cursor, timedelta())
                cursor = min(stop, window.end)
        result.append((available + stop - cursor) / timedelta(minutes=1))
        cursor = stop
    return result


def attempts(reports, seconds):
    """Apply loss, delay and retries to completed reports. No mutation of intake payloads."""
    if set(seconds) - {r["payload"]["site"] for r in reports}:
        raise ValueError("unknown site in replay")
    result = []
    for report in reports:
        data = report["payload"]
        for delay in seconds.get(data["site"], [0]):
            if type(delay) is not int or delay < 0:
                raise ValueError("invalid delivery offset")
            result.append((utc(data["end"]) + timedelta(seconds=delay), deepcopy(report)))
    return sorted(result, key=lambda attempt: attempt[0])


def tick(folder, end, seed, *, drivers=None, faults=None, previous=None, plan=None):
    """Persist the restricted manifest before allowing any of the six reports out."""
    end = utc(end)
    manifest = {"generator": "solar-v3", "at": end.isoformat(), "sites": {}}
    reports = []
    for site in SITES:
        ref, values = (drivers or {}).get(site, ("independent", None))
        fault = (faults or {}).get(site)
        if fault == "frozen" and site not in (previous or {}):
            raise ValueError("missing prior reading")
        availability = minute_fractions(plan, site, end)
        report, truth = generate(
            site,
            end,
            seed,
            fault=fault,
            driver=values,
            availability=availability,
            previous=(previous or {}).get(site, 2.4),
        )
        manifest["sites"][site] = truth | {
            "availability": availability,
            "driver": ref,
            "reference": report["submission"],
        }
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
