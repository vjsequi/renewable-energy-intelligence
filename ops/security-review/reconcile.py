"""Check pilot source, scan coverage and build evidence or reconcile the earlier scan packet."""

import hashlib
import io
import json
import os
import posixpath
import re
import stat
import sys
import tarfile
from collections import Counter
from pathlib import Path

PACKET = Path(__file__).resolve().parents[1] / "evidence/7b20d84"
# Internal comparison values only. Neither pin authenticates the developer.
MANIFEST = "0e1dd65fed1aac3c3578e02d83dfc8dd1ffc183fef7cc7b72f56656916579aa0"
CASES = "47b074536cd6b3d3e7e3282aea4cd0d828637673a27551d930eef9cdb3a3f704"
PLAN = "specs/001-portfolio-operations/security/security-test-plan.md"


def case_index(plan, index, paths):
    """Match the planned tests once each, including retained gaps and file references."""
    planned = set()
    for line in plan.split("## Incident exercise and results")[0].splitlines():
        if line.startswith("| ST-"):
            case, sec, control, *_ = map(str.strip, line.strip("|").split("|"))
            number = case[3:5]
            if case in planned or (sec, control) != (f"SEC-{number}", f"CTRL-{number}"):
                raise ValueError(f"{case} duplicate or mismatched control")
            planned.add(case)
    cases = {}
    for line in index.splitlines():
        if not line.startswith("| ST-"):
            continue
        case, evidence, gap = map(str.strip, line.strip("|").split("|"))
        links = [posixpath.normpath(f"ops/{p}") for p in re.findall(r"\]\(([^)]+)\)", evidence)]
        if case in cases or not gap or not links or not set(links) <= paths:
            raise ValueError(f"{case} duplicate or missing evidence reference or gap")
        cases[case] = {"paths": links, "outstanding": gap, "independent": "unrun"}
    if len(planned) != 37 or planned != cases.keys():
        raise ValueError("case list differs from the 37 planned cases")
    return cases


def compare(tool, expected, actual):
    """Ignore report ordering but preserve duplicate findings."""

    def rows(items):
        return Counter(json.dumps(row, sort_keys=True) for row in items)

    if not isinstance(actual, list) or rows(expected) != rows(actual):
        raise ValueError(f"{tool} findings differ")


def checked_bytes(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{path.name} digest differs")
    return data


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("ambiguous manifest")
    return result


def _pinned_file(path, pin):
    if path.is_symlink() or not path.is_file() or not re.fullmatch("[0-9a-f]{64}", pin):
        raise ValueError("expected a regular file and a complete digest")
    return checked_bytes(path, pin)


def _pilot_packet(manifest, manifest_pin, revision):
    packet = json.loads(_pinned_file(manifest, manifest_pin), object_pairs_hook=_unique_object)
    if not (
        type(packet["schema"]) is int
        and packet["schema"] == 1
        and packet["hashAlgorithm"] == "SHA-256"
        and packet["repository"] == "vjsequi/renewable-energy-intelligence"
        and packet["profile"] == "pinned"
        and packet["target"] == "isolated-test"
        and packet["promotion"] == "HOLD"
        and packet["authenticatedBuilder"] is False
        and packet["approved"] is False
        and re.fullmatch("[0-9a-f]{40}", revision)
        and packet["source"] == revision
    ):
        raise ValueError("different pilot")
    return packet


def _archive_files(path, pin, revision):
    """Index ordinary Git export members without extracting them to the filesystem."""
    files = {}
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(_pinned_file(path, pin)), mode="r:") as tar:
        if tar.pax_headers.get("comment") != revision:
            raise ValueError("wrong archive revision")
        for member in tar:
            name = member.name
            if name in seen or {"", ".", ".."}.intersection(name.split("/")):
                raise ValueError("ambiguous archive path")
            seen.add(name)
            if member.isdir():
                continue
            if not member.isfile():
                raise ValueError("unexpected archive member")
            with tar.extractfile(member) as stream:
                files[name] = member.mode, hashlib.file_digest(stream, "sha256").digest()
    return files


def _check_paths(expected, actual):
    if not expected or not isinstance(actual, list) or sorted(expected) != sorted(actual):
        raise ValueError("scan file list differs")


def _outcome(rows):
    if not isinstance(rows, list):
        raise TypeError("missing scan results")
    return int(bool(rows))


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError("invalid scan count")
    return value


def _python_exits(section, bandit, ruff, paths):
    _check_paths(paths, section["files"])
    if _count(section["metrics"]["skipped_tests"]):
        raise ValueError("skipped checks")
    for finding in bandit + ruff:
        if finding["file"] not in paths:
            raise ValueError("finding outside scope")
    return _outcome(bandit), _outcome(ruff)


