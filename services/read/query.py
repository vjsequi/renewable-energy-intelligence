"""Only implemented query types are exposed. No client chooses a data source."""

from copy import deepcopy

from services.read.requests import Tokens, normalize
from services.read.versions import version
from services.summary.deadlines import next_check


class Reader:
    def __init__(
        self,
        grants,
        select,
        cache,
        audit,
        revision=lambda sites: "fixture",
        deadline=lambda sites: None,
        *,
        admission=None,
    ):
        self.grants, self.select, self.cache, self.audit = grants, select, cache, audit
        self.revision, self.deadline = revision, deadline
        self.tokens = Tokens(grants.clock)
        self.admission = admission

    def query(
        self,
        user,
        action,
        *,
        sites=None,
        path="cache",
        known_version=None,
        page_size=25,
        page_token=None,
        **filters,
    ):
        try:
            if path not in ("cache", "direct"):
                raise PermissionError
            sites = normalize(action, sites, page_size, page_token, known_version, filters)
            policy, scope = self.grants.scope(user, action, sites)
            now = self.grants.clock()
            if self.admission is not None:
                self.admission.check(user.subject, now, scope, filters)
            key = (
                policy,
                scope,
                action,
                version(("selection", page_size), filters),
                self.revision(scope),
            )
            binding = version((user.subject, page_size), key)
            offset = 0
            pinned = None
            if page_token:
                previous, pinned, offset = self.tokens.get(page_token)
                if previous != binding:
                    raise PermissionError

            def validate(until):
                if self.grants.scope(user, action, sites) != (policy, scope):
                    raise PermissionError
                if self.revision(scope) != key[-1] or self.grants.clock() >= until:
                    raise ConnectionError

            def build():
                until = next_check(now, self.deadline(scope))
                value = (
                    self.select(action, scope, filters) if filters else self.select(action, scope)
                )
                body = {"value": value, "version": version(key, value), "next_change": until}
                validate(until)
                return body

            body = self.cache.shared(key, now, build) if path == "cache" else build()
            current = body["version"]
            if pinned and pinned != current:
                raise PermissionError
            self.audit(
                {
                    "action": action,
                    "subject": version("subject", user.subject),
                    "policy": policy,
                    "scope": version("scope", scope),
                    "revision": current,
                }
            )
            deadline = min(body["next_change"], user.expires)
            result = {"version": current, "next_change": deadline}
            if known_version == current:
                result["unchanged"] = True
            else:
                value = body["value"]
                rows = (
                    value.get("sites")
                    if isinstance(value, dict) and action == "generation_overview"
                    else value
                )
                if isinstance(rows, list):
                    if offset and offset >= len(rows):
                        raise PermissionError
                    end = offset + page_size
                    part = rows[offset:end]
                    result["total"] = len(rows)
                    result["next_page"] = (
                        self.tokens.issue((binding, current, end), deadline)
                        if end < len(rows)
                        else None
                    )
                    value = value | {"sites": part} if isinstance(value, dict) else part
                elif page_token:
                    raise PermissionError
                result["value"] = deepcopy(value)
            validate(deadline)
            result["evaluated_at"] = self.grants.clock()
            if result["evaluated_at"] >= deadline:
                raise ConnectionError
            return result
        except (PermissionError, ConnectionError, ValueError):
            self.audit({"action": "read", "decision": "denied"})
            raise
