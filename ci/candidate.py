"""Measure and test a reviewed source export. No release authority or network access needed."""

import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ci import replay
from ci.replay import digest, require, run

ROOT = replay.ROOT
RECIPE_FILES = ("ci/candidate.py", "ci/replay.py", ".github/workflows/rei-ci.yml")
REPORT_LIMIT = 65536
PATHS = (
    "analytics",
    "clients",
    "collectors",
    "config",
    "ops",
    "services",
    "simulator",
    "terraform",
    "pyproject.toml",
    "uv.lock",
)
PINS = {
    "pyproject.toml": "00eea8c3d5f80b55d7768dc5ea638c6a8c64ab6476ea465d28f5d1b0b6ff49e9",
    "uv.lock": "10e4ef45e44e493b0be3a591e2be59a1211141d0c1a77485a182ddd2e4858d1b",
    "terraform/.terraform.lock.hcl": "eed49f8986ec77bed909ea4f64304bb38e66168f62d259d316699d2dfc852390",
}
INVENTORY = "911419f687b52c156f32dbc331c44e3ccc0ffb40761dbe4408629821735fa5d3"
SBOM = "1cb32e3a2279cfe4d9fbdc49095ff6f9ed885d723b76133d9ab7bfcfed1c4f1d"


def dashboard_count(tap):
    for name in ("tests", "pass", "fail", "skipped", "todo", "cancelled"):
        expected = "26" if name in ("tests", "pass") else "0"
        rows = re.findall(rf"^# {name} (.*)$", tap, re.MULTILINE)
        require(rows == [expected], "dashboard coverage changed")
    return 26


def unpack(raw, revision, dest):
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        require(archive.pax_headers.get("comment") == revision, "revision differs")
        for entry in archive:
            require(entry.isdir() or entry.isfile(), "unexpected archive entry")
            require(not (dest / entry.name).is_file(), "overlapping inputs")
            archive.extract(entry, path=dest, filter="data")


def recipe(read_blob):
    measured = {}
    for path in RECIPE_FILES:
        source = ROOT / path
        raw = read_blob(path)
        require(not source.is_symlink() and source.read_bytes() == raw, "recipe differs")
        measured[path] = digest(raw)
    return measured


def build(revision, home, pinned):
    require(re.fullmatch("[a-f0-9]{40}", revision), "expected full commit")
    git = shutil.which("git")
    node = shutil.which("node")
    require(git and node, "missing tool")
    if pinned:
        for tool in replay.TOOLS:
            replay.tool(tool)
    actual = run("commit", [git, "rev-parse", "--verify", "HEAD"], home).decode().strip()
    require(actual == revision, "wrong revision")
    inputs = recipe(
        lambda path: run("recipe", [git, "cat-file", "blob", revision + ":" + path], home)
    )
    archive = [git, "-c", "tar.umask=0002", "archive", "--format=tar", revision, "--"]
    raw = run("source", [*archive, *PATHS], home)
    require(raw == run("repeat", [*archive, *PATHS], home), "exports differ")
    tests = run("test inputs", [*archive, "tests/dashboard", "tests/fixtures/release.py"], home)
    dest = home / "export"
    dest.mkdir()
    unpack(raw, revision, dest)
    unpack(tests, revision, dest)
    for name, pin in PINS.items():
        require(digest((dest / name).read_bytes()) == pin, "material changed")
    record = {
        "source": revision,
        "digest": digest(raw),
        "target": "isolated-test",
        "materials": PINS,
        "inventory": INVENTORY,
        "testInputs": digest(tests),
        "profile": "pinned" if pinned else "portable",
        "recipe": inputs,
        "tools": {
            name: digest(Path(binary).read_bytes())
            for name, binary in (("node", node), ("git", git), ("python", sys.executable))
        },
        "authenticatedBuilder": False,
        "approved": False,
        "promotion": "HOLD",
    }
    if pinned:
        require(
            record["tools"]["node"]
            == "acbe4b8d9153b841ed0697cbfc4f93e767386620edb745ab9358306c0a6f31aa",
            "node binary differs",
        )
        sbom = replay.export_sbom(raw, home)
        require(digest(sbom) == SBOM, "inventory changed")
        record.update(sbom=SBOM, python=replay.reconcile(raw, sbom))
        record["tools"]["uv"] = replay.TOOLS["uv"][1]
    dashboard = sorted((dest / "tests/dashboard").glob("*.test.mjs"))
    require(len(dashboard) == 6, "dashboard inputs missing")
    tap = run("dashboard", [node, "--test", "--test-reporter=tap", *dashboard], home, cwd=dest)
    binary = home / "source.tar"
    binary.write_bytes(raw)
    record["checks"] = {
        "dashboard": dashboard_count(tap.decode()),
        "releaseSmoke": smoke(dest, binary, record),
    }
    return record


