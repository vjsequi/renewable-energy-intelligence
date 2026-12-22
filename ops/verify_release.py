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
    yield from _inventory(Path(path).read_bytes())


def _inventory(raw):
    data = tomllib.loads(raw.decode("utf-8"))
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
            and _pinned_inventory(lock, pin)
        )
    except (OSError, KeyError, TypeError, ValueError, AttributeError):
        return False


def inventory_digest(lock):
    return _digest(sorted(inventory(lock)))


def _digest(entries):
    if not entries:
        raise ValueError("empty dependency inventory")
    return sha256("".join(f"{n}=={v}\n" for n, v in entries).encode()).hexdigest()


def _pinned_inventory(lock, pin):
    """Compare both pins against the same snapshot, including during an incident."""
    raw = Path(lock).read_bytes()
    if sha256(raw).hexdigest() != pin["lock"]:
        raise ValueError("lock differs")
    entries = sorted(_inventory(raw))
    if _digest(entries) != pin["inventory"]:
        raise ValueError("inventory differs")
    return entries


def _project_name(value):
    if not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9._-]*[a-zA-Z0-9])?", value):
        raise ValueError("invalid package name")
    return re.sub(r"[-_.]+", "-", value).lower()


def _version(value):
    """Only the pilot's numeric releases and .postN pins. Other forms need review."""
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)*(?:\.post[0-9]+)?", value):
        raise ValueError("unresolved version")
    release, _, post = value.partition(".post")
    parts = [int(n) for n in release.split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return parts, int(post) if post else None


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
        self._quarantined = False
        self._hold_time_unknown = False

    def check_advisory(self, name, version, at):
        """Check one exact Python version. No lookup result grants release rights."""
        try:
            project, release = _project_name(name), _version(version)
            if sha(self.binary) != self.pin["digest"]:
                raise ValueError("artifact differs")
            entries = _pinned_inventory(self.lock, self.pin)
            affected = any(
                _project_name(package) == project and _version(pin) == release
                for package, pin in entries
            )
            if not affected:
                return "no_match"
            result = "affected"
        except (OSError, KeyError, TypeError, ValueError, AttributeError):
            result = "unknown"

        # This candidate pins pre-incident reports. A retest requires fresh evidence.
        self._quarantined = True
        self.hold(f"dependency advisory: {result}", at, compromised=True)
        return result

    def _observe_time(self, now):
        """Retain the latest time and flag earlier events. A late hold still applies."""
        if self._latest is not None and now < self._latest:
            return True
        self._latest = now
        return False

    def hold(self, reason, at, *, compromised=False):
        self.compromised |= compromised
        try:
            now = utc(at)
        except (ValueError, TypeError, OverflowError):
            # A broken clock cannot cancel an incident or start a new recovery window.
            self._quarantined = True
            self._hold_time_unknown = True
            now = None
        else:
            self.since = min(self.since, now) if self.since else now
        self.events.append(
            {
                "at": now,
                "outcome": "hold",
                "digest": self.pin.get("digest"),
                "reason": reason,
                "time_unavailable": now is None,
                "out_of_order": self._observe_time(now) if now is not None else None,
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
        try:
            now = utc(at)
        except (ValueError, TypeError, OverflowError):
            now = None
        elapsed = None
        if now is not None and not self._hold_time_unknown:
            elapsed = (now - self.since).total_seconds() if self.since else 0
        out_of_order = self._observe_time(now) if now is not None else None
        allowed = (
            now is not None
            and not out_of_order
            and not self._quarantined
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
                "time_unavailable": now is None,
                "quarantined": self._quarantined,
                "missing_checks": [] if valid else _missing_checks(self.pin, record, reports),
                "verification_unavailable": evidence_available is not True,
                "elapsed_seconds": elapsed,
                "out_of_order": out_of_order,
                "within_hour": elapsed is not None and not out_of_order and 0 <= elapsed <= 3600,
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
