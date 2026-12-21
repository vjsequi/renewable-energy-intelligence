"""Lightweight intake port. Only the trusted transport supplies credentials."""

import hashlib
import json
import math
import re
from dataclasses import dataclass
from datetime import datetime
from uuid import uuid4

from jwt import InvalidTokenError

from services.calendar import utc
from services.config.sites import load

SCHEMAS = load("event_schemas")
ID = re.compile(r"[a-zA-Z0-9._:-]{1,128}")


@dataclass(frozen=True)
class Receipt:
    id: str
    submission: str
    producer: str
    at: datetime
    body_id: str
    body: bytes
    authorization: str

    @property
    def kind(self):
        return json.loads(self.body)["kind"]

    @property
    def schema(self):
        return json.loads(self.body)["schema"]


def fingerprint(body):
    canonical = json.dumps(body, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    return hashlib.sha256(canonical).hexdigest()


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def validate(body):
    if not isinstance(body, dict) or not isinstance(body.get("payload"), dict):
        raise TypeError
    kind = body["kind"]
    if type(body["schema"]) is not int or body["schema"] not in SCHEMAS[kind]:
        raise ValueError
    if not ID.fullmatch(body["submission"]):
        raise ValueError
    payload = body["payload"]
    if kind == "generation":
        value = payload["power_mw" if body["schema"] == 1 else "power_kw"]
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError
        utc(payload["end"])
        if not ID.fullmatch(payload["scenario"]):
            raise ValueError
        claim = payload["site"]
    else:
        claim = payload["source"]
        utc(payload["first_seen"])
        required = (
            {"station", "measured", "variable", "value", "quality"}
            if kind == "observation"
            else {"id", "model", "location", "part", "parts", "predictions"}
        )
        if not required <= payload.keys():
            raise ValueError
    if not ID.fullmatch(claim):
        raise ValueError
    return kind, claim


class Intake:
    def __init__(self, clock, verify, policy, publish, audit, *, window=None):
        self.window = window
        self.clock, self.verify, self.policy, self.publish, self.audit = (
            clock,
            verify,
            policy,
            publish,
            audit,
        )

    def accept(self, token, raw):
        attempt = uuid4().hex
        tracked = self.window is not None
        at = self.window.begin(attempt) if tracked else utc(self.clock())
        dispatched = False
        decision = {"at": at, "action": "submit", "attempt": attempt}

        def reject(status):
            if tracked and at is not None and not dispatched:
                self.window.resolve(attempt, published=False)
            try:
                self.audit(decision | {"status": status})
            except OSError:
                status = 503
            return status, {"request": attempt}

        if at is None:
            decision["at"] = utc(self.clock())
            return reject(503)
        if not token:
            return reject(401)
        if len(raw) > 256 * 1024:
            return reject(413)
        try:
            principal, env = self.verify(token)
            if not principal:
                return reject(401)
        except (InvalidTokenError, ValueError, TypeError, PermissionError):
            return reject(401)
        except OSError:
            return reject(503)
        try:
            body = json.loads(raw, object_pairs_hook=unique, parse_constant=lambda _: float("nan"))
            kind, claim = validate(body)
            body_id = fingerprint(body)
        except (json.JSONDecodeError, UnicodeError, RecursionError):
            return reject(400)
        except (ValueError, TypeError, KeyError, OverflowError):
            return reject(422)
        decision.update(principal=principal, kind=kind)
        try:
            producer, version = self.policy.snapshot(principal, env, kind, claim)
        except PermissionError:
            return reject(403)
        except OSError:
            return reject(503)
        if tracked and not self.window.permits(kind, producer, body["payload"]):
            return reject(403)
        auth = uuid4().hex
        receipt = Receipt(
            attempt,
            body["submission"],
            producer,
            at,
            body_id,
            raw,
            auth,
        )
        try:
            self.audit(
                decision
                | {"policy": version, "authorization": auth, "decision": "allow", "scope": producer}
            )
            # A timeout after this point cannot be counted as a refusal.
            dispatched = True
            ref = self.publish(receipt)
            if not isinstance(ref, str) or not ref.strip():
                return reject(503)
        except OSError:
            return reject(503)
        if tracked:
            self.window.resolve(attempt, published=True, submission=receipt.submission)
        return 202, {
            "attempt": attempt,
            "submission": receipt.submission,
            "receipt": at.isoformat(),
            "publication": ref,
        }
