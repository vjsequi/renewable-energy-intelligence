"""Deterministic fixture generator. Only the returned envelope crosses intake."""

from hashlib import sha256
from random import Random

from services.calendar import utc
from services.config.sites import SITES


def generate(site, end, seed, *, fault=None, driver=None):
    ref = sha256(f"{seed}/{site}/{utc(end)}/{fault}/{driver}".encode()).hexdigest()[:26]
    rand = Random(ref)
    rating = SITES[site]["rating_mw"]
    minutes = []
    for i in range(5):
        fraction = driver[i] if driver is not None else rand.uniform(0.35, 0.75)
        power = rating * fraction * rand.uniform(0.97, 1.03)
        if fault == "frozen":
            power = 2.4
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
            "end": utc(end).isoformat(),
            "power_mw": round(sum(minutes) / 5, 6),
        },
    }
    return event, {"seed": seed, "minutes": minutes, "fault": fault}
