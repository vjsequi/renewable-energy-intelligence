from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

MADRID = ZoneInfo("Europe/Madrid")
STEP = timedelta(minutes=5)
GRACE = timedelta(minutes=2)


def utc(value):
    dt = datetime.fromisoformat(value) if isinstance(value, str) else value
    if not isinstance(dt, datetime) or dt.utcoffset() is None:
        raise ValueError("explicit offset required")
    return dt.astimezone(UTC)


def aligned(t):
    return not (t.second or t.microsecond or t.minute % 5)


def day_ends(day):
    def midnight(d):
        return utc(datetime.combine(d, time(), MADRID))

    current = midnight(day)
    stop = midnight(day + timedelta(days=1))
    while current < stop:
        current += STEP
        yield current.astimezone(MADRID)
