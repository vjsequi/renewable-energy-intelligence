"""Offline identity and collector version checks. Never handles a key value."""

from threading import RLock

import yaml

from services.config.sites import ROOT
from services.read.versions import version

POLICY = yaml.safe_load((ROOT / "ops/identity.yaml").read_text())


def allowed(actor, action, *, site):
    return bool(
        actor and POLICY["generation"].get(site) == actor and action in POLICY["sender"]["allow"]
    )


class Versions:
    def __init__(self, identity, environment, audit):
        self.identity = identity
        self.environment = environment
        self.audit = audit
        self.current = None
        self.revoked = set()
        self.available = True
        self.lock = RLock()

    def record(self, action, outcome, ref):
        self.audit(
            {
                "action": action,
                "subject": version("actor", self.identity),
                "scope": self.environment,
                "decision": outcome,
                "revision": version("binding", ref),
            }
        )

    def rotate(self, new, old, *, verified):
        with self.lock:
            if not self.available:
                raise ConnectionError
            if (
                not new
                or new == old
                or old != self.current
                or new in self.revoked
                or verified is not True
            ):
                self.record("rotate", "denied", new)
                raise PermissionError
            self.record("rotate", "activated", new)
            if old:
                self.revoked.add(old)
            self.current = new

    def suspend(self):
        with self.lock:
            self.revoked.add(self.current)
            self.record("credential", "suspended", self.current)

    def authorize(self, actor, environment, binding, tls):
        with self.lock:
            if not self.available:
                raise ConnectionError
            if (
                not binding
                or self.current != binding
                or binding in self.revoked
                or actor != self.identity
                or environment != self.environment
                or environment != "pilot"
                or tls is not True
            ):
                self.record("credential", "denied", binding)
                raise PermissionError
            self.record("credential", "allowed", binding)
            return True
