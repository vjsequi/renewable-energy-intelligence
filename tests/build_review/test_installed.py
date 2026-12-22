"""ST-10. Compare tiny synthetic installed trees without importing any packages."""

import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SITE = "lib/python3.12/site-packages"


def compare(one, two, *options):
    return subprocess.run(
        [sys.executable, "-I", "-S", ROOT / "ci/installed.py", one, two, *options],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )


@pytest.fixture
def pair(tmp_path):
    one, two = tmp_path / "left", tmp_path / "right"
    (one / "bin").mkdir(parents=True)
    for item in (
        ".gitignore",
        ".lock",
        "CACHEDIR.TAG",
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
    ):
        (one / item).touch()
    (one / "bin/python").symlink_to("/absent/interpreter")
    (one / "bin/python3").symlink_to("python")
    (one / "bin/python3.12").symlink_to("python")
    (one / "lib64").symlink_to("lib")
    (one / "pyvenv.cfg").write_text("version_info = 3.12.14\n")
    for package in tomllib.loads((ROOT / "uv.lock").read_text())["package"]:
        if package["name"] in ("rei-portfolio", "tzdata"):
            continue
        name, version = package["name"].replace("-", "_"), package["version"]
        folder = one / SITE / f"{name}-{version}.dist-info"
        folder.mkdir(parents=True)
        (folder / "METADATA").write_text(f"Name: {name}\nVersion: {version}\n")
        (folder / "RECORD").write_text(f"{folder.name}/METADATA,,\n{folder.name}/RECORD,,\n")
    shutil.copytree(one, two, symlinks=True)
    return one, two


def test_equal_trees_include_root_and_dangling_link(pair):
    result = compare(*pair)
    assert result.returncode == 0, result.stderr
    record = json.loads(result.stdout)
    assert record["promotion"] == "HOLD"
    assert record["files"] == 250 and record["directories"] == 123
    assert record["symlinks"] == 4 and record["distributions"] == 118
    assert len(record["sha256"]) == 64
    assert compare(*reversed(pair)).stdout == result.stdout


@pytest.mark.parametrize(
    "defect",
    ["bytes", "mode", "directory", "link", "fifo", "same", "root-link", "parent-link", "file-mode"],
)
def test_differences_and_unsafe_inputs_are_refused(pair, defect):
    one, two = pair
    if defect == "bytes":
        (two / "bin/activate").write_bytes(b"modified")
    elif defect == "file-mode":
        (two / "bin/activate").chmod(0o711)
    elif defect == "mode":
        (two / "bin").chmod(0o711)
    elif defect == "directory":
        (two / "empty").mkdir()
    elif defect == "link":
        (two / "bin/python").unlink()
        (two / "bin/python").symlink_to("/different/interpreter")
    elif defect == "fifo":
        os.mkfifo(two / "pipe")
    elif defect == "same":
        two = one
    elif defect == "parent-link":
        alias = two.parent / "parent-alias"
        alias.symlink_to(two.parent)
        two = alias / "right"
    else:
        alias = two.parent / "alias"
        alias.symlink_to(two)
        two = alias
    result = compare(one, two)
    assert result.returncode != 0 and "HOLD" in result.stderr


@pytest.mark.parametrize(
    "defect",
    [
        "extra",
        "version",
        "missing",
        "record",
        "escape",
        "unknown-link",
        "empty",
        "absolute",
        "ambiguous",
    ],
)
def test_matching_but_invalid_trees_fail_closed(pair, defect):
    for root in pair:
        folder = next((root / SITE).glob("agate-*.dist-info"))
        if defect == "extra":
            (root / SITE / "rogue.py").touch()
        elif defect == "version":
            (folder / "METADATA").write_text("Name: agate\nVersion: 999\n")
        elif defect == "missing":
            shutil.rmtree(folder)
        elif defect == "record":
            (folder / "RECORD").unlink()
        elif defect == "unknown-link":
            (root / "link").symlink_to("/absent/external")
        elif defect == "empty":
            (root / "unclaimed").mkdir()
        else:
            unsafe = {
                "escape": "../../../../outside",
                "absolute": "/etc/hosts",
                "ambiguous": "missing/../" + folder.name + "/METADATA",
            }
            with (folder / "RECORD").open("a") as out:
                out.write(unsafe[defect] + ",,\n")
    result = compare(*pair)
    assert result.returncode != 0 and "HOLD" in result.stderr


