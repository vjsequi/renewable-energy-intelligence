"""ST-05B and ST-10C developer checks on the scoped day replay."""

import base64
import hashlib
import json
from html.parser import HTMLParser

import pytest

from clients.dashboard.site_map import PLACES
from simulator.portfolio_day import ENDS, Feed

PLACE = """Vega <norte> & "Río" d'Água"""
NOTE = """Revisar <lectura> & "señal" antes de las 14:00"""
EXCLUDED = "outside operator scope"


class ReplayDocument(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.tags = []
        self.text = []
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data)


def operator_feed():
    feed = Feed("operator")
    warning = {
        "type": "shortfall",
        "state": "active",
        "below": 0.1,
        "progress": 0,
        "required": 2,
        "next_action": NOTE,
    }
    samples = {
        "S01": {"mw": 1, "energy": 1 / 12, "warnings": [warning]},
        "S02": {"mw": 2, "energy": 2 / 12, "warnings": []},
        "S03": {"warnings": [{"next_action": EXCLUDED}]},
    }
    feed.append([{"at": ENDS[0], "sites": samples}])
    return feed


def policy_hash(text):
    digest = hashlib.sha256(text.encode()).digest()
    return "'sha256-" + base64.b64encode(digest).decode() + "'"


@pytest.mark.parametrize("live", [False, True], ids=["portable", "loopback"])
def test_replay_text_stays_in_its_context_and_policy_matches_emitted_bytes(monkeypatch, live):
    monkeypatch.setitem(PLACES, PLACE, PLACES["Mérida"])
    monkeypatch.delitem(PLACES, "Mérida")
    page = operator_feed().page(live=live)
    doc = ReplayDocument(page)
    assert EXCLUDED not in page
    assert PLACE in doc.text
    assert all(tag not in {"norte", "lectura"} for tag, _ in doc.tags)
    markers = [a for tag, a in doc.tags if tag == "a" and a.get("class") == "marker"]
    assert [a["href"] for a in markers] == ["#site-S01", "#site-S02"]
    assert markers[0]["aria-label"].startswith(PLACE + " · S01,")
    assert [a for tag, a in doc.tags if tag == "script"] == [{"type": "module"}]
    assert [a for tag, a in doc.tags if tag == "style"] == [{}]
    (policy,) = [
        a["content"]
        for tag, a in doc.tags
        if tag == "meta" and a.get("http-equiv") == "Content-Security-Policy"
    ]
    script = page.split('<script type="module">', 1)[1].split("</script>", 1)[0]
    style = page.split("<style>", 1)[1].split("</style>", 1)[0]
    assert policy.split("; ") == [
        "default-src 'none'",
        "script-src " + policy_hash(script),
        "style-src " + policy_hash(style),
        "connect-src 'self'" if live else "connect-src 'none'",
        "form-action 'none'",
        "base-uri 'none'",
    ]
    # Decode data as JSON without evaluating JavaScript.
    args = script.rsplit("mountDay(document,", 1)[1].removesuffix(");")
    assert "<" not in args
    meta, _, _, frames = json.loads("[" + args + "]")
    assert set(meta) == {"S01", "S02"}
    assert meta["S01"]["name"] == PLACE
    if live:
        assert frames is None
    else:
        (frame,) = frames
        assert set(frame["sites"]) == set(meta)
        assert frame["sites"]["S01"]["warnings"][0]["next_action"] == NOTE


@pytest.mark.parametrize(
    "revoked", ["generation_overview", "generation_energy", "solar_investigations"]
)
def test_replay_rechecks_each_grant_after_frames_are_buffered(revoked):
    feed = operator_feed()
    assert set(feed.read(0)["frames"][0]["sites"]) == {"S01", "S02"}
    grants = dict.fromkeys(
        ["generation_overview", "generation_energy", "solar_investigations"], feed.scope
    )
    grants[revoked] = ("S02",)
    feed.grants.replace("operator", grants)
    with pytest.raises(PermissionError):
        feed.page()
    with pytest.raises(PermissionError):
        feed.page(live=True)
    with pytest.raises(PermissionError):
        feed.read(0)
