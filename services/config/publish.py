"""Offline reviewed settings timeline. The caller authenticates reviewer roles."""

from copy import deepcopy
from decimal import Decimal
from threading import Lock
from uuid import uuid4

from services.calendar import aligned, utc


class Publisher:
    def __init__(self, audit):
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
    ):
        with self._lock:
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
                or set(settings) != {"factor"}
                or not 0 < Decimal(str(settings["factor"])) <= 1
            ):
                self.audit({"action": "settings", "decision": "denied", "scope": scope})
                raise ValueError("invalid review or release")
            revision = uuid4().hex
            self.audit(
                {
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
            )
            self._versions[scope] = (*versions, (revision, since, until, deepcopy(settings)))
            return revision

    def at(self, scope, at):
        for _, start, end, settings in reversed(self._versions.get(scope, ())):
            if utc(at) >= start:
                return deepcopy(settings) if not end or utc(at) < end else None
        return None
