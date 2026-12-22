"""ST-10B/C. A failed build helper cannot produce release evidence."""

import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from ci import candidate


@pytest.mark.parametrize("failure", ["timeout", "nonzero"])
def test_candidate_only_reports_hold_on_child_failure(monkeypatch, capsys, failure):
    launched = []
    marker = b"synthetic private diagnostic"

    def stop(command, **opts):
        launched.append(command)
        assert opts["timeout"] == 30
        assert not opts.get("shell") and opts["capture_output"]
        env = opts["env"]
        assert "REI_PARENT_ONLY" not in env
        assert env["GIT_NO_LAZY_FETCH"] == "1"
        assert env["GIT_ALLOW_PROTOCOL"] == "" and env["GIT_TERMINAL_PROMPT"] == "0"
        if failure == "timeout":
            raise subprocess.TimeoutExpired(command, 30, output=marker, stderr=marker)
        return subprocess.CompletedProcess(command, 1, stdout=marker, stderr=marker)

    monkeypatch.setenv("REI_PARENT_ONLY", "synthetic parent data")
    monkeypatch.setattr(shutil, "which", lambda name: f"/fixture/{name}")
    monkeypatch.setattr(subprocess, "run", stop)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    script = candidate.ROOT / "ci/candidate.py"
    monkeypatch.setattr(sys, "argv", [str(script), "a" * 40])
    with pytest.raises(SystemExit) as error:
        runpy.run_path(str(script), run_name="__main__")
    assert launched == [["/fixture/git", "rev-parse", "--verify", "HEAD"]]
    assert error.value.code == "HOLD. Candidate check failed."
    assert capsys.readouterr() == ("", "")


def test_pinned_build_rejects_changed_node_before_dashboard(tmp_path, monkeypatch):
    # Exercise the real Git export. Keep the replacement a non-executable data file.
    head = (
        subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=candidate.ROOT).decode().strip()
    )
    substitute = tmp_path / "node"
    substitute.write_bytes(b"unapproved test input")
    which = shutil.which
    monkeypatch.setattr(
        shutil, "which", lambda name: str(substitute) if name == "node" else which(name)
    )
    # Only the Node check is in scope. Other platform pins vary by developer machine.
    monkeypatch.setattr(candidate.replay, "tool", lambda name: Path(sys.executable))

    def only_git(step, command, home, **kwargs):
        assert command[0] == which("git")
        return candidate.replay.run(step, command, home, **kwargs)

    monkeypatch.setattr(candidate, "run", only_git)
    monkeypatch.setattr(
        candidate.replay, "export_sbom", lambda *args: pytest.fail("ran after mismatch")
    )
    with pytest.raises(ValueError, match="^node binary differs$"):
        candidate.build(head, tmp_path, pinned=True)
