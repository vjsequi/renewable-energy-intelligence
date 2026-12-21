"""Shared Pub/Sub payload for the change stream, BigQuery BYTES and archive Avro data."""

import base64
import json
from dataclasses import dataclass
from datetime import datetime, timedelta

import yaml

from services.calendar import utc
from services.config.sites import ROOT
from services.intake.accept import ID, Receipt, fingerprint, unique, validate

VERSION = yaml.safe_load((ROOT / "ops/delivery.yaml").read_text())["receipt_version"]
MAX_RECEIPT_BYTES = 360 * 1024  # base64 of a 256 KiB body plus bounded metadata


def encode(receipt: Receipt) -> bytes:
    # Preserve the exact submitted bytes independently of the canonical comparison hash.
    body = json.loads(receipt.body, object_pairs_hook=unique)
    payload = {
        "version": VERSION,
        "attempt": receipt.id,
        "at": utc(receipt.at).isoformat(),
        "producer": receipt.producer,
        "submission": receipt.submission,
        "kind": body["kind"],
        "schema": body["schema"],
        "authorization": receipt.authorization,
        "body_id": receipt.body_id,
        "body": base64.b64encode(receipt.body).decode("ascii"),
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()


def decode(payload: bytes) -> Receipt:
    """Reject malformed or inconsistent exports before the isolated replay can advance."""
    try:
        if not isinstance(payload, bytes) or len(payload) > MAX_RECEIPT_BYTES:
            raise ValueError
        row = json.loads(payload, object_pairs_hook=unique)
        if type(row["version"]) is not int or row["version"] != VERSION:
            raise ValueError
        if not all(ID.fullmatch(row[field]) for field in ("attempt", "authorization")):
            raise ValueError
        raw = base64.b64decode(row["body"], validate=True)
        if len(raw) > 256 * 1024:
            raise ValueError
        event = json.loads(raw, object_pairs_hook=unique)
        kind, producer = validate(event)
        if (
            row["kind"] != kind
            or row["producer"] != producer
            or type(row["schema"]) is not int
            or row["schema"] != event["schema"]
            or row["submission"] != event["submission"]
            or row["body_id"] != fingerprint(event)
        ):
            raise ValueError
        return Receipt(
            row["attempt"],
            row["submission"],
            producer,
            utc(row["at"]),
            row["body_id"],
            raw,
            row["authorization"],
        )
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
        raise ValueError("invalid receipt export") from None


class Publisher:
    """A synchronous handoff over an injected Pub/Sub-compatible publisher client."""

    def __init__(self, client, topic: str):
        self.client = client
        self.topic = topic

    def __call__(self, receipt: Receipt) -> str:
        # The broker acknowledgement can be lost after a successful dispatch.
        try:
            future = self.client.publish(self.topic, data=encode(receipt))
            return future.result(timeout=4)
        except Exception as exc:
            # Provider failures vary by client. Never retry under a new submission ID.
            raise OSError("unconfirmed publication") from exc


@dataclass(frozen=True)
class Reconciliation:
    missing_changes: frozenset[str]
    missing_warehouse: frozenset[str]
    missing_archive: frozenset[str]
    unexpected: frozenset[str]
    deadlines: dict[tuple[str, str], datetime]

    @property
    def complete(self):
        return not (
            self.missing_changes
            or self.missing_warehouse
            or self.missing_archive
            or self.unexpected
        )


def index_batch(messages) -> dict[str, Receipt]:
    known = {}
    for message in messages:
        r = decode(message)
        if known.setdefault(r.id, r) != r:
            raise ValueError("conflicting receipt evidence")
    return known


def reconcile(changes, warehouse, archive, *, confirmed) -> Reconciliation:
    """Require independent attempt IDs from a closed intake interval, including resolved timeouts."""
    known = {}
    deadlines = {}

    def index(messages):
        attempts = index_batch(messages)
        for r in attempts.values():
            if known.setdefault(r.id, r) != r:
                raise ValueError("conflicting receipt evidence")
            key = (r.producer, r.submission)
            due = r.at + timedelta(seconds=60)
            deadlines[key] = min(deadlines.get(key, due), due)
        return frozenset(attempts)

    expected = frozenset(confirmed)
    seen = index(changes)
    stored = index(warehouse)
    saved = index(archive)
    return Reconciliation(
        expected - seen,
        expected - stored,
        expected - saved,
        (seen | stored | saved) - expected,
        deadlines,
    )