def _eslint_exit(rows, paths):
    _check_paths(paths, list(rows.keys()))
    errors = 0
    for row in rows.values():
        count = _count(row["warnings"]) + _count(row["errors"])
        if not isinstance(row["findings"], list) or len(row["findings"]) != count:
            raise ValueError("incomplete ESLint results")
        errors += row["errors"]
    return int(bool(errors))


def _checkov_exit(report):
    summary = report["summary"]
    for outcome in ("passed", "failed", "skipped"):
        rows = report["results"][outcome + "_checks"]
        if not isinstance(rows, list) or _count(summary[outcome]) != len(rows):
            raise ValueError("incomplete Checkov results")
    if (
        _count(summary["parsing_errors"])
        or summary["skipped"]
        or not (summary["passed"] or summary["failed"])
    ):
        raise ValueError("incomplete infrastructure scan")
    return int(bool(summary["failed"]))


def check_coverage(manifest, manifest_pin, full_tar, full_pin, revision):
    """Cross-check the pilot's declared scope. This cannot attest scanner execution."""
    packet = _pilot_packet(manifest, manifest_pin, revision)
    folder = manifest.parent

    def load(name):
        raw = _pinned_file(folder / name, packet["files"][name])
        return json.loads(raw, object_pairs_hook=_unique_object)

    # CI is scanned separately and is outside the selected source archive.
    roots = {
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
    }
    _check_paths(roots, packet["paths"])
    full = _archive_files(full_tar, full_pin, revision)
    selected = _archive_files(folder / "source.tar", packet["digest"], revision)
    expected = {k: v for k, v in full.items() if k.split("/", 1)[0] in roots}
    if selected != expected or len(selected) != packet["fileCount"]:
        raise ValueError("source selection differs from checkout")

    python = {p for p in selected if p.endswith(".py")}
    dashboard = {
        p for p in selected if p.startswith("clients/dashboard/") and p.endswith((".js", ".mjs"))
    }
    scripts = {p for p in full if p.startswith("ci/") and p.endswith(".py")}
    source = load("source.json")
    bandit, ci = source["bandit"], source["ci"]
    sbom = load("python.cdx.json")
    if (
        sbom["bomFormat"] != "CycloneDX"
        or not isinstance(sbom["components"], list)
        or not sbom["components"]
    ):
        raise ValueError("missing package inventory")
    exits = {"sbom": 0, "checkov": _checkov_exit(load("terraform.json"))}
    exits["bandit"], exits["ruff"] = _python_exits(
        bandit, bandit["findings"], source["ruff"]["findings"], python
    )
    exits["ci-bandit"], exits["ci-ruff"] = _python_exits(ci, ci["bandit"], ci["ruff"], scripts)
    exits["eslint"] = _eslint_exit(source["eslint"]["files"], dashboard)

    secrets = load("secrets.json")
    if secrets["head"] != revision:
        raise ValueError("wrong scan history")
    for tool, scope in (("secrets", "archive"), ("history", "history")):
        scan = secrets[scope]
        exits[tool] = _outcome(scan["matches"])
        if type(scan["exit"]) is not int or scan["exit"] != exits[tool]:
            raise ValueError("inconsistent secret scan")
    if source["exits"] != exits or any(type(code) is not int for code in source["exits"].values()):
        raise ValueError("inconsistent tool exits")
    return {
        "source": revision,
        "python": len(python),
        "dashboard": len(dashboard),
        "ci": len(scripts),
        "exits": exits,
        "promotion": "HOLD",
    }


def check_build(manifest, manifest_pin, report, report_pin, revision):
    """Cross-check the isolated pilot's exact pinned report without running its producer."""
    packet = _pilot_packet(manifest, manifest_pin, revision)
    if packet["pinnedRecord"] != report_pin:
        raise ValueError("different build pin")

    inputs = {
        "materials": {"pyproject.toml", "uv.lock", "terraform/.terraform.lock.hcl"},
        "recipe": {"ci/candidate.py", "ci/replay.py", ".github/workflows/rei-ci.yml"},
        "tools": {"git", "node", "python", "uv"},
    }
    pins = [
        packet["digest"],
        packet["inventory"],
        packet["tests"],
        packet["files"]["python.cdx.json"],
    ]
    for group, names in inputs.items():
        if not isinstance(packet[group], dict) or packet[group].keys() != names:
            raise ValueError("unexpected build inputs")
        pins.extend(packet[group].values())
    if not all(re.fullmatch("[0-9a-f]{64}", pin) for pin in pins):
        raise ValueError("incomplete build input")
    if (
        packet["lock"] != packet["materials"]["uv.lock"]
        or packet["terraformLock"] != packet["materials"]["terraform/.terraform.lock.hcl"]
    ):
        raise ValueError("inconsistent locks")

    # The current pilot pins the exact sorted JSON line, including types and coverage.
    # Changes to the producer's format or coverage require review before comparison.
    shared = (
        "source",
        "digest",
        "inventory",
        "profile",
        "target",
        "approved",
        "authenticatedBuilder",
        "promotion",
        *inputs,
    )
    expected = {
        **{name: packet[name] for name in shared},
        "testInputs": packet["tests"],
        "sbom": packet["files"]["python.cdx.json"],
        "checks": {"dashboard": 26, "releaseSmoke": 4},
        "python": {"direct": 11, "distributions": 534, "transitive": 108},
    }
    if _pinned_file(report, report_pin) != (json.dumps(expected, sort_keys=True) + "\n").encode():
        raise ValueError("build differs from manifest")
    return {
        "source": revision,
        "manifestSha256": manifest_pin,
        "buildSha256": report_pin,
        "promotion": "HOLD",
    }


