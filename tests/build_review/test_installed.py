"""ST-10. Compare tiny synthetic installed trees without importing any packages."""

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


def compare(one, two):
    return subprocess.run(
        [sys.executable, "-I", "-S", ROOT / "ci/installed.py", one, two],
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
