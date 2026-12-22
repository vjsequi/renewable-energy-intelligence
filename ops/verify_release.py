"""Offline comparison against independently verified evidence. No deploy capability."""

import re
import tomllib
from collections.abc import Mapping
from hashlib import file_digest, sha256
from pathlib import Path
from types import MappingProxyType

from services.calendar import utc

CHECKS = frozenset({"dependency", "source", "secrets", "infrastructure", "provenance"})


def sha(path):
    with Path(path).open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def inventory(path):
    """Fail on unrecognized origins or missing integrity pins in the resolved lock."""
    data = tomllib.loads(Path(path).read_text())
    for package in data["package"]:
        if package["source"] == {"virtual": "."} and package["name"] == "rei-portfolio":
            continue
        if package["source"] != {"registry": "https://pypi.org/simple"}:
            raise ValueError("unapproved source")
        files = package.get("wheels", []) + ([package["sdist"]] if "sdist" in package else [])
        if not files or any(
            not re.fullmatch("sha256:[0-9a-f]{64}", f.get("hash", ""))
            or not isinstance(f["url"], str)
            or not f["url"].startswith("https://files.pythonhosted.org/")
            for f in files
        ):
            raise ValueError("unverified dependency")
        yield package["name"], package["version"]


def _missing_checks(pin, record, reports):
    """Only record names from the fixed checklist, never submitted keys or values."""
    if not isinstance(record, dict) or not isinstance(reports, dict):
        return sorted(CHECKS)
    required = (record.get("checks"), pin.get("report_digests"), record.get("report_digests"))
    if not all(isinstance(values, Mapping) for values in required):
        return sorted(CHECKS)
    missing = []
    for check in sorted(CHECKS):
        raw = reports.get(check)
        if (
            not isinstance(raw, bytes)
            or not raw.strip()
            or any(
                not isinstance(values.get(check), str) or not values[check].strip()
                for values in required
            )
        ):
            missing.append(check)
    return missing


def _reports_match(pin, record, reports):
    """Compare opaque report bytes. The independent verifier assesses their findings."""
    if _missing_checks(pin, record, reports) or reports.keys() != CHECKS:
        return False
    measured = {check: sha256(raw).hexdigest() for check, raw in reports.items()}
    return (
        record["checks"] == dict.fromkeys(CHECKS, "passed")
        and measured == pin["report_digests"] == record["report_digests"]
    )


def _valid_identity(value):
    """Reject ambiguous inputs. Only the identity provider can resolve aliases."""
    return isinstance(value, str) and bool(value) and value.isprintable() and value == value.strip()


def _roster(reviewers):
    if not isinstance(reviewers, (set, frozenset, tuple, list)):
        return frozenset()
    if not all(_valid_identity(r) for r in reviewers):
        return frozenset()
    return frozenset(reviewers)


def verify(binary, lock, pin, record, reviewers, *, reports=None):
    """Caller supplies an authenticated review and independently trusted candidate pin."""
    try:
        if not all(re.fullmatch(r"[a-f0-9]{64}", pin[k]) for k in ("digest", "inventory", "lock")):
            return False
        return bool(
            re.fullmatch(r"[a-f0-9]{40}", pin["source"])
            and isinstance(pin["target"], str)
            and pin["target"].strip()
            and _valid_identity(pin["builder"])
            and _valid_identity(record["reviewer"])
            and all(
                record[k] == pin[k]
                for k in ("source", "lock", "digest", "inventory", "builder", "target")
            )
            and record["reviewer"] in _roster(reviewers)
            and record["reviewer"] != pin["builder"]
            and record["approved"] is True
            and _reports_match(pin, record, reports)
            and sha(binary) == pin["digest"]
            and sha(lock) == pin["lock"]
            and inventory_digest(lock) == pin["inventory"]
        )
    except (OSError, KeyError, TypeError, ValueError, AttributeError):
        return False


def inventory_digest(lock):
    entries = sorted(inventory(lock))
    if not entries:
        raise ValueError("empty dependency inventory")
    return sha256("".join(f"{n}=={v}\n" for n, v in entries).encode()).hexdigest()


class Candidate:
    """Evaluate an independently pinned replacement in isolation. No release rights."""

    def __init__(self, binary, lock, pin, reviewers, owner):
        self.binary, self.lock = binary, lock
        snapshot = dict(pin)
        if isinstance(snapshot.get("report_digests"), Mapping):
            snapshot["report_digests"] = MappingProxyType(dict(snapshot["report_digests"]))
        self.pin = MappingProxyType(snapshot)
        self.reviewers = _roster(reviewers)
        self.owner = owner
        self.events = []
        self.since = None
        self.compromised = False
        self._latest = None

    def _observe_time(self, now):
        """Retain the latest time and flag earlier events. A late hold still applies."""
        if self._latest is not None and now < self._latest:
            return True
        self._latest = now
        return False

    def hold(self, reason, at, *, compromised=False):
        now = utc(at)
        self.since = min(self.since, now) if self.since else now
        self.compromised |= compromised
        self.events.append(
            {
                "at": now,
                "outcome": "hold",
                "reason": reason,
                "out_of_order": self._observe_time(now),
            }
        )

    def verify(
        self,
        record,
        at,
        *,
        current_grants,
        settings_verified,
        evidence_available,
        reports=None,
        owner=None,
    ):
        now = utc(at)
        elapsed = (now - self.since).total_seconds() if self.since else 0
        out_of_order = self._observe_time(now)
        allowed = (
            not out_of_order
            and current_grants is True
            and settings_verified is True
            and evidence_available is True
            and isinstance(record, dict)
        )
        if self.compromised:
            allowed = (
                allowed
                and _valid_identity(self.owner)
                and _valid_identity(owner)
                and owner == self.owner
                and owner not in (self.pin.get("builder"), record.get("reviewer"))
            )
        try:
            valid = bool(
                allowed
                and verify(
                    self.binary, self.lock, self.pin, record, self.reviewers, reports=reports
                )
            )
        except (ValueError, TypeError, OSError, KeyError):
            valid = False
        self.events.append(
            {
                "at": now,
                "outcome": "verified" if valid else "denied",
                "missing_checks": [] if valid else _missing_checks(self.pin, record, reports),
                "verification_unavailable": evidence_available is not True,
                "elapsed_seconds": elapsed,
                "out_of_order": out_of_order,
                "within_hour": not out_of_order and 0 <= elapsed <= 3600,
                "digest": self.pin.get("digest"),
            }
        )
        if valid:
            self.since = None
            self.compromised = False
        return valid


if __name__ == "__main__":
    for name, version in sorted(inventory("uv.lock")):
        print(f"{name}=={version}")
