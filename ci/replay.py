#!/usr/bin/env python3
"""Reproduce the isolated Stage 5 source export. A match always retains the hold."""

import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKET = ROOT / "ops/evidence/7b20d84/manifest.json"
CHECKER = PACKET.parents[1] / "recheck.py"
SOURCE = "7b20d847eb271fa5419cb16ff5509d2c4a37ee89"
MANIFEST = "0e1dd65fed1aac3c3578e02d83dfc8dd1ffc183fef7cc7b72f56656916579aa0"
CHECKER_SHA256 = "8f903a4cf5bd0088afda53ff728b28e780f2d2c7be6a1e4204bfb39bf660f8ea"
# Developer measurements for this Linux amd64 replay. Origin authentication is separate.
TOOLS = {
    "git": ("2.56.1", "64873200c15dcbcdfa54d9831b8b336bb57da7e661141b7f9ea04b6fe7f14515"),
    "uv": ("0.13.9", "b73acdf73b96c3ac9e56d2fa933427b3ee6a901e3cce6ba1e3ecb3f91ca0d86a"),
    "python": ("3.12.14", "fa67443527ed9647f760d807e2a38f26340757123e643c4639cf273ed15d5ea7"),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(record):
    return (json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def tool(name):
    executable = sys.executable if name == "python" else shutil.which(name)
    require(executable, f"missing {name}")
    path = Path(executable).resolve(strict=True)
    with path.open("rb") as binary:
        require(
            hashlib.file_digest(binary, "sha256").hexdigest() == TOOLS[name][1],
            f"{name} binary differs",
        )
    return path


def run(step, command, home, *, cwd=ROOT, data=b""):
    env = {
        "HOME": str(home),
        "TMPDIR": str(home),
        "LC_ALL": "C",
        "TZ": "UTC",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ATTR_NOSYSTEM": "1",
        "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_ALLOW_PROTOCOL": "",
        "GIT_TERMINAL_PROMPT": "0",
    }
    result = subprocess.run(
        command, check=False, cwd=cwd, env=env, input=data, capture_output=True, timeout=30
    )
    # Do not echo arbitrary subprocess diagnostics or environment details.
    require(result.returncode == 0, f"{step} failed with status {result.returncode}")
    return result.stdout


def export_sbom(archive, home):
    # Read only these two regular inputs, after packet and archive verification.
    project = home / "project"
    project.mkdir()
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
        for name in ("pyproject.toml", "uv.lock"):
            require(tar.getmember(name).isfile(), "unexpected project input")
            (project / name).write_bytes(tar.extractfile(name).read())
    raw = run(
        "SBOM export",
        [
            tool("uv"),
            "export",
            "--offline",
            "--frozen",
            "--no-cache",
            "--no-config",
            "--no-python-downloads",
            "--group",
            "analytics",
            "--format",
            "cyclonedx1.5",
            "--preview-features",
            "sbom-export",
        ],
        home,
        cwd=project,
    )
    graph = json.loads(raw)
    del graph["serialNumber"], graph["metadata"]["timestamp"]
    return encode(graph)


def reconcile(archive, sbom):
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
        lock = tomllib.loads(tar.extractfile("uv.lock").read().decode())
    locked = set()
    for package in lock["package"]:
        if package["source"] == {"virtual": "."}:
            continue
        require(package["source"] == {"registry": "https://pypi.org/simple"}, "registry differs")
        for item in package.get("wheels", []) + ([package["sdist"]] if "sdist" in package else []):
            require(item["url"].startswith("https://files.pythonhosted.org/"), "origin differs")
            locked.add((package["name"], package["version"], item["url"], item["hash"]))

    graph = json.loads(sbom)
    distributions = {
        (p["name"], p["version"], ref["url"], "sha256:" + h["content"])
        for p in graph["components"]
        for ref in p["externalReferences"]
        for h in ref["hashes"]
        if h["alg"] == "SHA-256"
    }
    require(distributions == locked and locked, "SBOM distributions differ")
    root = graph["metadata"]["component"]["bom-ref"]
    (direct,) = [len(d["dependsOn"]) for d in graph["dependencies"] if d["ref"] == root]
    return {
        "direct": direct,
        "transitive": len(graph["components"]) - direct,
        "distributions": len(locked),
    }


def replay(mode, output, pin):
    raw = PACKET.read_bytes()
    require(pin == MANIFEST == digest(raw), "manifest digest differs")
    require(digest(CHECKER.read_bytes()) == CHECKER_SHA256, "checker differs")
    packet = json.loads(raw)
    require(packet["source"] == SOURCE and packet["target"] == "isolated-test", "wrong candidate")
    build = mode == "build"
    if not build:
        names = {"source.tar", "python.cdx.json", "review.json"}
        require(
            not output.is_symlink() and {p.name for p in output.iterdir()} == names,
            "unexpected bundle contents",
        )
        for path in output.iterdir():
            require(not path.is_symlink() and path.is_file(), "expected regular file")

    with tempfile.TemporaryDirectory() as temp:
        home = Path(temp)
        if build:
            tool("python")
            archive = run(
                "Git archive",
                [
                    tool("git"),
                    "-c",
                    "tar.umask=0002",
                    "archive",
                    "--format=tar",
                    SOURCE,
                    "--",
                    *packet["paths"],
                ],
                home,
            )
        else:
            archive = (output / "source.tar").read_bytes()
        run(
            "evidence packet verification",
            [sys.executable, "-I", "-S", CHECKER, PACKET, pin],
            home,
            data=archive,
        )
        sbom = export_sbom(archive, home) if build else (output / "python.cdx.json").read_bytes()
    require(digest(sbom) == packet["files"]["python.cdx.json"], "SBOM digest differs")
    review = encode(
        {
            "source": SOURCE,
            "target": packet["target"],
            "digest": digest(archive),
            "manifestSha256": pin,
            "checkerSha256": CHECKER_SHA256,
            "recipeSha256": digest(Path(__file__).read_bytes()),
            "tools": {name: {"version": v, "sha256": h} for name, (v, h) in TOOLS.items()},
            "lock": packet["lock"],
            "terraformLock": packet["terraformLock"],
            "inventory": packet["inventory"],
            "python": reconcile(archive, sbom),
            "files": packet["files"],
            "scansRefreshed": False,
            "authenticatedBuilder": False,
            "approved": False,
            "promotion": "HOLD",
        }
    )
    if build:
        output.mkdir(mode=0o700)
        (output / "source.tar").write_bytes(archive)
        (output / "python.cdx.json").write_bytes(sbom)
        (output / "review.json").write_bytes(review)
    else:
        require((output / "review.json").read_bytes() == review, "review differs")
    print(f"{SOURCE} source.tar SHA-256 {digest(archive)}")
    print(f"python.cdx.json SHA-256 {digest(sbom)}")
    print(f"review.json SHA-256 {digest(review)}")
    print("HOLD. Developer replay only. No authenticated builder or approval.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["build", "verify"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    try:
        replay(args.mode, args.output, args.manifest_sha256)
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        tarfile.TarError,
        subprocess.TimeoutExpired,
    ) as exc:
        sys.exit(f"HOLD. Replay failed. {exc}")