def claim(item, content):
    digest = base64.urlsafe_b64encode(hashlib.sha256(content).digest()).decode().rstrip("=")
    return f"{item},sha256={digest},{len(content)}\n"


@pytest.fixture
def hashed_pair(pair):
    for root in pair:
        site = root / SITE
        for folder in site.glob("*.dist-info"):
            (folder / "RECORD").write_text(
                claim(f"{folder.name}/METADATA", (folder / "METADATA").read_bytes())
                + f"{folder.name}/RECORD,,\n"
            )
        (root / "bin/tool").write_bytes(b"entry")
        (site / "shared.py").write_bytes(b"same")
        owners = sorted(site.glob("*.dist-info/RECORD"))
        with owners[0].open("a") as first:
            first.write(claim("../../../bin/tool", b"entry") + claim("shared.py", b"same"))
        with owners[1].open("a") as second:
            second.write(claim("shared.py", b"same"))
    return pair


def test_st10a_record_hashes_preserve_tree_measurement_and_hold(hashed_pair):
    ordinary = json.loads(compare(*hashed_pair).stdout)
    assert ordinary["recordHashesVerified"] is False
    result = compare(*hashed_pair, "--check-records")
    assert result.returncode == 0, result.stderr
    checked = json.loads(result.stdout)
    assert checked["sha256"] == ordinary["sha256"]
    assert checked["promotion"] == "HOLD"
    assert checked["recordHashesVerified"] is True
    assert checked["recordClaimsPerTree"] == 121
    assert checked["mismatchedClaimsPerTree"] == checked["mismatchedPathsPerTree"] == 0


@pytest.mark.parametrize("defect,count", [("payload", 2), ("owner", 1), ("size", 1), ("tool", 1)])
def test_st10b_identical_installs_can_disagree_with_records(hashed_pair, defect, count):
    for root in hashed_pair:
        site = root / SITE
        owner = min(site.glob("*.dist-info/RECORD"))
        if defect == "payload":
            (site / "shared.py").write_bytes(b"edit")
        elif defect == "tool":
            (root / "bin/tool").write_bytes(b"other")
        else:
            expected = claim("shared.py", b"same")
            bad = claim("shared.py", b"edit") if defect == "owner" else expected[:-2] + "9\n"
            owner.write_text(owner.read_text().replace(expected, bad))
    assert compare(*hashed_pair).returncode == 0
    result = compare(*hashed_pair, "--check-records")
    assert result.returncode != 0 and "HOLD" in result.stderr
    checked = json.loads(result.stdout)
    assert checked["promotion"] == "HOLD" and checked["recordHashesVerified"] is False
    assert checked["mismatchedClaimsPerTree"] == count
    assert checked["mismatchedPathsPerTree"] == 1
    assert "shared.py" not in result.stdout + result.stderr


@pytest.mark.parametrize(
    "defect", ["unhashed", "duplicate", "self", "missing", "size", "algorithm"]
)
def test_st10c_incomplete_or_ambiguous_records_are_refused(hashed_pair, defect):
    for root in hashed_pair:
        owner = min((root / SITE).glob("*.dist-info/RECORD"))
        entry = claim("shared.py", b"same")
        self_row = f"{owner.parent.name}/RECORD,,\n"
        replacement = {
            "unhashed": "shared.py,,\n",
            "duplicate": entry * 2,
            "self": claim(f"{owner.parent.name}/RECORD", b""),
            "missing": "",
            "size": entry[:-2] + "\n",
            "algorithm": entry.replace("sha256=", "unknown="),
        }
        original = self_row if defect in {"self", "missing"} else entry
        owner.write_text(owner.read_text().replace(original, replacement[defect]))
    result = compare(*hashed_pair, "--check-records")
    assert result.returncode != 0 and "HOLD" in result.stderr and not result.stdout


def test_st10c_missing_record_does_not_disclose_local_paths(hashed_pair):
    for root in hashed_pair:
        package = min((root / SITE).glob("*.dist-info"))
        (package / "RECORD").unlink()
        package.rename(package.with_name("private-build-label.dist-info"))
    result = compare(*hashed_pair, "--check-records")
    assert result.returncode != 0 and "HOLD" in result.stderr and not result.stdout
    assert "private-build-label" not in result.stderr


