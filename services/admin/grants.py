"""In-process administrative port. Identities must be independently authenticated."""


def change(grants, *, admin, subject, actions, reason, version, reviewer, fresh_mfa, owners, audit):
    with grants.lock:
        if (
            not grants.available
            or not admin
            or admin.subject not in owners
            or not admin.mfa
            or grants.clock() >= admin.expires
            or not fresh_mfa
            or not reviewer
            or not reason
            or len({subject, admin.subject, reviewer}) != 3
            or grants.version != version
        ):
            audit({"action": "grant", "decision": "denied", "policy": grants.version})
            raise PermissionError
        audit(
            {
                "action": "grant",
                "principal": admin.subject,
                "scope": subject,
                "reviewer": reviewer,
                "policy": version,
                "revision": version + 1,
                "reason": reason,
            }
        )
        grants.replace(subject, actions)
