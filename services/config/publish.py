"""Offline reviewed settings timeline. The caller authenticates reviewer roles."""

from copy import deepcopy
from threading import Lock
from uuid import uuid4

from services.calendar import aligned, utc
from services.config.release import number


class Publisher:
    def __init__(self, audit, *, gate=None):
        self.gate = gate
        self.audit = audit
        self._versions = {}
        self._lock = Lock()

    def publish(
        self,
        *,
        scope,
        parent,
        since,
        until,
        author,
        reviewer,
        reason,
        impact,
        settings,
        meaning_changed=False,
        owner_approval=None,
        actor=None,
    ):
        with self._lock:
            settings = deepcopy(settings)
            try:
                if self.gate is not None:
                    self.gate.validate(actor, author, reviewer, scope, settings)
                elif set(settings) != {"factor"} or number(settings["factor"], 6) > 1:
                    raise ValueError("invalid factor")
            except (ValueError, PermissionError, TypeError):
                self.audit({"action": "settings", "decision": "denied", "scope": scope})
                raise
            versions = self._versions.get(scope, ())
            current = versions[-1][0] if versions else None
            since = utc(since)
            until = utc(until) if until else None
            if (
                not all((scope, author, reviewer, reason, impact, settings))
                or reviewer == author
                or meaning_changed
                and not owner_approval
                or current != parent
                or not aligned(since)
                or until
                and (until <= since or not aligned(until))
                or versions
                and since <= versions[-1][1]
                or versions
                and versions[-1][2]
                and since != versions[-1][2]
            ):
                self.audit({"action": "settings", "decision": "denied", "scope": scope})
                raise ValueError("invalid review or release")
            revision = uuid4().hex
            event = {
                "action": "publish",
                "scope": scope,
                "release": revision,
                "previous": parent,
                "author": author,
                "reviewer": reviewer,
                "impact": impact,
                "reason": reason,
                "since": since,
                "until": until,
                "owner_approval": owner_approval,
            }
            if self.gate is not None:
                self.gate.commit(event, settings, self.audit)
            else:
                self.audit(event)
            self._versions[scope] = (*versions, (revision, since, until, deepcopy(settings)))
            return revision

    def at(self, scope, at):
        for _, start, end, settings in reversed(self._versions.get(scope, ())):
            if utc(at) >= start:
                return deepcopy(settings) if not end or utc(at) < end else None
        return None
