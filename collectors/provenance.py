"""Offline acquisition evidence. The test transport supplies verified TLS results."""

from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from urllib.parse import urlsplit

from services.calendar import utc


@dataclass(frozen=True)
class Acquisition:
    provider: str
    revision: str
    at: datetime
    digest: str


class Origin:
    def __init__(self, provider, host, revision):
        if not provider or not host or not revision:
            raise ValueError("unregistered source")
        self.provider = provider
        self.host = host
        self.revision = revision
        self.available = True
        self._verified = set()

    def attest(self, urls, *, verified, body, at):
        if not self.available:
            raise ConnectionError
        if not urls or verified is not True:
            raise PermissionError
        for url in urls:
            target = urlsplit(url)
            if (
                target.scheme != "https"
                or target.hostname != self.host
                or target.port not in (None, 443)
                or target.username is not None
                or target.password is not None
            ):
                raise PermissionError
        sample = Acquisition(self.provider, self.revision, utc(at), sha256(body).hexdigest())
        self._verified.add(sample)
        return sample

    def verify(self, sample, body=None):
        if not self.available:
            raise ConnectionError("source registry unavailable")
        if (
            sample not in self._verified
            or sample.revision != self.revision
            or sample.provider != self.provider
            or (body is not None and sha256(body).hexdigest() != sample.digest)
        ):
            raise PermissionError


def qualification(days):
    """Report consecutive synthetic check results. No source authorization is inferred."""
    from itertools import groupby

    dates = sorted(days)
    result = {"authorized": False}
    valid = len(dates) == 7 and (dates[-1] - dates[0]).days == 6
    for i, feed in enumerate(("station", "forecast")):
        checks = [flag is True for d in dates for flag in days[d][i]]
        valid = valid and all(days[d][i] for d in dates)
        result[feed] = sum(checks) / len(checks) if checks else 0
        result[feed + "_failures"] = len(checks) - sum(checks)
        result[feed + "_streak"] = max(
            (len(list(group)) for ok, group in groupby(checks) if ok), default=0
        )
    result["targets_met"] = bool(valid and result["station"] >= 0.60 and result["forecast"] >= 0.95)
    return result
