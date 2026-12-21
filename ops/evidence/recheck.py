"""Check an offline developer packet against a separately supplied manifest digest.

Read a Git tar archive on stdin without extracting files or running project code.
Integrity checks confer no release authority, regardless of the result.
"""

import hashlib
import json
import sys
import tarfile
import tempfile
import tomllib
from pathlib import Path

REPORTS = frozenset(
    {
        "advisories.json",
        "python.cdx.json",
        "secrets.json",
        "source.json",
        "terraform.json",
        "terraform-modules.tsv",
    }
)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(packages):
    rows = sorted((p["name"], p["version"]) for p in packages)
    require(rows and len(dict(rows)) == len(rows), "empty or ambiguous inventory")
    return digest("".join(f"{n}=={v}\n" for n, v in rows).encode())


def recheck(manifest, pin, stream):
    data = manifest.read_bytes()
    require(digest(data) == pin, "manifest digest differs")
    record = json.loads(data)
    require(record["schema"] == 1 and record["promotion"] == "HOLD", "unknown packet")
    require(record["hashAlgorithm"] == "SHA-256", "unknown digest")
    require(set(record["files"]) == REPORTS, "incomplete report list")
    reports = {}
    for name in sorted(REPORTS):
        raw = (manifest.parent / name).read_bytes()
        require(digest(raw) == record["files"][name], f"{name} digest differs")
        if name.endswith(".json"):
            reports[name] = json.loads(raw)
    require(reports["secrets.json"]["head"] == record["source"], "different history")
    with tempfile.TemporaryFile() as archive:
        while chunk := stream.read(1024 * 1024):
            archive.write(chunk)
        archive.seek(0)
        require(
            hashlib.file_digest(archive, "sha256").hexdigest() == record["digest"],
            "archive differs",
        )
        archive.seek(0)
        with tarfile.open(fileobj=archive, mode="r:") as tar:
            require(tar.pax_headers.get("comment") == record["source"], "different source")
            require(sum(m.isfile() for m in tar) == record["fileCount"], "file count differs")
            lock = tar.extractfile("uv.lock").read()
            tf_lock = tar.extractfile("terraform/.terraform.lock.hcl").read()
    require(digest(lock) == record["lock"], "different Python lock")
    require(digest(tf_lock) == record["terraformLock"], "different Terraform lock")
    packages = [
        p for p in tomllib.loads(lock.decode())["package"] if p["source"] != {"virtual": "."}
    ]
    for group in (
        packages,
        reports["python.cdx.json"]["components"],
        reports["advisories.json"]["requirements"],
    ):
        require(inventory(group) == record["inventory"], "different Python package set")
    return record["source"]


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python -I recheck.py MANIFEST EXPECTED_SHA256 < candidate.tar")
    try:
        revision = recheck(Path(sys.argv[1]), sys.argv[2], sys.stdin.buffer)
    except (ValueError, TypeError, KeyError, AttributeError, OSError, tarfile.TarError) as exc:
        sys.exit(f"Evidence check failed. {exc}")
    print(f"Matched {revision}. Developer evidence only. Release remains on hold.")
