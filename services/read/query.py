"""Only implemented query types are exposed. No client chooses a data source."""

from services.read.versions import version
from services.summary.deadlines import next_check

ACTIONS = frozenset({"generation_overview", "generation_energy", "solar_investigations"})


class Reader:
    def __init__(
        self,
        grants,
        select,
        cache,
        audit,
        revision=lambda sites: "fixture",
        deadline=lambda sites: None,
    ):
        self.grants, self.select, self.cache, self.audit = grants, select, cache, audit
        self.revision, self.deadline = revision, deadline

    def query(self, user, action, *, sites=None, path="cache", known_version=None):
        try:
            if action not in ACTIONS or path not in {"cache", "direct"}:
                raise PermissionError
            policy, scope = self.grants.scope(user, action, sites)
            now = self.grants.clock()
            key = (policy, scope, action, self.revision(scope))

            def build():
                until = next_check(now, self.deadline(scope))
                value = self.select(action, scope)
                body = {"value": value, "version": version(key, value), "next_change": until}
                if self.grants.scope(user, action, sites) != (policy, scope):
                    raise PermissionError
                if self.revision(scope) != key[-1] or self.grants.clock() >= until:
                    raise ConnectionError
                return body

            body = self.cache.shared(key, now, build) if path == "cache" else build()
            self.audit(
                {
                    "action": action,
                    "subject": version("subject", user.subject),
                    "policy": policy,
                    "scope": version("scope", scope),
                    "revision": body["version"],
                }
            )
            if self.grants.scope(user, action, sites) != (policy, scope):
                raise PermissionError
            checked = self.grants.clock()
            deadline = min(body["next_change"], user.expires)
            if checked >= deadline or self.revision(scope) != key[-1]:
                raise ConnectionError
            if known_version == body["version"]:
                return {
                    "unchanged": True,
                    "version": known_version,
                    "evaluated_at": checked,
                    "next_change": deadline,
                }
            return body | {"evaluated_at": checked, "next_change": deadline}
        except (PermissionError, ConnectionError):
            self.audit({"action": "read", "decision": "denied"})
            raise
