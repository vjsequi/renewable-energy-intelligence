"""ST-10A/C. Trace Cargo declarations without treating file references as hashes."""

import hashlib
import json
import subprocess
import sys

import pytest

from ci import supplier_inventory as inventory


def local(name, relative, scope="required"):
    directory = "product" if relative == "." else name
    return {
        "name": name,
        "version": "1.0.0",
        "scope": scope,
        "purl": f"pkg:cargo/{name}@1.0.0?download_url=file://{relative}",
        "bom-ref": f"path+file:///private/build/{directory}#1.0.0",
    }


@pytest.fixture
def graph():
    root = local("product", ".")
    left = local("left", "../left")
    right = local("right", "../right")
    tool = local("tool", "../tool", "excluded")
    registry = {
        "name": "shared",
        "version": "2.0.0",
        "scope": "required",
        "purl": "pkg:cargo/shared@2.0.0",
        "bom-ref": "registry+https://github.com/rust-lang/crates.io-index#shared@2.0.0",
        "hashes": [{"alg": "SHA-256", "content": "a" * 64}],
    }

    def edge(node, *children):
        return {"ref": node["bom-ref"], "dependsOn": [c["bom-ref"] for c in children]}

    return {
        "metadata": {
            "component": root,
            "properties": [{"name": "cdx:rustc:sbom:target:all_targets", "value": "true"}],
        },
        "components": [tool, right, registry, left],
        "dependencies": [
            edge(root, right, left),
            edge(right, tool, registry),
            edge(left, tool),
            edge(tool),
            {"ref": registry["bom-ref"]},
        ],
    }


def test_path_report_is_stable_scoped_and_private(graph, tmp_path, monkeypatch):
    rel = "demo-9.dist-info/sboms/demo.cyclonedx.json"
    source = tmp_path / rel
    source.parent.mkdir(parents=True)
    source.write_text(json.dumps(graph))
    pin = hashlib.sha256(source.read_bytes()).hexdigest()
    monkeypatch.setattr(inventory, "PINS", {rel: pin})
    report = inventory.collect(tmp_path, cargo_paths=True)
    assert report["promotion"] == "HOLD" and report["advisoriesChecked"] is False
    assert "private" not in json.dumps(report) and "file:" not in json.dumps(report)
    (doc,) = report["documents"]
    assert (doc["owner"], doc["sha256"]) == ("demo-9", pin)
    assert doc["root"] == "product@1.0.0" and doc["allTargets"] is True
    assert doc["edges"] == 5 and doc["registryRows"] == 1
    assert doc["missingHashes"] == [
        {"scope": "required", "chain": ["product@1.0.0", "left@1.0.0"]},
        {"scope": "required", "chain": ["product@1.0.0", "right@1.0.0"]},
        {"scope": "excluded", "chain": ["product@1.0.0", "left@1.0.0", "tool@1.0.0"]},
    ]
    graph["dependencies"][0]["dependsOn"].reverse()
    graph["components"].reverse()
    assert inventory.cargo_graph(graph)["missingHashes"] == doc["missingHashes"]


@pytest.mark.parametrize(
    "change",
    [
        "missing-edge-row",
        "duplicate-ref",
        "unknown-child",
        "duplicate-child",
        "unreachable",
        "scope",
        "excluded-bridge",
        "wrong-path",
        "wrong-version",
        "wrong-ref-version",
        "missing-hash",
        "bad-digest",
        "target",
    ],
)
def test_changed_identity_or_incomplete_graph_fails_closed(graph, change):
    edges = graph["dependencies"]
    tool, right, registry, left = graph["components"]
    if change == "missing-edge-row":
        edges.pop()
    elif change == "duplicate-ref":
        edges.append(edges[0])
    elif change == "unknown-child":
        edges[1]["dependsOn"].append("unknown")
    elif change == "duplicate-child":
        edges[0]["dependsOn"].append(right["bom-ref"])
    elif change == "unreachable":
        edges[0]["dependsOn"].remove(left["bom-ref"])
    elif change == "scope":
        tool["scope"] = "optional"
    elif change == "excluded-bridge":
        right["scope"] = "excluded"
    elif change == "wrong-path":
        left["purl"] = left["purl"].replace("../left", "../right")
    elif change == "wrong-version":
        tool["version"] = "2.0.0"
    elif change == "wrong-ref-version":
        registry["bom-ref"] = registry["bom-ref"].replace("2.0.0", "2.0.1")
        edges[1]["dependsOn"][1] = registry["bom-ref"]
        edges[4]["ref"] = registry["bom-ref"]
    elif change == "missing-hash":
        del registry["hashes"]
    elif change == "bad-digest":
        registry["hashes"][0]["content"] = "f" * 63
    elif change == "target":
        graph["metadata"]["properties"].clear()
    with pytest.raises(ValueError):
        inventory.cargo_graph(graph)


def test_cargo_mode_still_checks_all_six_pins(tmp_path):
    result = subprocess.run(
        [sys.executable, "-I", "-S", inventory.__file__, "--cargo-paths", tmp_path],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert result.returncode == 1 and not result.stdout
    assert "HOLD" in result.stderr and str(tmp_path) not in result.stderr


def test_two_components_cannot_claim_the_same_workspace_root(graph):
    # The local name changed, but both fields now point back to the parent project.
    left = graph["components"][-1]
    left["purl"] = left["purl"].replace("../left", ".")
    left["bom-ref"] = "path+file:///private/build/product#left@1.0.0"
    graph["dependencies"][0]["dependsOn"][1] = left["bom-ref"]
    graph["dependencies"][2]["ref"] = left["bom-ref"]
    with pytest.raises(ValueError):
        inventory.cargo_graph(graph)


def test_filtering_does_not_skip_pin_checks_for_other_documents(tmp_path, monkeypatch):
    rel = "other-1.dist-info/sboms/vendor.json"
    file = tmp_path / rel
    file.parent.mkdir(parents=True)
    file.write_bytes(b"{}")
    monkeypatch.setattr(inventory, "PINS", {rel: hashlib.sha256(b"original").hexdigest()})
    with pytest.raises(ValueError, match="supplier document differs"):
        inventory.collect(tmp_path, cargo_paths=True)
