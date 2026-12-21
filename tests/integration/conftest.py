"""Exercise the same full comparison on every adapter and read path."""

import pytest


@pytest.fixture
def wind(planner, monkeypatch):
    from clients.chat.questions import ask
    from clients.mcp.tools import call
    from services.read.requests import dispatch

    original = planner.read

    def read(**opts):
        body = original(**opts)
        fields = {"sites": ["W01"], "page_size": 50} | opts
        for path in ("direct", "cache"):
            for fn in (ask, call):
                assert (
                    fn(planner.reader, planner.user, "wind_windows", path=path, **fields)["value"]
                    == body
                )
            result = dispatch(
                planner.reader, planner.user, {"query": "wind_windows"} | fields, path=path
            )
            assert result["value"] == body
        return body

    monkeypatch.setattr(planner, "read", read)
    return planner
