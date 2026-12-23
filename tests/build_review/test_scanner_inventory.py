"""ST-10A/C. A scanner archive label cannot identify all of its built-in code."""

import hashlib
import json
import subprocess
import sys

import pytest

from ci import scanner_inventory as review

RULESET = "google-ruleset-0.41.0"
LABELS = ("tflint-0.66.0", RULESET, "gitleaks-8.28.0")
DIGEST = "h1:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
DEP = f"dep\texample.org/common\tv2.1.0\t{DIGEST}\n"
MOD = "mod\texample.org/rules\tv0.41.0+dirty\t\n"
VCS = "build\tvcs.revision=" + "b" * 40 + "\nbuild\tvcs.modified=true\n"
BODY = "path\texample.org/rules\n" + MOD + DEP + VCS + "build\t-ldflags=private\n"
DEV = "path\tcommand-line-arguments\ndep\tgithub.com/zricethezav/gitleaks/v8\t(devel)\t\n"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def binary(body):
    frame = bytes.fromhex("3077af0c9274080241e1c107e6d618e6") + body.encode()
    frame += bytes.fromhex("f932433186182072008242104116d8f2")
    size = len(frame)
    length = bytes([size]) if size < 128 else bytes([128 | (size % 128), size // 128])
    header = b"\xff Go buildinf:\x08\x02" + bytes(16)
    return header + b"\x08go1.27.3" + length + frame


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    paths = []
    pins = {}
    meta = {}
    clean = BODY.replace("+dirty", "").replace("modified=true", "modified=false")
    for label, body in zip(LABELS, (clean, BODY, DEV), strict=True):
        path = tmp_path / label
        data = binary(body)
        path.write_bytes(data)
        paths.append(path)
        pins[label] = sha(data)
        meta[label] = sha(body.encode())
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"source": "frozen", "digest": "archive", "inputs": pins}))
    monkeypatch.setattr(review, "MANIFEST", manifest)
    monkeypatch.setattr(review, "MANIFEST_SHA256", sha(manifest.read_bytes()))
    monkeypatch.setattr(review, "METADATA", meta)
    expected = [
        ["gitleaks-8.28.0", "github.com/zricethezav/gitleaks/v8", "(devel)", None],
        ["google-ruleset-0.41.0", "example.org/common", "v2.1.0", DIGEST],
        ["tflint-0.66.0", "example.org/common", "v2.1.0", DIGEST],
    ]
    reference = (json.dumps(expected, separators=(",", ":")) + "\n").encode()
    monkeypatch.setattr(review, "DEPENDENCIES_SHA256", sha(reference), raising=False)
    return paths


def test_frozen_manifest_still_matches_scanner_selection():
    m = review.manifest()
    assert m["source"] == "a55de2cbc420debf0fc904c2bf3f1c7d90d3764e"
    assert set(review.METADATA) == set(LABELS) < set(m["inputs"])


def test_report_binds_each_placement_without_filling_identity_gaps(inputs):
    report = review.collect(*inputs)
    assert report == review.collect(*inputs)
    assert report["promotion"] == "HOLD" and report["currentAdvisoriesChecked"] is False
    assert report["source"] == "frozen" and report["archive"] == "archive"
    assert report["manifestSha256"] == review.MANIFEST_SHA256
    assert report["dependenciesSha256"] == review.DEPENDENCIES_SHA256
    assert "private" not in json.dumps(report)
    for label, path in zip(LABELS, inputs, strict=True):
        scanner = report["tools"][label]
        assert scanner["binarySha256"] == sha(path.read_bytes())
        assert scanner["metadataSha256"] == review.METADATA[label]
        assert scanner["goVersion"] == "go1.27.3"
    clean, rules, leaks = (report["tools"][k] for k in LABELS)
    assert clean["modified"] is False
    assert rules["modified"] is True and rules["revision"] == "b" * 40
    assert rules["main"] == {
        "name": "example.org/rules",
        "version": "v0.41.0+dirty",
        "digest": None,
    }
    assert (
        rules["dependencies"]
        == clean["dependencies"]
        == [{"name": "example.org/common", "version": "v2.1.0", "digest": DIGEST}]
    )
    assert leaks["entryPoint"] == "command-line-arguments"
    assert leaks["main"] is leaks["revision"] is leaks["modified"] is None
    assert leaks["dependencies"] == [
        {"name": "github.com/zricethezav/gitleaks/v8", "version": "(devel)", "digest": None}
    ]


@pytest.mark.parametrize("index", range(3))
@pytest.mark.parametrize("change", ["absent", "changed", "link", "swapped", "metadata"])
def test_tool_and_metadata_pins_are_mandatory(inputs, index, change):
    file = inputs[index]
    if change == "link":
        copy = file.rename(file.with_suffix(".copy"))
        file.symlink_to(copy)
    elif change == "absent":
        file.unlink()
    elif change == "swapped":
        inputs[index] = inputs[(index + 1) % 3]
    elif change == "metadata":
        review.METADATA[LABELS[index]] = "0" * 64
    else:
        file.write_bytes(file.read_bytes() + b" ")
    with pytest.raises((ValueError, OSError)):
        review.collect(*inputs)


def test_cannot_repin_from_changed_manifest(inputs):
    review.MANIFEST.write_bytes(review.MANIFEST.read_bytes() + b"\n")
    with pytest.raises(ValueError):
        review.collect(*inputs)


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        binary(BODY)[:-1],
        binary(BODY) * 2,
        binary(BODY).replace(b"\x08\x02", b"\x08\x01"),
        binary(BODY).replace(b"go1.27.3", b"invalid!"),
        binary(BODY)[:-1] + b"x",
        binary(BODY)[:32] + b"\x80" * 10,
    ],
)
def test_unsupported_or_truncated_header_is_rejected(raw):
    with pytest.raises(ValueError):
        review.decode(raw, sha(BODY.encode()))


@pytest.mark.parametrize(
    "bad",
    [
        BODY.replace("modified=true", "modified=maybe"),
        BODY + "=>\texample.org/other\tv1\t\n",
        BODY + "build\tvcs.modified=false\n",
        BODY + "unknown\tbad\n",
        BODY.replace(DIGEST, ""),
        BODY.replace(DIGEST, "h1:AA=="),
        BODY.replace(DEP, DEP + DEP),
        BODY.replace(MOD, MOD + MOD),
        BODY.replace(DEP, ""),
        BODY.replace("path\t", "other\t"),
        BODY.replace("v2.1.0", ""),
    ],
)
def test_unsupported_records_cannot_silently_drop_dependencies(bad):
    with pytest.raises(ValueError):
        review.decode(binary(bad), sha(bad.encode()))


def test_cli_failure_discloses_no_paths_or_partial_report(inputs):
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", review.__file__, *inputs],
        capture_output=True,
        timeout=10,
        check=False,
    )
    assert result.returncode == 1 and not result.stdout
    assert result.stderr == b"HOLD. Cannot verify scanner inventory.\n"


def test_a_reader_regression_cannot_omit_a_verified_row(inputs, monkeypatch):
    original = review.records

    def incomplete(body):
        result = original(body)
        if result["modified"] is True:
            result["dependencies"].pop()
        return result

    monkeypatch.setattr(review, "records", incomplete)
    with pytest.raises(ValueError):
        review.collect(*inputs)


def test_size_limit_applies_before_parsing(tmp_path):
    path = tmp_path / "sample"
    path.write_bytes(b"abcd")
    with pytest.raises(ValueError):
        review.verified(path, sha(b"abcd"), 3)
