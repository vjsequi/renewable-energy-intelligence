"""Normalize single variables from already acquired station fixtures."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

from collectors.provenance import Acquisition
from services.calendar import utc
from services.config.sites import STATIONS

UNITS = {"radiation": "W/m2", "temperature": "C", "wind10": "m/s", "gust": "m/s", "rain": "mm"}


def quantity(variable, value, unit):
    if variable not in UNITS:
        raise ValueError("unsupported measurement")
    try:
        n = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("invalid measurement") from exc
    if not n.is_finite() or (variable != "temperature" and n < 0):
        raise ValueError("invalid measurement")
    if UNITS[variable] == unit:
        return n
    if variable in {"wind10", "gust"} and unit == "km/h":
        return n / Decimal("3.6")
    raise ValueError("invalid unit")


@dataclass(frozen=True)
class Observation:
    station: str
    at: datetime
    value: Decimal
    quality: str
    variable: str = "radiation"
    revision: int = 1
    evidence: Acquisition | None = None

    def current(self, now):
        return self.quality == "original-valid" and timedelta(0) <= utc(now) - self.at <= timedelta(
            minutes=15
        )


def observation(
    station, at, value, unit, quality, *, variable="radiation", revision=1, evidence=None
):
    if station not in STATIONS or quality not in (
        "original-valid",
        "invalid",
        "derived",
        "withdrawn",
    ):
        raise ValueError("unverified station metadata")
    return Observation(
        station, utc(at), quantity(variable, value, unit), quality, variable, revision, evidence
    )


def flagged(a, b, *, daylight, threshold=500):
    return (
        daylight
        and a.variable == b.variable == "radiation"
        and a.station == b.station
        and b.at - a.at == timedelta(minutes=10)
        and a.quality == b.quality == "original-valid"
        and abs(a.value - b.value) >= threshold
    )


class StationBook:
    def __init__(self, origin):
        self.origin = origin
        self._samples = {}
        self._disputed = set()

    def add(self, *, station, measured, variable, value, unit, quality, revision, evidence):
        self.origin.verify(evidence, str(value).encode())
        matches = [
            k
            for k, s in STATIONS.items()
            if s["provider"] == self.origin.provider and s["external_id"] == station
        ]
        if (
            len(matches) != 1
            or utc(measured) > evidence.at
            or type(revision) is not int
            or revision < 1
        ):
            raise ValueError("station, clock or revision")
        row = observation(
            matches[0],
            measured,
            value,
            unit,
            quality,
            variable=variable,
            revision=revision,
            evidence=evidence,
        )
        key = row.station, variable, row.at, revision
        old = self._samples.setdefault(key, row)
        if (row.quality, row.value) != (old.quality, old.value):
            self._disputed.add(key)
            raise ValueError("disputed sample")
        return old

    def latest(self, station, variable, end, at):
        known = [
            k
            for k, r in self._samples.items()
            if k[:2] == (station, variable) and r.at <= utc(end) and r.evidence.at <= utc(at)
        ]
        if not known:
            return None
        key = max(known)
        if key in self._disputed:
            raise ConnectionError("disputed sample")
        row = self._samples[key]
        self.origin.verify(row.evidence)
        return row
