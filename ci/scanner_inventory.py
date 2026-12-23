"""Read embedded Go records in the three held a55de2c scanner binaries offline.

This reports developer measurements only. It never executes a supplied tool.
"""

import argparse
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / "ops/evidence/a55de2c/manifest.json"
MANIFEST_SHA256 = "7643f49090dfc3a1593d049fbd8cbe0d76fe70d03727a50c3f3d8f1c1b55d573"
# SHA-256 of the unframed module text measured separately from .go.buildinfo.
METADATA = {
    "tflint-0.66.0": "90b41b5402013e46f561131ca40b89f88548e78346e1a60f978cc3f66058d4c4",
    "google-ruleset-0.41.0": "649f840585f5a094455247113965cf57a1cd50e1a672775bf3195e467a0feaa9",
    "gitleaks-8.28.0": "ff907fd97cd43cc14bb5fc09e08b5ade0d97e3080592c9998bf25366f2655d01",
}
# Separate developer extraction from the three archived tools, including parent labels.
DEPENDENCIES_SHA256 = "3da79e5e234a4d53c5db31735791401c559dd9016dc149ee56600b28e769cc1c"
# The pinned Linux amd64 builds use inline strings and Go's module delimiters.
MAGIC = b"\xff Go buildinf:"
HEADER = MAGIC + b"\x08\x02" + bytes(16)
START = bytes.fromhex("3077af0c9274080241e1c107e6d618e6")
END = bytes.fromhex("f932433186182072008242104116d8f2")


def verified(path, digest, limit):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular file")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("file differs from measurement")
    return data


def manifest():
    return json.loads(verified(MANIFEST, MANIFEST_SHA256, 1024 * 1024))


def segment(data, offset):
    """Read one unsigned length-prefixed Go string, bounded to the held format."""
    length = 0
    for i, byte in enumerate(data[offset : offset + 3]):
        length |= (byte & 127) << (7 * i)
        if byte < 128:
            start = offset + i + 1
            if (i and not byte) or start + length > len(data):
                break
            return data[start : start + length], start + length
    raise ValueError("invalid length")


def module(name, version, digest, *, main):
    if not name or not version:
        raise ValueError("missing module identity")
    if digest:
        if not digest.startswith("h1:") or len(base64.b64decode(digest[3:], validate=True)) != 32:
            raise ValueError("invalid Go checksum")
    elif not main and version != "(devel)":
        raise ValueError("missing versioned dependency checksum")
    return {"name": name, "version": version, "digest": digest or None}


def records(body):
    entry = main = None
    deps = {}
    settings = {}
    for line in body.decode("utf-8").splitlines():
        match line.split("\t"):
            case ["path", path] if entry is None:
                entry = path
            case ["mod", name, version, digest] if main is None:
                main = module(name, version, digest, main=True)
            case ["dep", name, version, digest] if name not in deps:
                deps[name] = module(name, version, digest, main=False)
            case ["build", option]:
                key, sep, value = option.partition("=")
                if not key or not sep or key in settings:
                    raise ValueError("invalid build option")
                settings[key] = value
            case _:
                # No replacement rows in these tools. Never skip a replacement.
                raise ValueError("unsupported or repeated record")
    if not entry or not deps or (main is None and entry != "command-line-arguments"):
        raise ValueError("missing build information")
    modified = settings.get("vcs.modified")
    revision = settings.get("vcs.revision")
    if modified not in (None, "true", "false") or (
        revision is not None and not re.fullmatch("[0-9a-f]{40}", revision)
    ):
        raise ValueError("invalid revision information")
    return {
        "entryPoint": entry,
        "main": main,
        "modified": None if modified is None else modified == "true",
        "revision": revision,
        "dependencies": list(deps.values()),
    }


def decode(data, digest):
    # Both copies of the module text have the same delimiters. Only the
    # build information header identifies the copy paired with the Go version.
    offset = data.find(MAGIC)
    if offset < 0 or offset % 16 or not data.startswith(HEADER, offset) or data.count(MAGIC) != 1:
        raise ValueError("unsupported build header")
    compiler, cursor = segment(data, offset + len(HEADER))
    frame, _ = segment(data, cursor)
    if not re.fullmatch(rb"go1\.\d+\.\d+", compiler) or not (
        frame.startswith(START) and frame.endswith(END)
    ):
        raise ValueError("unsupported build strings")
    body = frame[len(START) : -len(END)]
    if hashlib.sha256(body).hexdigest() != digest:
        raise ValueError("module metadata differs")
    return {"goVersion": compiler.decode("ascii"), "metadataSha256": digest, **records(body)}


def collect(tflint, ruleset, gitleaks):
    frozen = manifest()
    tools = {}
    paths = {"tflint-0.66.0": tflint, "google-ruleset-0.41.0": ruleset, "gitleaks-8.28.0": gitleaks}
    for label, path in paths.items():
        digest = frozen["inputs"][label]
        details = decode(verified(path, digest, 64 * 1024 * 1024), METADATA[label])
        tools[label] = {"binarySha256": digest, **details}
    rows = sorted(
        [label, dep["name"], dep["version"], dep["digest"]]
        for label, tool in tools.items()
        for dep in tool["dependencies"]
    )
    reference = (json.dumps(rows, separators=(",", ":")) + "\n").encode()
    if hashlib.sha256(reference).hexdigest() != DEPENDENCIES_SHA256:
        raise ValueError("extracted dependencies differ from reference")
    return {
        "dependenciesSha256": DEPENDENCIES_SHA256,
        "source": frozen["source"],
        "archive": frozen["digest"],
        "manifestSha256": MANIFEST_SHA256,
        "promotion": "HOLD",
        "currentAdvisoriesChecked": False,
        "tools": tools,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("tflint", "ruleset", "gitleaks"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    try:
        report = collect(args.tflint, args.ruleset, args.gitleaks)
    except (OSError, ValueError, KeyError, TypeError):
        sys.exit("HOLD. Cannot verify scanner inventory.")
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))
