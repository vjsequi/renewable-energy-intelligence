"""Offline qualification from as-of snapshots. No collection or billing APIs."""

from datetime import timedelta
from itertools import groupby

from collectors.provenance import qualification
from collectors.stations import flagged
from services.calendar import STEP, day_ends, utc
from services.config.sites import SITES, primary
from services.read.maintenance import elevation_at
from services.summary.freeze import hours


def scheduled(site, first, observations, forecasts):
    """Inputs keyed by UTC check instant, with one as-of winner per variable.

    The caller establishes trust and full horizon usability of each forecast.
    An absent entry (including timeout) consumes its scheduled slot.
    """
    required = {"radiation"} if SITES[site]["tech"] == "solar" else {"wind10", "gust"}
    days = {}
    radiation = {}
    flags = 0
    for i in range(7):
        day = first + timedelta(days=i)
        station_checks = []
        for end in day_ends(day):
            t = utc(end)
            if elevation_at(site, t) <= 0:
                continue
            station = primary(site, t)
            rows = [
                row
                for row in observations.get(t, ())
                if row.station == station and row.variable in required
            ]
            valid = (
                len(rows) == len(required)
                and {row.variable for row in rows} == required
                and all(row.current(t) for row in rows)
            )
            station_checks.append(valid)
            if valid and "radiation" in required:
                radiation[t] = rows[0]
                earlier = radiation.get(t - 2 * STEP)
                if earlier and flagged(earlier, rows[0], daylight=True):
                    flags += 1
        days[day] = station_checks, [forecasts.get(t) is True for t in hours(day)]
    result = qualification(days)
    result["radiation_flags"] = flags
    for index, name in enumerate(("station", "forecast")):
        checks = [flag for day in days.values() for flag in day[index]]
        result[name + "_checks"] = len(checks)
        result[name + "_longest_gap"] = max(
            (len(list(group)) for ok, group in groupby(checks) if not ok), default=0
        )
    return result


def crossed(previous_cents, current_cents):
    """New monthly planning warnings for a pair of cumulative nonnegative totals."""
    if any(type(n) is not int or n < 0 for n in (previous_cents, current_cents)):
        raise ValueError("expected nonnegative integer cents")
    return [n for n in (500, 800, 1000) if previous_cents < n <= current_cents]
