"""Prepare a private, offline advisory review for the held a55de2c developer build.

Only dated observations for exact placements are attached. This command never
queries a provider, clears a component, or supplies an approval to the release gate.
"""

import argparse
import csv
import hashlib
import json
import sys
import tomllib
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "ops/evidence"
# Reviewed developer measurements. Never accept replacement pins from the input directory.
MANIFEST = "7643f49090dfc3a1593d049fbd8cbe0d76fe70d03727a50c3f3d8f1c1b55d573"
SUPPLIERS = "17e4bae1280ffb1aff5125b93cd4985909eeb2505ccaab05121010e1ea322ab0"
PATHS = "f61ae41c8f390ed821bd42f3d277d23553751459f665ce7c70776e0198e3a2af"


class Key(NamedTuple):
    ecosystem: str
    name: str
    version: str | None
    parent: str
    scope: str


def checked(path, digest):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular evidence file")
    with path.open("rb") as stream:
        raw = stream.read(1024 * 1024)
        if stream.read(1) or hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("evidence differs")
    return raw.decode("utf-8")


def reconcile(entries, historical):
    rows = []
    seen = set()
    for key, digest in entries:
        if key in seen:
            raise ValueError("ambiguous component")
        seen.add(key)
        rows.append({**key._asdict(), "digest": digest, "snapshot": historical.get(key)})
    if historical.keys() - seen:
        raise ValueError("unmatched snapshot entry")
    return rows


def supplier_entries(suppliers, paths):
    for doc in suppliers["documents"]:
        parent = doc["owner"]
        for ecosystem, name, version, scope, digest in doc["components"]:
            key = Key(ecosystem, name, version, parent, scope or "declared")
            yield key, f"sha256:{digest}" if digest else None
        for name, version in doc["tools"]:
            if name == "cargo-cyclonedx":
                yield Key("cargo", name, version, parent, "generator"), None
            else:
                ecosystem = "generic" if name == "cpython" else "pypi"
                yield Key(ecosystem, name, version, parent, "supplier-tool"), None
    for doc in paths["documents"]:
        name, version = doc["root"].split("@")
        yield Key("cargo", name, version, doc["owner"], "root"), None


def tool_entries(manifest):
    # Version output from the four measured Linux executables. The reader
    # never runs them. The interpreter digest is not an OpenSSL digest.
    tools = manifest["tools"]
    for name, version in [("git", "2.56.1"), ("node", "24.22.3"), ("uv", "0.13.9")]:
        yield Key("generic", name, version, "portfolio", "build-tool"), "sha256:" + tools[name]
    yield (
        Key("generic", "cpython", "3.12.14", "portfolio", "interpreter"),
        "sha256:" + tools["python"],
    )
    yield Key("generic", "openssl", "3.5.8", "cpython-3.12.14", "built-in"), None
    for label, digest in manifest["inputs"].items():
        name, version = label.rsplit("-", 1)
        yield Key("generic", name, version, "portfolio", "input"), "sha256:" + digest


def collect(suppliers, paths):
    manifest = json.loads(checked(EVIDENCE / "a55de2c/manifest.json", MANIFEST))
    saved = EVIDENCE / manifest["reuseFrom"]
    pins = manifest["files"]
    snapshot = json.loads(checked(saved / "advisories.json", pins["advisories.json"]))
    modules = checked(saved / "terraform-modules.tsv", pins["terraform-modules.tsv"])
    lock = tomllib.loads(checked(ROOT / "uv.lock", manifest["lock"]))
    if snapshot["dateUTC"] != manifest["advisorySnapshotUTC"]:
        raise ValueError("snapshot date differs")

    historical = {}
    for group, scope in [("requirements", "locked"), ("build", "build")]:
        for row in snapshot[group]:
            key = Key("pypi", row["name"], row["version"], "portfolio", scope)
            if key in historical:
                raise ValueError("duplicate snapshot entry")
            historical[key] = {"listed": len(row["vulns"])}

    # Derive requirements independently of the snapshot. A lock entry may
    # cover many wheels, so no single wheel digest represents the package.
    entries = [
        (Key("pypi", p["name"], p["version"], "portfolio", "locked"), None)
        for p in lock["package"]
        if "registry" in p["source"]
    ]
    helper = Key("pypi", "setuptools", "84.2.1", "portfolio", "build")
    entries.append((helper, "sha256:" + snapshot["setuptoolsWheel"]))
    entries.extend(
        supplier_entries(
            json.loads(checked(suppliers, SUPPLIERS)), json.loads(checked(paths, PATHS))
        )
    )
    entries.extend(tool_entries(manifest))
    lines = csv.reader(modules.splitlines(), delimiter="\t")
    next(lines)
    for binary, name, version, digest in lines:
        # Keep modified versions verbatim. A missing version is not a wildcard.
        key = Key("go", name, None if version == "UNKNOWN" else version, binary, "embedded")
        entries.append((key, None if digest == "NOT_EMBEDDED" else digest))

    return {
        "source": manifest["source"],
        "archive": manifest["digest"],
        "evidence": {"manifest": MANIFEST, "suppliers": SUPPLIERS, "cargoPaths": PATHS},
        "promotion": "HOLD",
        "currentAdvisoriesChecked": False,
        "snapshotDate": snapshot["dateUTC"],
        "snapshotSource": snapshot["source"],
        "components": reconcile(entries, historical),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suppliers", type=Path)
    parser.add_argument("paths", type=Path)
    args = parser.parse_args()
    try:
        report = collect(args.suppliers, args.paths)
    except (OSError, ValueError, KeyError, TypeError):
        sys.exit("HOLD. Cannot reconcile the advisory inventory.")
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))
