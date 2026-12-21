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
