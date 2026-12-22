"""ST-10B developer checks. No process or network access is needed."""

import json
import subprocess
import sys
from contextlib import nullcontext
from io import StringIO
from pathlib import Path
from types import SimpleNamespace

import pytest

from analytics import offline
from simulator import site_replay


class InputPipe(StringIO):
    sent = ""

    def flush(self):
        self.sent = self.getvalue()


@pytest.mark.parametrize("stall", [False, True], ids=["eof", "teardown-timeout"])
def test_sender_isolates_each_site_and_reaps_all_children_on_eof(tmp_path, monkeypatch, stall):
    children = []
    script = Path(__file__).resolve().parents[2] / "simulator/site_sender.py"

    class Child:
        def __init__(self, args, **options):
            assert args == [sys.executable, "-I", "-S", str(script)]
            assert options == {
                "stdin": subprocess.PIPE,
                "stdout": subprocess.PIPE,
                "text": True,
                "env": {},
            }
            self.stdin, self.stdout = InputPipe(), StringIO()
            self.events = []
            children.append(self)

        def wait(self, timeout=None):
            assert self.stdin.closed and self.stdout.closed
            self.events.append(("wait", timeout))
            if timeout is not None and stall:
                raise subprocess.TimeoutExpired("synthetic sender", timeout)

        def kill(self):
            self.events.append("kill")

    lab = SimpleNamespace(
        port=12345,
        certificate="synthetic\ncertificate",
        broker=SimpleNamespace(changes=[]),
        token=lambda site: f"fixture-{site}",
    )
    sites = ("S01", "S02", "S03", "W01", "W02", "W03")
    reports = {s: {"payload": {"site": s}, "submission": f"sample-{s}"} for s in sites}
    # Reverse the batch so positional dispatch would route data to the wrong sender.
    batch = list(reversed(reports.values()))
    monkeypatch.setenv("REI_PARENT_ONLY", "must stay in parent")
    monkeypatch.setattr(subprocess, "Popen", Child)
    monkeypatch.setattr(site_replay, "receiver", lambda *a, **kw: nullcontext(lab))
    monkeypatch.setattr(site_replay, "frames", lambda history, start, *a, **kw: [(start, batch)])
    with pytest.raises(ConnectionError, match="without acknowledgement"):
        site_replay.run(site_replay.EXAMPLE, "2026-06-18T10:00:00Z", tmp_path / "private")

    seen = []
    for child in children:
        assert child.stdin.sent.endswith("\n")
        messages = child.stdin.sent.splitlines()
        assert len(messages) == 2
        header, delivery = map(json.loads, messages)
        port, certificate, site = header
        seen.append(site)
        assert (port, certificate) == (12345, "synthetic\ncertificate")
        assert delivery == [
            f"fixture-{site}",
            {"payload": {"site": site}, "submission": f"sample-{site}"},
        ]
        expected = [("wait", 5)]
        if stall:
            expected.extend(["kill", ("wait", None)])
        assert child.events == expected
    assert sorted(seen) == list(sites)


def test_offline_database_must_exist_and_punctuation_stays_out_of_command(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(subprocess, "run", lambda args, **kw: calls.append((args, kw)))
    db = tmp_path / "site 'A' & B; (trial).duckdb"
    with pytest.raises(FileNotFoundError):
        offline.build(db)
    assert not calls
    db.touch()
    offline.build(db)
    ((args, options),) = calls
    assert options["env"]["REI_DB"] == str(db.resolve())
    assert not options.get("shell")
    assert all(db.name not in arg for arg in args)