def smoke(dest, binary, record):
    """Use only the exported verifier and synthetic report bytes in an isolated CLI process."""
    sys.path.insert(0, str(dest))
    from ops.verify_release import verify
    from tests.fixtures.release import scan_reports

    reports, hashes = scan_reports(record["digest"])
    pin = {key: record[key] for key in ("source", "digest", "inventory", "target")}
    pin.update(lock=PINS["uv.lock"], builder="fixture-builder", report_digests=hashes)
    review = dict(
        pin, checks=dict.fromkeys(reports, "passed"), reviewer="fixture-reviewer", approved=True
    )
    for delta, supplied, expected in (
        ({}, reports, True),
        ({"reviewer": pin["builder"]}, reports, False),
        ({"digest": "0" * 64}, reports, False),
        ({}, {}, False),
    ):
        result = verify(
            binary,
            dest / "uv.lock",
            pin,
            review | delta,
            {"fixture-reviewer", "fixture-builder"},
            reports=supplied,
        )
        require(result is expected, "release comparison failed")
    return 4


def report_line(record):
    return (json.dumps(record, sort_keys=True, allow_nan=False) + "\n").encode()


def compact_digest(value):
    return digest(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    )


def report_digests(raw, revision):
    """Split one portable HOLD report for diagnosis. No authentication or release decision."""
    require(len(raw) < REPORT_LIMIT, "report too large")
    require(re.fullmatch("[a-f0-9]{40}", revision), "expected full commit")
    record = json.loads(raw.decode("utf-8"))
    require(isinstance(record, dict), "expected report")
    # Compare exact bytes to reject duplicate keys, type substitutions and extra output.
    fixed = {
        "source": revision,
        "profile": "portable",
        "target": "isolated-test",
        "promotion": "HOLD",
        "approved": False,
        "authenticatedBuilder": False,
        "checks": {"dashboard": 26, "releaseSmoke": 4},
    }
    inputs = ("digest", "inventory", "testInputs")
    groups = {"materials": PINS.keys(), "recipe": RECIPE_FILES, "tools": ("git", "python", "node")}
    measured = {key: record[key] for key in (*inputs, *groups)}
    require(report_line(fixed | measured) == raw, "unexpected report")
    hashes = [record[key] for key in inputs]
    for key, names in groups.items():
        group = record[key]
        require(isinstance(group, dict) and group.keys() == set(names), "unexpected fields")
        hashes.extend(group.values())
    require(all(re.fullmatch("[a-f0-9]{64}", value) for value in hashes), "invalid digest")
    tools = record.pop("tools")
    return digest(raw), compact_digest(record), compact_digest(tools)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--report-digests":
        print(*report_digests(sys.stdin.buffer.read(REPORT_LIMIT), sys.argv[2]))
        return
    require(len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] == "--pinned"), "usage")
    with tempfile.TemporaryDirectory() as work:
        result = build(sys.argv[1], Path(work), len(sys.argv) == 3)
    sys.stdout.buffer.write(report_line(result))


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        TypeError,
        RecursionError,
        KeyError,
        OSError,
        tarfile.TarError,
        subprocess.SubprocessError,
    ):
        sys.exit("HOLD. Candidate check failed.")
