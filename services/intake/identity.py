"""Service-side bindings. A producer stays stable when its principal changes."""

from threading import RLock

import jwt


def token_verifier(public_key, issuer, audience, environment):
    """Use only a trusted configured RSA public key, never a request-supplied key."""

    def verify(token):
        claims = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            issuer=issuer,
            audience=audience,
            options={"require": ["sub", "iat", "exp", "iss", "aud"]},
        )
        return claims["sub"], environment

    return verify


class Bindings:
    def __init__(self, environment, entries):
        self.environment = environment
        self.entries = dict(entries)
        self.available = True
        self.version = 1
        self._lock = RLock()

    def resolve(self, actor, environment, kind, site):
        with self._lock:
            if not self.available:
                raise ConnectionError
            if environment != self.environment or self.entries.get(actor) != (site, kind):
                raise PermissionError
            return site

    def snapshot(self, *args):
        with self._lock:
            return self.resolve(*args), self.version

    def suspend(self, actor):
        with self._lock:
            self.entries.pop(actor, None)
            self.version += 1

    def rotate(self, old, new):
        with self._lock:
            if not new or new in self.entries:
                raise ValueError("principal already bound")
            self.entries[new] = self.entries.pop(old)
            self.version += 1