LAYERS = "_rei_layers/adapters\n_rei_layers/duckdb\n"
SPLIT = ("--check-records", "--split-dbt")


@pytest.fixture
def split_pair(pair):
    for root in pair:
        site = root / SITE
        (site / "rei-adapters.pth").write_text(LAYERS)
        (root / "pyvenv.cfg").write_text(
            "version_info = 3.12.14\ninclude-system-site-packages = false\n"
        )
        for layer in ("adapters", "duckdb"):
            base = site / "_rei_layers" / layer
            base.mkdir(parents=True)
            (base / ".lock").touch()
        for folder in list(site.glob("*.dist-info")):
            name = folder.name.split("-")[0]
            if name in {"dbt_adapters", "dbt_bigquery", "dbt_duckdb"}:
                layer = "duckdb" if name == "dbt_duckdb" else "adapters"
                folder = folder.rename(site / "_rei_layers" / layer / folder.name)
            entry = claim(f"{folder.name}/METADATA", (folder / "METADATA").read_bytes())
            if name in {"dbt_core", "dbt_bigquery", "dbt_duckdb"}:
                payload = folder.parent / "dbt/__init__.py"
                payload.parent.mkdir()
                payload.write_text(name)
                entry += claim("dbt/__init__.py", name.encode())
            (folder / "RECORD").write_text(entry + f"{folder.name}/RECORD,,\n")
    return pair


def test_st10a_explicit_split_preserves_each_owner_without_importing(split_pair):
    result = compare(*split_pair, *SPLIT)
    assert result.returncode == 0, result.stderr
    record = json.loads(result.stdout)
    assert record["recordHashesVerified"] and record["recordClaimsPerTree"] == 121
    assert record["distributions"] == 118 and record["layout"] == "split-dbt"
    assert record["promotion"] == "HOLD"
    for options in [(), ("--check-records",), ("--split-dbt",)]:
        denied = compare(*split_pair, *options)
        assert denied.returncode and "HOLD" in denied.stderr


@pytest.mark.parametrize(
    "defect",
    ["directive", "order", "extra", "wrong-root", "lock", "escape", "missing", "overlap", "system"],
)
def test_st10c_split_rejects_unreviewed_discovery_and_ownership(split_pair, defect):
    for root in split_pair:
        site = root / SITE
        paths = site / "rei-adapters.pth"
        layer = site / "_rei_layers/duckdb"
        folder = next(layer.glob("*.dist-info"))
        if defect == "directive":
            paths.write_text(LAYERS + "import never_execute\n")
        elif defect == "order":
            paths.write_text("_rei_layers/duckdb\n_rei_layers/adapters\n")
        elif defect == "extra":
            (site / "extra.pth").write_text("extra\n")
            owner = next(site.glob("agate-*.dist-info/RECORD"))
            with owner.open("a") as stream:
                stream.write(claim("extra.pth", b"extra\n"))
        elif defect == "wrong-root":
            other = next((site / "_rei_layers/adapters").glob("dbt_adapters-*.dist-info"))
            other.rename(site / other.name)
        elif defect == "lock":
            (layer / ".lock").write_bytes(b"changed")
        elif defect == "escape":
            (root / "bin/tool").write_bytes(b"entry")
            with (folder / "RECORD").open("a") as stream:
                stream.write(claim("../../../bin/tool", b"entry"))
        elif defect == "missing":
            shutil.rmtree(folder)
        elif defect == "overlap":
            with next(site.glob("agate-*.dist-info/RECORD")).open("a") as stream:
                stream.write(claim("_rei_layers/duckdb/dbt/__init__.py", b"dbt_duckdb"))
        elif defect == "system":
            with (root / "pyvenv.cfg").open("a") as stream:
                stream.write("include-system-site-packages = true\n")
    result = compare(*split_pair, *SPLIT)
    assert result.returncode and "HOLD" in result.stderr and not result.stdout


def test_st10b_split_rejects_the_same_payload_change_in_both_trees(split_pair):
    for parent in split_pair:
        (parent / SITE / "_rei_layers/adapters/dbt/__init__.py").write_text("altered")
    result = compare(*split_pair, *SPLIT)
    assert result.returncode and "HOLD" in result.stderr
    assert json.loads(result.stdout)["mismatchedClaimsPerTree"] == 1


