"""Summarize the reviewed Linux wheel SBOMs offline without importing the installation."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

# Developer measurements for the six CycloneDX documents in this Linux install.
# Review new inputs separately. Never derive pins from the directory being checked.
PINS = {
    "cryptography-51.0.1.dist-info/sboms/cryptography-rust.cyclonedx.json": "4dacfffde867539e38f842d173ba0c2a23cbd31dd38d9c5b05fe2841f25eb37f",
    "cryptography-51.0.1.dist-info/sboms/sbom.json": "ab945da31f1bf46a8207c8293b1d7f088759228ba482bfc5ce36ca72dd56e552",
    "platformdirs-4.16.0.dist-info/sboms/platformdirs.cdx.json": "859dec240635d06fdbba69a5960fa527a19b2c8c8f24cc92e703d0ddcbbdf1df",
    "pydantic_core-2.50.5.dist-info/sboms/pydantic-core.cyclonedx.json": "5561ce3d6e8d2e07d202908fb0f713bc7e18dc2c141a14560bda955e01098850",
    "rpds_py-2026.9.1.dist-info/sboms/rpds-py.cyclonedx.json": "0c8885a9d45f3c9280aeb1e06701077036748b22bd6e3a4201fe09e6b73f99b5",
    "ruff-0.17.8.dist-info/sboms/ruff.cyclonedx.json": "5ff4e89d42e97b75e770e780b38071a5ef7d7d2d921130e0e07a27f86a055c48",
}


def summarize(document):
    """Discard file URLs, workspace paths, authors and other supplier metadata."""
    tools = document.get("metadata", {}).get("tools", [])
    if isinstance(tools, dict):
        tools = tools["components"]
    components = []
    for item in document.get("components", []):
        hashes = {entry["alg"]: entry["content"] for entry in item.get("hashes", [])}
        ecosystem = item["purl"].split("/", 1)[0].removeprefix("pkg:")
        components.append(
            [ecosystem, item["name"], item["version"], item.get("scope"), hashes.get("SHA-256")]
        )
    return {
        "components": sorted(components),
        "tools": sorted([item["name"], item["version"]] for item in tools),
    }


def collect(site):
    """Read only a quiescent, separately checked site-packages tree."""
    site = site.absolute()
    if site.resolve(strict=True) != site:
        raise ValueError("unexpected site path")
    found = set()
    for directory in site.glob("*.dist-info"):
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError("unexpected distribution directory")
        folder = directory / "sboms"
        if folder.is_symlink():
            raise ValueError("linked inventory")
        if folder.exists():
            for file in folder.iterdir():
                if file.is_symlink() or not file.is_file():
                    raise ValueError("unexpected inventory entry")
                found.add(file.relative_to(site).as_posix())
    if found != PINS.keys():
        raise ValueError("supplier document set differs")

    documents = []
    for rel, pin in sorted(PINS.items()):
        file = site / rel
        with file.open("rb") as stream:
            raw = stream.read(1024 * 1024)
        if hashlib.sha256(raw).hexdigest() != pin or file.stat().st_size != len(raw):
            raise ValueError("supplier document differs")
        documents.append(
            {
                "owner": rel.split(".dist-info/", 1)[0],
                "document": file.name,
                "sha256": pin,
                **summarize(json.loads(raw)),
            }
        )
    return {"promotion": "HOLD", "advisoriesChecked": False, "documents": documents}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    try:
        report = collect(parser.parse_args().site)
    except (OSError, ValueError, RuntimeError):
        sys.exit("HOLD. Cannot reconcile the pinned supplier documents.")
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))
