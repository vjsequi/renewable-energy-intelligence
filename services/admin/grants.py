"""In-process administrative port. Identities must be independently authenticated."""


def change(grants, *, admin, subject, actions, reason, version, reviewer, fresh_mfa, owners, audit):
    with grants.lock:
        if (
            not grants.available
            or not admin
            or admin.subject not in owners
            or admin.environment != grants.environment
            or admin.mfa is not True
            or grants.clock() >= admin.expires
            or fresh_mfa is not True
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