@pytest.mark.parametrize("defect", ["renamed", "other-package", "duplicate-owner", "namespace"])
def test_st10b_split_refuses_consistent_but_misplaced_claims(split_pair, defect):
    for root in split_pair:
        site = root / SITE
        layer = site / "_rei_layers/adapters"
        folder = next(layer.glob("dbt_adapters-*.dist-info"))
        record = folder / "RECORD"
        if defect == "renamed":
            record.write_text(record.read_text().replace(folder.name, "other-1.dist-info"))
            folder.rename(layer / "other-1.dist-info")
        elif defect == "other-package":
            (layer / "unrelated.py").write_bytes(b"data")
            with record.open("a") as stream:
                stream.write(claim("unrelated.py", b"data"))
        elif defect == "duplicate-owner":
            with record.open("a") as stream:
                stream.write(claim("dbt/__init__.py", b"dbt_bigquery"))
        else:
            name = "google_cloud_aiplatform-2.13.0-py3.12-nspkg.pth"
            (site / name).write_bytes(b"changed")
            with next(site.glob("google_cloud_aiplatform-*.dist-info/RECORD")).open("a") as stream:
                stream.write(claim(name, b"changed"))
    result = compare(*split_pair, *SPLIT)
    assert result.returncode and "HOLD" in result.stderr and not result.stdout


@pytest.fixture
def relocated(split_pair, tmp_path):
    targets = (tmp_path / "output1", tmp_path / "output2")
    for source, target in zip(split_pair, targets, strict=True):
        shutil.copytree(source, target, symlinks=True)
        site = target / SITE
        for folder in list(site.glob("_rei_layers/*/*.dist-info")):
            layer = folder.parent.name
            record = folder / "RECORD"
            record.write_text(
                record.read_text().replace(
                    "dbt/__init__.py,", f"_rei_layers/{layer}/dbt/__init__.py,"
                )
            )
            folder.rename(site / folder.name)
    return targets


def test_st10a_relocated_records_bound_to_both_originals(split_pair, relocated):
    baseline = json.loads(compare(*split_pair, *SPLIT).stdout)
    result = compare(*split_pair, *SPLIT, "--relocated", *relocated)
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    target = report.pop("relocated")
    assert report == baseline and report["promotion"] == "HOLD"
    assert target["prefixedPaths"] == 2
    assert len(target["sha256"]) == 64 and target["sha256"] != report["sha256"]
    assert compare(*split_pair, *SPLIT, "--relocated", *reversed(relocated)).stdout == result.stdout


@pytest.mark.parametrize(
    "defect",
    ["one", "both", "owner", "hash", "extra", "search", "mode", "original", "same", "flags"],
)
def test_st10b_relocation_requires_only_exact_metadata_move(split_pair, relocated, defect):
    options = SPLIT
    if defect == "same":
        relocated = (relocated[0], relocated[0])
    elif defect == "flags":
        options = ("--check-records",)
    elif defect == "original":
        for source in split_pair:
            (source / SITE / "_rei_layers/duckdb/dbt/__init__.py").write_bytes(b"changed")
    else:
        for root in relocated[:1] if defect == "one" else relocated:
            site = root / SITE
            record = next(site.glob("dbt_duckdb-*.dist-info/RECORD"))
            relative = "_rei_layers/duckdb/dbt/__init__.py"
            if defect in ("one", "both"):
                (site / relative).write_bytes(b"changed")
                record.write_text(
                    record.read_text().replace(
                        claim(relative, b"dbt_duckdb"), claim(relative, b"changed")
                    )
                )
            elif defect == "owner":
                record.write_text(record.read_text().replace(relative, "dbt/__init__.py"))
            elif defect == "hash":
                record.write_text(record.read_text().replace("sha256=", "sha256=X"))
            elif defect == "extra":
                (site / "private-build-label").touch()
            elif defect == "search":
                (site / "rei-adapters.pth").unlink()
            elif defect == "mode":
                record.chmod(0o711)
    result = compare(*split_pair, *options, "--relocated", *relocated)
    assert result.returncode and "HOLD" in result.stderr and not result.stdout
    assert "private-build-label" not in result.stderr