def check_candidate(candidate, data):
    """Compare the live tree to already digest-checked tar bytes without following links."""
    _compare_tree(candidate, data, revision=None)


def check_checkout(candidate, archive, pin, revision):
    """Compare a reviewer's private clone to a separately pinned full Git archive.

    The reviewer controls the root Git directory. No candidate code or Git
    commands run here. The reviewer must verify the commit and tree separately.
    """
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("expected a complete revision")
    files = _compare_tree(candidate, _pinned_file(archive, pin), revision)
    return {"source": revision, "checkoutSha256": pin, "files": files, "promotion": "HOLD"}


def _compare_tree(candidate, data, revision):
    flags = os.O_RDONLY | os.O_NOFOLLOW
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        remaining = {member.name: member for member in archive}
        if len(remaining) != len(archive.getmembers()):
            raise ValueError("duplicate candidate entry")
        files = sum(member.isfile() for member in remaining.values())
        if revision is not None and (not files or archive.pax_headers.get("comment") != revision):
            raise ValueError("candidate revision differs")

        def visit(name, parent=None, prefix=""):
            directory = os.open(name, flags | os.O_DIRECTORY, dir_fd=parent)
            try:
                children = os.listdir(directory)
                if revision is not None and parent is None:
                    # Only a standalone reviewer clone may have root Git metadata.
                    info = os.stat(".git", dir_fd=directory, follow_symlinks=False)
                    if not stat.S_ISDIR(info.st_mode):
                        raise ValueError("expected a private candidate clone")
                    children.remove(".git")
                for child in children:
                    path = prefix + child
                    member = remaining.pop(path, None)
                    if member is None:
                        raise ValueError("unexpected candidate entry")
                    if member.isdir():
                        visit(child, directory, path + "/")
                        continue
                    info = os.stat(child, dir_fd=directory, follow_symlinks=False)
                    if not member.isfile() or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                        raise ValueError("invalid candidate file")
                    if revision is not None and (info.st_mode ^ member.mode) & stat.S_IXUSR:
                        raise ValueError("candidate executable flag differs")
                    fd = os.open(child, flags | os.O_NONBLOCK, dir_fd=directory)
                    with os.fdopen(fd, "rb") as actual, archive.extractfile(member) as expected:
                        if actual.read(member.size + 1) != expected.read():
                            raise ValueError("candidate file differs")
            finally:
                os.close(directory)

        try:
            visit(candidate)
        except OSError:
            raise ValueError("candidate directory or file unavailable") from None
        if remaining:
            raise ValueError("missing candidate entry")
        return files


def ruff_rows(items, candidate):
    return [
        {
            "file": Path(row["filename"]).relative_to(candidate).as_posix(),
            "line": row["location"]["row"],
            "code": row["code"],
        }
        for row in items
    ]


