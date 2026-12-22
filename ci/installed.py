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
ADAPTERS = f"{SITE}/_rei_layers/adapters"
DUCKDB = f"{SITE}/_rei_layers/duckdb"
LAYER_FOR = {"dbt-adapters": ADAPTERS, "dbt-bigquery": ADAPTERS, "dbt-duckdb": DUCKDB}
LAYER_PATHS = f"{SITE}/rei-adapters.pth"
NAMESPACE = f"{SITE}/google_cloud_aiplatform-2.13.0-py3.12-nspkg.pth"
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
                    re.escape(SITE)
                    + r"/(?:_rei_layers/(?:adapters|duckdb)/)?[^/]+\.dist-info/(METADATA|RECORD)",
                    path,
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


def split_scaffold(rows, config):
    """Validate the exact trial search paths as data. Never evaluate a path file."""
    settings = [
        line.lower().strip()
        for line in config.splitlines()
        if line.strip().lower().split(b"=", 1)[0].strip() == b"include-system-site-packages"
    ]
    require(settings == [b"include-system-site-packages = false"], "unexpected site configuration")
    expected = {
        LAYER_PATHS: hashlib.sha256(b"_rei_layers/adapters\n_rei_layers/duckdb\n").hexdigest(),
        f"{ADAPTERS}/.lock": hashlib.sha256(b"").hexdigest(),
        f"{DUCKDB}/.lock": hashlib.sha256(b"").hexdigest(),
    }
    for path, _, digest in rows:
        if path in expected:
            require(digest == expected[path], "different trial layout")
        elif path == NAMESPACE:
            require(
                digest == "0bded1b6ecfa60ab0904e857e7061834fb4662d935dfa0d565f916dcf1482f22",
                "different namespace path file",
            )
        elif path.endswith(".pth"):
            raise ComparisonError("unexpected path file")
    return SCAFFOLD.union(expected)


def snapshot(fd, pins, check_records, split_dbt, *, metadata=None):
    if metadata is None:
        metadata = {}
    measurements = {} if check_records else None
    rows = sorted(walk(fd, "", metadata, measurements))
    checked = mismatches = 0
    disputed = set()
    files = {path for path, mode, _ in rows if stat.S_ISREG(mode)}
    links = {path for path, mode, _ in rows if stat.S_ISLNK(mode)}
    require(links == LINKS, "unexpected link inventory")
    require(b"version_info = 3.12.14" in metadata["pyvenv.cfg"].splitlines(), "wrong Python")
    scaffold = split_scaffold(rows, metadata["pyvenv.cfg"]) if split_dbt else SCAFFOLD
    packages, claims = [], set()
    for path, data in metadata.items():
        if not path.endswith("/METADATA"):
            continue
        headers = BytesHeaderParser().parsebytes(data)
        (name,) = headers.get_all("Name", [])
        (version,) = headers.get_all("Version", [])
        package = re.sub(r"[-_.]+", "-", name).lower()
        packages.append((package, version))
        root = LAYER_FOR.get(package, SITE) if split_dbt else SITE
        require(Path(path).parent.parent.as_posix() == root, "distribution in unexpected root")
        folder = Path(path).parent.name
        if split_dbt:
            expected = f"{package.replace('-', '_')}-{version}.dist-info"
            require(folder == expected, "distribution directory differs from metadata")
        record = path.removesuffix("METADATA") + "RECORD"
        require(record in metadata, "missing distribution RECORD")
        owned = set()
        reader = csv.reader(io.StringIO(metadata[record].decode()), strict=True)
        for item, checksum, size in reader:
            # A RECORD name is only ever a key. Never open a path supplied by a package.
            if re.fullmatch(r"\.\./\.\./\.\./bin/[^/]+", item):
                require(root == SITE, "nested launcher claim")
                target = item.removeprefix("../../../")
            else:
                require(not {"", ".", ".."}.intersection(item.split("/")), "unsafe RECORD path")
                require(not split_dbt or not item.startswith("_rei_layers/"), "cross-root claim")
                if root != SITE:
                    require(item.startswith(("dbt/", f"{folder}/")), "unexpected nested package")
                target = f"{root}/{item}"
            require(target in files and target not in scaffold, "unresolved RECORD path")
            if split_dbt:
                require(target not in claims, "multiple physical owners")
                if target == NAMESPACE:
                    require(package == "google-cloud-aiplatform", "unexpected namespace owner")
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
    require(files == claims | scaffold, "unclaimed or missing file")
    return rows, (checked, mismatches, len(disputed))


