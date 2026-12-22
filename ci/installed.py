"""Compare two quiescent Linux uv environments without executing installed code."""

import argparse
import base64
import csv
import hashlib
import io
import json
import os
import re
import stat
import sys
import tomllib
from contextlib import contextmanager
from email.parser import BytesHeaderParser
from pathlib import Path

SITE = "lib/python3.12/site-packages"
LOCK = Path(__file__).resolve().parents[1] / "uv.lock"
PIN = "10e4ef45e44e493b0be3a591e2be59a1211141d0c1a77485a182ddd2e4858d1b"
LINKS = {"bin/python", "bin/python3", "bin/python3.12", "lib64"}
SCAFFOLD = {
    ".gitignore",
    ".lock",
    "CACHEDIR.TAG",
    "pyvenv.cfg",
    "bin/activate",
    "bin/activate.bat",
    "bin/activate.csh",
    "bin/activate.fish",
    "bin/activate.nu",
    "bin/activate.ps1",
    "bin/activate.xsh",
    "bin/activate_this.py",
    "bin/deactivate.bat",
    "bin/pydoc.bat",
}


class ComparisonError(ValueError):
    """A diagnostic with no path or package-controlled text."""


def require(ok, reason):
    if not ok:
        raise ComparisonError(reason)


def linux_pins():
    data = LOCK.read_bytes()
    require(hashlib.sha256(data).hexdigest() == PIN, "different uv.lock")
    # Only tzdata is conditional on Windows or Emscripten in this exact lock.
    pins = {
        (p["name"], p["version"])
        for p in tomllib.loads(data.decode())["package"]
        if p["name"] not in {"rei-portfolio", "tzdata"}
    }
    require(len(pins) == 118, "invalid Linux inventory")
    return pins


@contextmanager
def directory(path, parent=None):
    """Open each component separately so even an intermediate link cannot redirect us."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(".", flags, dir_fd=parent)
    try:
        for part in Path(path).parts:
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def walk(fd, prefix, metadata, measurements):
    yield prefix or ".", os.fstat(fd).st_mode, None
    names = os.listdir(fd)
    require(names, "unexpected empty directory")
    for name in sorted(names):
        path = prefix + name
        mode = os.stat(name, dir_fd=fd, follow_symlinks=False).st_mode
        if stat.S_ISDIR(mode):
            with directory(name, fd) as child:
                yield from walk(child, path + "/", metadata, measurements)
        elif stat.S_ISLNK(mode):
            yield path, mode, os.readlink(name, dir_fd=fd)
        else:
            require(stat.S_ISREG(mode), "unsupported file type")
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            with os.fdopen(os.open(name, flags, dir_fd=fd), "rb") as stream:
                if path == "pyvenv.cfg" or re.fullmatch(
                    re.escape(SITE) + r"/[^/]+\.dist-info/(METADATA|RECORD)", path
                ):
                    metadata[path] = stream.read()
                    digest = hashlib.sha256(metadata[path])
                else:
                    digest = hashlib.file_digest(stream, "sha256")
                if measurements is not None:
                    encoded = base64.urlsafe_b64encode(digest.digest()).decode().rstrip("=")
                    measurements[path] = (
                        "sha256=" + encoded,
                        str(os.fstat(stream.fileno()).st_size),
                    )
                yield path, mode, digest.hexdigest()


def snapshot(fd, pins, check_records):
    metadata = {}
    measurements = {} if check_records else None
    rows = sorted(walk(fd, "", metadata, measurements))
    checked = mismatches = 0
    disputed = set()
    files = {path for path, mode, _ in rows if stat.S_ISREG(mode)}
    links = {path for path, mode, _ in rows if stat.S_ISLNK(mode)}
    require(links == LINKS, "unexpected link inventory")
    require(b"version_info = 3.12.14" in metadata["pyvenv.cfg"].splitlines(), "wrong Python")
    packages, claims = [], set()
    for path, data in metadata.items():
        if not path.endswith("/METADATA"):
            continue
        headers = BytesHeaderParser().parsebytes(data)
        (name,) = headers.get_all("Name", [])
        (version,) = headers.get_all("Version", [])
        packages.append((re.sub(r"[-_.]+", "-", name).lower(), version))
        record = path.removesuffix("METADATA") + "RECORD"
        require(record in metadata, "missing distribution RECORD")
        owned = set()
        reader = csv.reader(io.StringIO(metadata[record].decode()), strict=True)
        for item, checksum, size in reader:
            # A RECORD name is only ever a key. Never open a path supplied by a package.
            if re.fullmatch(r"\.\./\.\./\.\./bin/[^/]+", item):
                target = item.removeprefix("../../../")
            else:
                require(not {"", ".", ".."}.intersection(item.split("/")), "unsafe RECORD path")
                target = f"{SITE}/{item}"
            require(target in files and target not in SCAFFOLD, "unresolved RECORD path")
            claims.add(target)
            if measurements is None:
                continue
            require(target not in owned, "duplicate RECORD row")
            owned.add(target)
            if target == record:
                require(not checksum and not size, "unexpected RECORD self claim")
                continue
            require(not target.endswith(".dist-info/RECORD"), "foreign RECORD claim")
            require(re.fullmatch(r"sha256=[a-zA-Z0-9_-]{43}", checksum), "invalid RECORD hash")
            require(re.fullmatch(r"0|[1-9][0-9]*", size), "invalid RECORD size")
            checked += 1
            if measurements[target] != (checksum, size):
                mismatches += 1
                disputed.add(target)
        if check_records:
            require({path, record} <= owned, "missing distribution metadata or RECORD self row")
    require(sorted(packages) == sorted(pins), "installed distribution set differs")
    require(files == claims | SCAFFOLD, "unclaimed or missing file")
    return rows, (checked, mismatches, len(disputed))


def compare(first, second, *, check_records=False):
    pins = linux_pins()
    with directory(first) as left, directory(second) as right:
        require(not os.path.samestat(os.fstat(left), os.fstat(right)), "same directory")
        a, left_counts = snapshot(left, pins, check_records)
        b, right_counts = snapshot(right, pins, check_records)
    require(a == b and left_counts == right_counts, "installed trees differ")
    checked, mismatches, disputed = left_counts
    encoded = json.dumps(a, separators=(",", ":"), ensure_ascii=True).encode()
    result = {
        "sha256": hashlib.sha256(encoded).hexdigest(),
        "files": sum(stat.S_ISREG(mode) for _, mode, _ in a),
        "directories": sum(stat.S_ISDIR(mode) for _, mode, _ in a),
        "symlinks": len(LINKS),
        "distributions": len(pins),
        "recordHashesVerified": check_records and mismatches == 0,
        "promotion": "HOLD",
    }
    if check_records:
        result.update(
            recordClaimsPerTree=checked,
            mismatchedClaimsPerTree=mismatches,
            mismatchedPathsPerTree=disputed,
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first")
    parser.add_argument("second")
    parser.add_argument(
        "--check-records",
        action="store_true",
        help="Also require each distribution's file hashes and sizes to match both trees.",
    )
    args = parser.parse_args()
    try:
        report = compare(args.first, args.second, check_records=args.check_records)
        print(json.dumps(report, sort_keys=True))
        if args.check_records and not report["recordHashesVerified"]:
            sys.exit("HOLD. Installed files disagree with distribution RECORD claims.")
    except ComparisonError as exc:
        sys.exit(f"HOLD. Comparison failed. {exc}")
    except (OSError, KeyError, ValueError, csv.Error, RecursionError):
        sys.exit("HOLD. Unable to read the installation or parse its metadata.")