def compare_source(folder, source):
    candidate = folder / "candidate"
    ruff = ruff_rows(json.loads((folder / "ruff.json").read_bytes()), candidate)
    compare("Ruff", source["ruff"]["findings"], ruff)
    bandit = json.loads((folder / "bandit.json").read_bytes())
    original = source["bandit"]
    if bandit["errors"] or original["metrics"] != bandit["metrics"]["_totals"]:
        raise ValueError("Bandit coverage differs")
    compare("Bandit files", original["files"], sorted(set(bandit["metrics"]) - {"_totals"}))
    compare(
        "Bandit",
        original["findings"],
        [
            {
                "file": i["filename"],
                "line": i["line_number"],
                "code": i["test_id"],
                "severity": i["issue_severity"],
                "confidence": i["issue_confidence"],
            }
            for i in bandit["results"]
        ],
    )
    js = json.loads((folder / "eslint.json").read_bytes())
    expected = source["eslint"]["files"]
    names = [Path(j["filePath"]).relative_to(candidate).as_posix() for j in js]
    compare("ESLint files", expected.keys(), names)
    warnings = []
    for name, report in zip(names, js, strict=True):
        prior = expected[name]
        if (
            report["errorCount"] != prior["errors"]
            or report["warningCount"] != prior["warnings"]
            or report["fatalErrorCount"]
            or report["suppressedMessages"]
        ):
            raise ValueError("ESLint coverage differs")
        compare(
            "ESLint",
            prior["findings"],
            [
                {"line": i["line"], "column": i["column"], "code": i["ruleId"]}
                for i in report["messages"]
            ],
        )
        warnings.extend((name, i["line"], i["column"], i["code"]) for i in prior["findings"])
    bandit_keys = {(i["file"], i["line"], i["code"][1:]) for i in original["findings"]}
    overlap = sum((i["file"], i["line"], i["code"][1:]) in bandit_keys for i in ruff)
    return {
        "ruff": len(ruff),
        "bandit": len(original["findings"]),
        "overlap": overlap,
        "eslintWarnings": len(warnings),
        "eslintDistinctPositionsAndRules": len(set(warnings)),
    }


def compare_terraform(actual, original):
    if actual["summary"] != original["summary"] or actual["results"]["parsing_errors"]:
        raise ValueError("Checkov coverage differs")
    for outcome, checks in original["results"].items():
        compare(
            "Checkov",
            checks,
            [
                {
                    "check": i["check_id"],
                    "resource": i["resource"],
                    "path": "terraform" + i["file_path"],
                    "lines": i["file_line_range"],
                    "rule": i["check_name"],
                }
                for i in actual["results"][outcome]
            ],
        )
    return Counter(i["check"] for i in original["results"]["failed_checks"])


def reconcile(folder):
    manifest = json.loads(checked_bytes(PACKET / "manifest.json", MANIFEST))
    source = checked_bytes(folder / "source.tar", manifest["digest"])
    check_candidate(folder / "candidate", source)
    data = checked_bytes(folder / "cases.tar", CASES)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        if archive.pax_headers.get("comment") != manifest["source"]:
            raise ValueError("case inputs from another revision")
        cases = case_index(
            archive.extractfile(PLAN).read().decode(),
            archive.extractfile("ops/validation.md").read().decode(),
            {member.name for member in archive if member.isfile()},
        )

    reports = {}
    for name, pin in manifest["files"].items():
        data = checked_bytes(PACKET / name, pin)
        if name.endswith(".json"):
            reports[name] = json.loads(data)
    secrets = reports["secrets.json"]
    for report, scope in (("secrets.json", "archive"), ("history.json", "history")):
        compare("Gitleaks", secrets[scope]["matches"], json.loads((folder / report).read_bytes()))
    return {
        "source": manifest["source"],
        "promotion": "HOLD",
        "indexImplementation": "9c0a58652103130f167acd0f24d66c28fa30cb01",
        "packetCommit": "3c185a920873b1d203d08df3018f22a26e420e86",
        "archiveSha256": manifest["digest"],
        "gitleaks": {scope: len(secrets[scope]["matches"]) for scope in ("archive", "history")},
        "sourceFindings": compare_source(folder, reports["source.json"]),
        "checkovFailures": compare_terraform(
            json.loads((folder / "terraform.json").read_bytes()), reports["terraform.json"]
        ),
        "advisoriesAsOf": reports["advisories.json"]["dateUTC"],
        "cases": cases,
    }


if __name__ == "__main__":
    try:
        match sys.argv[1:]:
            case ["--checkout", folder, archive, pin, revision]:
                result = check_checkout(Path(folder), Path(archive), pin, revision)
            case ["--build", manifest, manifest_pin, report, report_pin, revision]:
                result = check_build(
                    Path(manifest), manifest_pin, Path(report), report_pin, revision
                )
            case ["--coverage", manifest, manifest_pin, archive, pin, revision]:
                result = check_coverage(Path(manifest), manifest_pin, Path(archive), pin, revision)
            case [folder] if folder not in ("--checkout", "--build", "--coverage"):
                result = reconcile(Path(folder).resolve())
            case _:
                sys.exit(
                    "usage: reconcile.py RERUN_DIR | --checkout CLONE FULL_TAR SHA256 COMMIT "
                    "| --build MANIFEST SHA256 REPORT SHA256 COMMIT "
                    "| --coverage MANIFEST SHA256 FULL_TAR SHA256 COMMIT"
                )
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        AttributeError,
        RecursionError,
        tarfile.TarError,
    ):
        sys.exit("Developer comparison failed. Check archives and reports locally. HOLD.")
    print(json.dumps(result, indent=2))
