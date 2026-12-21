"""Bounded read-only requests used by the local dashboard, chat and MCP."""

import json
from collections import defaultdict, deque
from datetime import date, timedelta
from secrets import token_urlsafe
from threading import RLock

from services.calendar import aligned, utc
from services.config.sites import SITES
from services.read.grants import Session
from services.read.versions import version

ACTIONS = frozenset(
    {
        "generation_overview",
        "generation_energy",
        "solar_investigations",
        "wind_windows",
        "portfolio_outlook",
        "forecast_accuracy",
    }
)
COMMON = {"query", "sites", "page_size", "page_token", "known_version"}
FILTERS = {
    "generation_overview": {"end", "technology"},
    "generation_energy": {"from_day", "to_day", "grain", "technology"},
    "solar_investigations": {"end", "evidence"},
    "wind_windows": {"comparison_id", "refresh"},
    "portfolio_outlook": {"target", "kind", "case", "technology"},
    "forecast_accuracy": {"through", "technology"},
}


def normalize(action, sites, page_size, page_token, known_version, filters):
    if not isinstance(action, str) or action not in ACTIONS or set(filters) - FILTERS[action]:
        raise PermissionError
    if type(page_size) is not int or not 1 <= page_size <= 50:
        raise ValueError("invalid page size")
    for ref in (page_token, known_version, filters.get("evidence")):
        if ref is not None and (not isinstance(ref, str) or not 1 <= len(ref) <= 128):
            raise ValueError("invalid reference")
    if page_token and known_version:
        raise ValueError("restart the query to revalidate")
    if sites is not None and (
        not isinstance(sites, (list, set, tuple, frozenset))
        or not 1 <= len(sites) <= len(SITES)
        or any(not isinstance(s, str) or s not in SITES for s in sites)
    ):
        raise PermissionError
    if action == "wind_windows":
        ref = filters.get("comparison_id")
        if "comparison_id" in filters and (not isinstance(ref, str) or len(ref) != 64):
            raise PermissionError
        if type(filters.get("refresh", False)) is not bool or (filters.get("refresh") and not ref):
            raise ValueError("refresh requires a comparison")
    if action == "portfolio_outlook" and (
        filters.get("kind", "frozen") not in ("frozen", "latest")
        or filters.get("case", "central") not in ("central", "lower", "higher")
    ):
        raise ValueError("invalid outlook selection")
    for field in ("target", "through"):
        if field in filters:
            day = filters[field]
            if (
                not isinstance(day, str)
                or len(day) != 10
                or date.fromisoformat(day).isoformat() != day
                or day < "2026-01-01"
            ):
                raise ValueError("invalid date")
            filters[field] = date.fromisoformat(day)
    if "end" in filters:
        filters["end"] = utc(filters["end"])
        if not aligned(filters["end"]):
            raise ValueError("unaligned end")
    if "technology" in filters and filters["technology"] not in ("solar", "wind"):
        raise ValueError("unsupported technology")
    if action == "generation_energy" and filters:
        if filters.get("grain") not in ("day", "hour"):
            raise ValueError("hour or day required")
        for field in ("from_day", "to_day"):
            if not isinstance(filters.get(field), str) or len(filters[field]) != 10:
                raise ValueError("day required")
            filters[field] = date.fromisoformat(filters[field])
        if not 0 <= (filters["to_day"] - filters["from_day"]).days < 31:
            raise ValueError("select at most 31 days")
    if "evidence" in filters and (not filters["evidence"] or not sites or len(sites) != 1):
        raise PermissionError
    return tuple(sorted(set(sites))) if sites is not None else None


class Admission:
    """Per-user rolling quota with a conservative fixture scan budget in bytes."""

    def __init__(self, requests=120, byte_limit=128 * 1024 * 1024):
        if any(type(n) is not int or n < 1 for n in (requests, byte_limit)):
            raise ValueError("positive budgets required")
        self.requests, self.byte_limit = requests, byte_limit
        self.window = defaultdict(deque)
        self.lock = RLock()

    def check(self, subject, now, scope, filters):
        days = (filters["to_day"] - filters["from_day"]).days + 1 if "from_day" in filters else 1
        estimate = len(scope) * days * (288 if "grain" in filters else 1) * 4096
        with self.lock:
            times = self.window[version("subject", subject)]
            while times and times[0] <= now - timedelta(minutes=1):
                times.popleft()
            if len(times) >= self.requests or estimate > self.byte_limit:
                raise ConnectionError("read budget exceeded")
            times.append(now)


class Tokens:
    def __init__(self, clock):
        self.clock = clock
        self.lock = RLock()
        self.entries = {}

    def issue(self, payload, expiry):
        with self.lock:
            now = self.clock()
            if len(self.entries) >= 4096:
                self.entries = {k: v for k, v in self.entries.items() if v[0] > now}
            if len(self.entries) >= 4096 or expiry <= now:
                raise ConnectionError("token unavailable")
            token = token_urlsafe(32)
            self.entries[token] = expiry, payload
            return token

    def get(self, token):
        with self.lock:
            if not isinstance(token, str) or token not in self.entries:
                raise PermissionError
            expiry, data = self.entries[token]
            if expiry <= self.clock():
                del self.entries[token]
                raise PermissionError
            return data


class Delegations(Tokens):
    """Only trusted adapters issue short, single-action delegations after authentication."""

    def issue(self, user, channel, action, sites):
        if (
            not isinstance(user, Session)
            or not user.mfa
            or channel not in ("chat", "mcp")
            or not sites
        ):
            raise PermissionError
        scope = normalize(action, sites, 25, None, None, {})
        return super().issue(
            (user, channel, action, scope), min(user.expires, self.clock() + timedelta(minutes=1))
        )

    def read(self, reader, token, channel, request):
        user, bound, action, scope = self.get(token)
        if channel != bound or not isinstance(request, dict) or request.get("query") != action:
            raise PermissionError
        if channel == "chat" and request == {"query": "wind_windows"} and len(scope) > 1:
            return {"clarify": "Which assigned wind site? Include its ID after 'wind windows'."}
        if "sites" in request:
            sites = normalize(action, request["sites"], 25, None, None, {})
            if not sites or not set(sites) <= set(scope):
                raise PermissionError
        return dispatch(reader, user, {"sites": scope} | request)


def dispatch(reader, user, request, *, path="direct"):
    if (
        not isinstance(request, dict)
        or len(request) > 10
        or not isinstance(request.get("query"), str)
    ):
        raise PermissionError
    action = request["query"]
    if action not in ACTIONS or set(request) - COMMON - FILTERS[action]:
        raise PermissionError
    if len(json.dumps(request, allow_nan=False).encode()) > 16384:
        raise ValueError("request too large")
    return reader.query(
        user, action, path=path, **{k: v for k, v in request.items() if k != "query"}
    )
