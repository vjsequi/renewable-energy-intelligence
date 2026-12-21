from html.parser import HTMLParser

from clients.dashboard.render import snapshot


class MapLinks(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.targets = {}
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            assert values["id"] not in self.targets
            self.targets[values["id"]] = tag
        if tag == "a":
            self.links.append(values["href"])


def page(scope, sites, investigations):
    return snapshot(
        {
            "scope": scope,
            "overview": {
                "status": "Complete",
                "sites": [{"site": s, "status": "Reported", "mw": 1} for s in sites],
            },
            "value": [
                {"site": s, "group": 1, "warnings": [], "calculation": {}} for s in investigations
            ],
        }
    )


def test_map_between_banner_and_coverage_links_to_existing_details():
    html = page(["S01", "S02"], ["S01", "S02"], ["S01"])
    assert (
        html.index('class="metrics"')
        < html.index('class="site-map"')
        < html.index('class="coverage"')
    )
    parsed = MapLinks(html)
    assert parsed.links == ["#site-S01", "#coverage-S02"]
    assert parsed.targets["site-S01"] == "article"
    assert parsed.targets["coverage-S02"] == "li"
    assert "S03" not in html and "W01" not in html
    assert "connect-src 'none'" in html


def test_map_uses_only_scoped_overview_sites_and_handles_empty_snapshots():
    assert not MapLinks(page([], ["S02"], [])).links
    assert not MapLinks(page(["S01"], [], [])).links
    assert 'class="site-map"' not in page([], [], [])
    assert MapLinks(page(["S01", "S02", "S03"], ["S02"], [])).links == ["#coverage-S02"]
    assert not MapLinks(page(["unregistered"], ["unregistered"], [])).links


def test_site_names_come_from_nearby_places_and_keep_the_original_links(monkeypatch):
    from services.config.sites import SITES

    ids = ["S01", "S02", "S03"]
    html = page(ids, ids, ids)
    for code, place in zip(
        ids, ["A Mezquita", "Vilariño de Conso", "Castro Caldelas"], strict=True
    ):
        assert place in html and f'href="#site-{code}"' in html
        assert f'aria-label="{place} · {code}' in html
    assert 'role="tooltip"' in html
    assert "Castro Caldelas" not in page(ids[:2], ids[:2], ids[:2])
    monkeypatch.setitem(SITES, "S04", dict(SITES["S01"]))
    shared = page(["S01", "S04"], ["S01", "S04"], ["S01", "S04"])
    assert 'aria-label="A Mezquita · S01' in shared
    assert 'aria-label="A Mezquita · S04' in shared
    assert MapLinks(shared).links == ["#site-S01", "#site-S04"]


def test_new_site_coordinates_drive_the_map_and_unusable_ones_do_not_break_it(monkeypatch):
    from services.config.sites import SITES

    monkeypatch.setitem(SITES, "S10", dict(SITES["S01"], location=[40.42, -3.70]))
    html = page(["S10"], ["S10"], [])
    assert 'aria-label="Madrid · S10' in html
    assert 'data-lat="40.42" data-lon="-3.7"' in html
    for invalid in (None, [], ["invalid", 0], [float("nan"), 1], [92, 5]):
        monkeypatch.setitem(SITES, "S10", dict(SITES["S01"], location=invalid))
        result = page(["S10", "S01"], ["S10", "S01"], [])
        assert MapLinks(result).links == ["#coverage-S01"]
        assert 'id="coverage-S10"' in result
