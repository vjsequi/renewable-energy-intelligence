"""Offline geometry and feed-latency sensitivity. No weather or yield estimates."""

from datetime import date, timedelta
from math import ceil

from collectors.stations import observation
from services.calendar import day_ends, utc
from services.config.sites import SITES, primary
from services.read.maintenance import elevation_at


def current_at_check(site, end, delay):
    """Assume perfect samples on the UTC ten-minute grid and constant delivery delay."""
    available = end - timedelta(minutes=delay)
    measured = available - timedelta(minutes=available.minute % 10)
    sample = observation(primary(site, measured), measured, 0, "W/m2", "original-valid")
    return sample.current(end)


def screen(site, first_day):
    """Count every five-minute daytime check and hourly check in seven Madrid days."""
    daylight = []
    peak = 0
    hourly = 0
    for offset in range(7):
        for local_end in day_ends(first_day + timedelta(days=offset)):
            end = utc(local_end)
            hourly += int(end.minute == 0)
            angle = elevation_at(site, end)
            if angle > 0:
                daylight.append(end)
                peak = max(peak, angle)
    return {
        "daylight": len(daylight),
        "required_current": ceil(len(daylight) * 0.60),
        "forecast_checks": hourly,
        "required_forecasts": ceil(hourly * 0.95),
        "elevation": peak,
        **{
            f"delay_{delay}": sum(current_at_check(site, t, delay) for t in daylight)
            / len(daylight)
            for delay in (9, 12)
        },
    }


if __name__ == "__main__":
    for month in (6, 12):
        start = date(2026, month, 18)
        for site in SITES:
            print(start, site, screen(site, start))
