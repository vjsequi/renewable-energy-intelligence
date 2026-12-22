"""One shared replay deadline. No network or sender programs in these tests."""

import os
import subprocess
from contextlib import nullcontext
from io import StringIO
from threading import Event, Timer
from types import SimpleNamespace

import pytest

from simulator import site_replay


@pytest.fixture
def lab(tmp_path, monkeypatch):
    children = []
    service = SimpleNamespace(
        port=12345, certificate="synthetic", broker=SimpleNamespace(changes=[]), token=str
    )

    class Child:
        def __init__(self, *args, **kwargs):
            self.stdin, self.stdout = StringIO(), StringIO("1\n")
            self.killed, self.reaped = False, False
            children.append(self)
            if len(children) == 6:
                self.stdin, self.stdout = streams

        def kill(self):
            self.killed = True
            if release and self is children[-1]:
                release()

        def wait(self, timeout=None):
            self.reaped = True

    def exercise(input_pipe, output_pipe, unblock=None):
        nonlocal streams, release
        streams, release = (input_pipe, output_pipe), unblock
        site_replay.run(
            site_replay.EXAMPLE,
            "2026-06-18T10:00:00Z",
            tmp_path / "out",
            on_batch=lambda *_: pytest.fail("unconfirmed batch reached the consumer"),
        )

    streams = release = None
    monkeypatch.setattr(subprocess, "Popen", Child)
    monkeypatch.setattr(site_replay, "receiver", lambda *a, **kw: nullcontext(service))
    yield exercise
    if release:
        assert all(c.killed for c in children)
    assert len(children) == 6
    assert all(c.reaped and c.stdin.closed and c.stdout.closed for c in children)


@pytest.mark.parametrize("reply", ["1", "0\n", "4\n", "01\n", "+1\n", " 1\n", "x\n"])
def test_invalid_reply_cannot_reach_batch(lab, reply):
    with pytest.raises(ConnectionError, match="invalid acknowledgement"):
        lab(StringIO(), StringIO(reply))


@pytest.mark.parametrize("stall", ["silent", "partial", "write", "flush"])
def test_stalled_frame_stops_workers_before_join(lab, monkeypatch, stall):
    monkeypatch.setattr(site_replay, "FRAME_TIMEOUT", 0.25, raising=False)
    read_fd, write_fd = os.pipe()
    unblock = Event()
    expired = Event()

    class Pipe(StringIO):
        def write(self, data):
            if stall == "write":
                unblock.wait(5)
            return super().write(data)

        def flush(self):
            if stall == "flush":
                unblock.wait(5)

    with os.fdopen(read_fd, "r") as reader, os.fdopen(write_fd, "wb", buffering=0) as writer:

        def release():
            writer.close()
            unblock.set()

        if stall == "partial":
            writer.write(b"1")
        elif stall != "silent":
            writer.write(b"1\n")
        # A broken implementation must fail the test instead of hanging the suite.
        guard = Timer(4, lambda: (expired.set(), release()))
        guard.start()
        try:
            with pytest.raises(TimeoutError, match="sender"):
                lab(Pipe(), reader, release)
        finally:
            guard.cancel()
            guard.join()
    assert not expired.is_set()


def test_one_budget_for_six_completed_replies(lab, monkeypatch):
    # All replies arrive but processing finishes after the shared deadline.
    now = 0.0
    wait = site_replay.wait

    def overrun(futures, timeout):
        nonlocal now
        assert len(futures) == 6 and timeout == site_replay.FRAME_TIMEOUT
        result = wait(futures, timeout=timeout)
        now += timeout + 1
        return result

    monkeypatch.setattr(site_replay, "time", SimpleNamespace(monotonic=lambda: now))
    monkeypatch.setattr(site_replay, "wait", overrun)
    with pytest.raises(TimeoutError, match="sender"):
        lab(StringIO(), StringIO("3\n"))


@pytest.mark.parametrize("fault", ["missing", "duplicate", "replaced"])
def test_frame_requires_exactly_one_report_per_active_site(lab, monkeypatch, fault):
    def broken_batch(history, start, *args, **kwargs):
        sites = list(site_replay.SITES)
        if fault == "missing":
            sites.pop()
        elif fault == "duplicate":
            sites.append(sites[0])
        else:
            sites[-1] = sites[0]
        yield start, [{"payload": {"site": site}} for site in sites]

    monkeypatch.setattr(site_replay, "frames", broken_batch)
    with pytest.raises(ValueError, match="sender frame"):
        lab(StringIO(), StringIO("1\n"))
