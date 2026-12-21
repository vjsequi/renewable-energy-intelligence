"""Offline comparison against independently verified evidence. No deploy capability."""

import re
import tomllib
from hashlib import file_digest, sha256
from pathlib import Path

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


def verify(binary, lock, pin, record, reviewers):
    """Caller supplies an authenticated review and independently trusted candidate pin."""
    try:
        if not all(re.fullmatch(r"[a-f0-9]{64}", pin[k]) for k in ("digest", "inventory", "lock")):
            return False
        return bool(
            re.fullmatch(r"[a-f0-9]{40}", pin["source"])
            and all(isinstance(pin[k], str) and pin[k].strip() for k in ("builder", "target"))
            and isinstance(record["reviewer"], str)
            and record["reviewer"].strip()
            and all(
                record[k] == pin[k]
                for k in ("source", "lock", "digest", "inventory", "builder", "target")
            )
            and record["reviewer"] in reviewers
            and record["reviewer"] != pin["builder"]
            and record["approved"] is True
            and all(record["checks"][k] == "passed" for k in CHECKS)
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
        self.pin = dict(pin)
        self.reviewers = frozenset(reviewers)
        self.owner = owner
        self.events = []
        self.since = None
        self.compromised = False

    def hold(self, reason, at, *, compromised=False):
        now = utc(at)
        self.since = min(self.since, now) if self.since else now
        self.compromised |= compromised
        self.events.append({"at": now, "outcome": "hold", "reason": reason})

    def verify(
        self, record, at, *, current_grants, settings_verified, evidence_available, owner=None
    ):
        now = utc(at)
        elapsed = (now - self.since).total_seconds() if self.since else 0
        allowed = (
            elapsed >= 0
            and current_grants is True
            and settings_verified is True
            and evidence_available is True
            and isinstance(record, dict)
        )
        if self.compromised:
            allowed = (
                allowed
                and bool(self.owner)
                and owner == self.owner
                and owner not in (self.pin.get("builder"), record.get("reviewer"))
            )
        try:
            valid = bool(
                allowed and verify(self.binary, self.lock, self.pin, record, self.reviewers)
            )
        except (ValueError, TypeError, OSError, KeyError):
            valid = False
        self.events.append(
            {
                "at": now,
                "outcome": "verified" if valid else "denied",
                "elapsed_seconds": elapsed,
                "within_hour": 0 <= elapsed <= 3600,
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
