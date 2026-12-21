"""Sessions and grant changes enter through trusted adapters only."""

from dataclasses import dataclass
from datetime import datetime
from threading import RLock

from services.config.sites import SITES


@dataclass(frozen=True)
class Session:
    subject: str
    mfa: bool
    expires: datetime
    environment: str = "test"


class Grants:
    def __init__(self, clock, environment="test"):
        self.environment = environment
        self.clock = clock
        self.available = True
        self.version = 0
        self._roles = {}
        self.lock = RLock()

    def replace(self, subject, actions):
        with self.lock:
            self._roles[subject] = {a: frozenset(s) for a, s in actions.items()}
            self.version += 1

    def scope(self, user, action, sites=None):
        with self.lock:
            if not self.available:
                raise ConnectionError
            if (
                not isinstance(user, Session)
                or not user.subject
                or user.environment != self.environment
                or user.mfa is not True
                or self.clock() >= user.expires
            ):
                raise PermissionError
            allowed = self._roles.get(user.subject, {}).get(action, frozenset()) & SITES.keys()
            if action == "solar_investigations":
                allowed = {s for s in allowed if SITES[s]["tech"] == "solar"}
            if action == "wind_windows":
                allowed = {s for s in allowed if SITES[s]["tech"] == "wind"}
            selected = allowed if sites is None else set(sites)
            if action == "wind_windows" and len(selected) != 1:
                raise PermissionError
            if not selected or not selected <= allowed:
                raise PermissionError
            return self.version, tuple(sorted(selected))
