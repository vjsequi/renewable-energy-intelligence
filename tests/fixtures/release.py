"""Opaque simulated report bytes. No actual scans or approvals."""

from hashlib import sha256


def scan_reports(artifact_digest):
    checks = ("dependency", "source", "secrets", "infrastructure", "provenance")
    reports = {k: f"synthetic {k} report for {artifact_digest}".encode() for k in checks}
    return reports, {k: sha256(raw).hexdigest() for k, raw in reports.items()}