def fingerprint(rows):
    encoded = json.dumps(rows, separators=(",", ":"), ensure_ascii=True).encode()
    return hashlib.sha256(encoded).hexdigest()


def verify_relocation(rows, metadata, pins, targets):
    """Derive the only allowed output from verified inputs, never from the output RECORDs."""
    moves = {}
    for package, version in pins:
        if package in LAYER_FOR:
            folder = f"{package.replace('-', '_')}-{version}.dist-info"
            layer = LAYER_FOR[package]
            moves[f"{layer}/{folder}"] = (layer, folder)
    expected = []
    prefixed = 0
    for path, mode, value in rows:
        # Include the metadata directories themselves, their modes and all descendants.
        for old, (layer, folder) in moves.items():
            if path != old and not path.startswith(old + "/"):
                continue
            if path == old + "/RECORD":
                prefix = layer.removeprefix(SITE + "/").encode() + b"/"
                digest = hashlib.sha256()
                for line in metadata[path].splitlines(keepends=True):
                    # These three pinned records use plain, unquoted paths exclusively.
                    require(b'"' not in line, "unexpected relocation record")
                    if line.startswith(b"dbt/"):
                        digest.update(prefix)
                        prefixed += 1
                    else:
                        require(line.startswith(folder.encode() + b"/"), "unexpected recorded path")
                    digest.update(line)
                value = digest.hexdigest()
            path = SITE + path.removeprefix(layer)
            break
        expected.append((path, mode, value))
    expected.sort()
    with directory(targets[0]) as left, directory(targets[1]) as right:
        require(not os.path.samestat(os.fstat(left), os.fstat(right)), "same output directory")
        for fd in (left, right):
            require(sorted(walk(fd, "", {}, None)) == expected, "unexpected relocation output")
    return {"sha256": fingerprint(expected), "prefixedPaths": prefixed}


def compare(first, second, *, check_records=False, split_dbt=False, relocated=None):
    require(not relocated or split_dbt, "relocation requires --split-dbt")
    require(not split_dbt or check_records, "split layout requires --check-records")
    pins = linux_pins()
    metadata = {}
    with directory(first) as left, directory(second) as right:
        require(not os.path.samestat(os.fstat(left), os.fstat(right)), "same directory")
        a, left_counts = snapshot(left, pins, check_records, split_dbt, metadata=metadata)
        b, right_counts = snapshot(right, pins, check_records, split_dbt)
    require(a == b and left_counts == right_counts, "installed trees differ")
    checked, mismatches, disputed = left_counts
    result = {
        "sha256": fingerprint(a),
        "files": sum(stat.S_ISREG(mode) for _, mode, _ in a),
        "directories": sum(stat.S_ISDIR(mode) for _, mode, _ in a),
        "symlinks": len(LINKS),
        "distributions": len(pins),
        "recordHashesVerified": check_records and mismatches == 0,
        "promotion": "HOLD",
    }
    if split_dbt:
        result["layout"] = "split-dbt"
    if check_records:
        result.update(
            recordClaimsPerTree=checked,
            mismatchedClaimsPerTree=mismatches,
            mismatchedPathsPerTree=disputed,
        )
    if relocated:
        require(not mismatches, "original record mismatch")
        result["relocated"] = verify_relocation(a, metadata, pins, relocated)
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
    parser.add_argument(
        "--split-dbt",
        action="store_true",
        help="Check the three fixed trial roots with --check-records. Never auto-detect.",
    )
    parser.add_argument(
        "--relocated",
        nargs=2,
        metavar=("OUTPUT1", "OUTPUT2"),
        help="Also compare two copies with only the three dbt metadata directories relocated.",
    )
    args = parser.parse_args()
    try:
        report = compare(
            args.first,
            args.second,
            check_records=args.check_records,
            split_dbt=args.split_dbt,
            relocated=args.relocated,
        )
        print(json.dumps(report, sort_keys=True))
        if args.check_records and not report["recordHashesVerified"]:
            sys.exit("HOLD. Installed files disagree with distribution RECORD claims.")
    except ComparisonError as exc:
        sys.exit(f"HOLD. Comparison failed. {exc}")
    except (OSError, KeyError, ValueError, csv.Error, RecursionError):
        sys.exit("HOLD. Unable to read the installation or parse its metadata.")
