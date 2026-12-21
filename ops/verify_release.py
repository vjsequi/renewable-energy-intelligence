"""Offline comparison against independently verified evidence. No deploy capability."""

import re
import tomllib
from hashlib import file_digest
from pathlib import Path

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
            and pin["builder"]
            and all(
                record[k] == pin[k] for k in ("source", "lock", "digest", "inventory", "builder")
            )
            and record["reviewer"] in reviewers
            and record["reviewer"] != pin["builder"]
            and record["approved"] is True
            and all(record["checks"][k] == "passed" for k in CHECKS)
            and sha(binary) == pin["digest"]
            and sha(lock) == pin["lock"]
        )
    except (OSError, KeyError, TypeError):
        return False


if __name__ == "__main__":
    for name, version in sorted(inventory("uv.lock")):
        print(f"{name}=={version}")
