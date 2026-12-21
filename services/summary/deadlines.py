from datetime import timedelta


def next_check(now, *deadlines):
    return (
        min(now + timedelta(seconds=15), *(d for d in deadlines if d is not None))
        if any(d is not None for d in deadlines)
        else now + timedelta(seconds=15)
    )
