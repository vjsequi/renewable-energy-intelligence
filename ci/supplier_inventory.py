"""Summarize the reviewed Linux wheel SBOMs offline without importing the installation."""

import argparse
import hashlib
import json
import posixpath
import re
import sys
from collections import deque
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


def cargo_identity(item, base, *, root):
    """Cross-check Cargo's two identifiers as text. Never open a supplier URI."""
    name, version = item["name"], item["version"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name) or not re.fullmatch(r"[A-Za-z0-9.+-]+", version):
        raise ValueError("invalid Cargo identity")
    label = f"{name}@{version}"
    url, _, query = item["purl"].partition("?")
    ref, _, suffix = item["bom-ref"].partition("#")
    if url != f"pkg:cargo/{label}" or item["scope"] not in {"required", "excluded"}:
        raise ValueError("inconsistent package identity or scope")

    # The four pinned documents use a local workspace or the crates.io index.
    hashes = item.get("hashes", [])
    if ref == "registry+https://github.com/rust-lang/crates.io-index":
        if (
            suffix != label
            or query
            or len(hashes) != 1
            or hashes[0]["alg"] != "SHA-256"
            or not re.fullmatch("[a-f0-9]{64}", hashes[0]["content"])
        ):
            raise ValueError("registry identity or digest differs")
        return label, False

    prefix = "download_url=file://"
    relative = query.removeprefix(prefix)
    locations = {"."} if root else {name, f"../{name}"}
    if (
        not query.startswith(prefix)
        or relative not in locations
        or suffix not in {label, version}
        or hashes
        or ref != "path+file://" + posixpath.normpath(posixpath.join(base, relative))
    ):
        raise ValueError("local Cargo references disagree")
    return label, True


def cargo_graph(document):
    """Report one reproducible, shortest dependency chain per missing component hash."""
    metadata = document["metadata"]
    root = metadata["component"]
    first = root["bom-ref"]
    base = first.partition("#")[0].removeprefix("path+file://")
    targets = [
        p["value"]
        for p in metadata["properties"]
        if p["name"] == "cdx:rustc:sbom:target:all_targets"
    ]
    if targets != ["true"] or not base.startswith("/") or root["scope"] != "required":
        raise ValueError("unknown Cargo root or target coverage")

    labels, scopes, local = {}, {}, set()
    for item in [root, *document["components"]]:
        ref = item["bom-ref"]
        label, path_based = cargo_identity(item, base, root=item is root)
        if ref in labels or label in labels.values():
            raise ValueError("ambiguous Cargo node")
        labels[ref] = label
        scopes[ref] = item["scope"]
        if path_based:
            local.add(ref)

    edges = {}
    for row in document["dependencies"]:
        ref, children = row["ref"], row.get("dependsOn", [])
        if (
            ref in edges
            or len(set(children)) != len(children)
            or not set(children) <= labels.keys()
        ):
            raise ValueError("duplicate or unknown Cargo reference")
        edges[ref] = sorted(children, key=labels.get)
    if edges.keys() != labels.keys():
        raise ValueError("missing or extra Cargo dependency row")

    # A required path must not rely on traversal through an excluded component.
    paths = {first: [labels[first]]}
    queue = deque([first])
    while queue:
        parent = queue.popleft()
        for child in edges[parent]:
            if scopes[parent] == "excluded" and scopes[child] == "required":
                continue
            if child not in paths:
                paths[child] = [*paths[parent], labels[child]]
                queue.append(child)
    if paths.keys() != labels.keys():
        raise ValueError("unreachable Cargo dependency")

    return {
        "root": labels[first],
        "allTargets": True,
        "edges": sum(map(len, edges.values())),
        "registryRows": len(labels) - len(local),
        "missingHashes": [
            {"scope": scopes[r], "chain": paths[r]} for r in sorted(local - {first}, key=labels.get)
        ],
    }


def collect(site, *, cargo_paths=False):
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
    report = cargo_graph if cargo_paths else summarize
    for rel, pin in sorted(PINS.items()):
        file = site / rel
        with file.open("rb") as stream:
            raw = stream.read(1024 * 1024)
        if hashlib.sha256(raw).hexdigest() != pin or file.stat().st_size != len(raw):
            raise ValueError("supplier document differs")
        # Check every pin even when the requested report covers only the four Cargo graphs.
        if cargo_paths and not file.name.endswith(".cyclonedx.json"):
            continue
        documents.append(
            {
                "owner": rel.split(".dist-info/", 1)[0],
                "document": file.name,
                "sha256": pin,
                **report(json.loads(raw)),
            }
        )
    return {"promotion": "HOLD", "advisoriesChecked": False, "documents": documents}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument(
        "--cargo-paths", action="store_true", help="trace unchecksummed Cargo dependencies"
    )
    args = parser.parse_args()
    try:
        report = collect(args.site, cargo_paths=args.cargo_paths)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError):
        sys.exit("HOLD. Cannot reconcile the pinned supplier documents.")
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))
