import json
from datetime import datetime
from pathlib import Path

import pytest


@pytest.fixture
def fixture():
    return json.loads((Path(__file__).parent / "fixtures/manifest.json").read_text())


@pytest.fixture
def start(fixture):
    return datetime.fromisoformat(fixture["base_utc"])


@pytest.fixture
def clock(start):
    class Clock:
        now = start

        def __call__(self):
            return self.now

    return Clock()


@pytest.fixture
def evidence():
    return []


@pytest.fixture
def broken_writer():
    def unavailable(*args):
        raise OSError("offline")

    return unavailable
