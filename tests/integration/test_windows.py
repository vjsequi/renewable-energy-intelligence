from datetime import timedelta
from decimal import Decimal

import pytest

from services.calendar import utc


def test_c69_revised_run_paging_and_evidence(wind):
    wind.add("A", [11, 10, 10, 10, 11])
    a = wind.read()
    assert a["totals"] == {"Candidate": 3, "Unknown": 43, "Failed": 0}
    assert [(w["start"].hour, w["rank"], w["margins"]["gust"]) for w in a["windows"][:3]] == [
        (11, 1, 2),
        (10, 2, 1),
        (12, 3, 1),
    ]
    first = wind.query(page_size=1)
    second = wind.query(page_size=1, page_token=first["next_page"])
    assert second["value"]["windows"][0]["rank"] == 2
    pin = a["comparison_id"]
    wind.add("B", [11, 10, 13, 10, 11], changes={1: {"wind10": None}}, revision=2)
    old = wind.read(comparison_id=pin)
    assert old["newer_version"] == "B" and old["historical"] and old["totals"] == a["totals"]
    assert old["windows"][0]["rank"] == 1 and not old["windows"][0]["current"]
    with pytest.raises(PermissionError):
        wind.query(page_size=1, page_token=first["next_page"])
    b = wind.read(comparison_id=pin, refresh=True)
    assert b["comparison_id"] != pin and b["previous_id"] == pin
    assert b["totals"] == {"Candidate": 0, "Unknown": 45, "Failed": 1}
    gap = b["windows"][0]
    assert gap["partial"] and gap["gaps"][0]["variable"] == "wind10"
    assert gap["breaches"][0]["margin"] == -1
    assert gap["first_breach"]["hour"].hour == 12
    assert gap["status"] == "Unknown" and b["windows"][2]["status"] == "Failed"
    assert gap["status_changed"] and [t.hour for t in gap["changed_hours"]] == [11, 12]
    assert wind.read(comparison_id=pin)["windows"][0]["rank"] == 1


@pytest.mark.parametrize(
    "when,end",
    [("2026-03-29T01:00+01:00", "05:00 +0200"), ("2026-10-25T01:00+02:00", "03:00 +0100")],
)
def test_c70_repeated_or_skipped_hour(wind, when, end):
    wind.clock.now = utc(when)
    wind.add("A", [10, 12, 11], changes={1: {"wind10": 8, "rain": 0.5}})
    a = wind.read()
    w = a["windows"][0]
    assert w["status"] == "Candidate" and w["end"].strftime("%H:%M %z") == end
    assert w["margins"] == {"gust": 0, "rain": 0, "wind10": 0}
    if "10-25" in when:
        assert [x["hour"].strftime("%H %z") for x in w["checks"][::3]] == [
            "01 +0200",
            "02 +0200",
            "02 +0100",
        ]
    wind.add("B", [10, None, 11], revision=2)
    assert wind.read()["windows"][0]["status"] == "Unknown"
    wind.advance(minutes=10)
    r = wind.read(comparison_id=a["comparison_id"], refresh=True)
    assert len(r["windows"]) == 45 and r["elapsed"] == [w["start"]]


def test_c14_st02b_invalidate_pin_keep_independent_breach(wind):
    wind.add("A", [10, 13, 14], changes={1: {"wind10": 9, "rain": 0.7}})
    a = wind.read()
    w = a["windows"][0]
    assert w["status"] == "Failed" and w["margins"]["gust"] == -2
    assert [x["variable"] for x in w["breaches"]] == ["wind10", "gust", "rain", "gust"]
    assert w["margins"]["rain"] == Decimal("-0.2")
    wind.dispute("A", 1, "wind10")
    old = wind.read(comparison_id=a["comparison_id"])
    assert old["integrity_warning"] and old["historical"]
    new = wind.read(comparison_id=a["comparison_id"], refresh=True)["windows"][0]
    assert new["status"] == "Unknown" and new["gaps"][0]["reason"] == "input_disputed"
    assert new["first_breach"]["variable"] == "gust" and new["first_breach"]["margin"] == -1
    wind.origin.available = False
    assert wind.read()["totals"]["Unknown"] == 46
    assert wind.read(comparison_id=a["comparison_id"])["integrity_warning"]


def test_c68_complete_without_backfill(wind):
    wind.add("A", [10] * 15, inferred=True)
    wind.advance(hours=6)
    at = wind.clock.now
    wind.add(
        "B",
        [10, None, 11, 11],
        seen=at - timedelta(minutes=2),
        issued=at - timedelta(minutes=5),
        last=at + timedelta(minutes=1),
    )
    a = wind.read()
    assert a["run"]["id"] == "A" and a["run"]["inferred"] and a["delayed"]
    wind.advance(minutes=1)
    b = wind.read()
    assert b["run"]["id"] == "B" and b["windows"][0]["status"] == "Unknown"
    assert len(b["windows"]) == 45 and b["windows"][0]["gaps"][0]["variable"] == "gust"


def test_c14_support_and_margin_precision(wind):
    wind.add(
        "A",
        [10, 12, 11, 10, 13, 11],
        changes={
            0: {"wind10": 8, "rain": 0.5},
            1: {"wind10": 7, "rain": 0.5},
            3: {"wind10": 8.00001},
            5: {"wind10": None, "hub_wind": 5},
        },
    )
    result = wind.read()
    assert result["totals"]["Candidate"] == 1
    assert result["windows"][1]["first_breach"]["margin"] == Decimal("-0.00001")
    assert result["windows"][3]["status"] == "Unknown"
    # 8.00001 at 13:00 is a breach before the 14:00 gust, even with missing wind at 15:00.
    assert [(b["hour"].hour, b["variable"]) for b in result["windows"][3]["breaches"]] == [
        (13, "wind10"),
        (14, "gust"),
    ]


@pytest.mark.parametrize("role,sites", [("portfolio", ["W01", "W02", "W03"]), ("planner", ["W01"])])
def test_wind_map_refresh_and_scope(dbt_hour, role, sites):
    import json
    from html.parser import HTMLParser
    from pathlib import Path

    from simulator.portfolio import dashboard, prepare

    pilot, user = prepare(dbt_hour, role)
    try:
        html = dashboard(pilot, user)
        assert "Simulation only. No work authorization." in html
        assert "connect-src 'none'" in html
        assert "Wind maintenance" in html

        class Check(HTMLParser):
            def handle_starttag(self, tag, attrs):
                item = dict(attrs)
                if "id" in item:
                    assert item["id"] not in ids
                    ids.add(item["id"])
                if tag == "a":
                    links.append(item["href"])

        ids = set()
        links = []
        Check().feed(html)
        assert all(link[1:] in ids for link in links)
        for site in sites:
            assert "#site-" + site in links
        data = json.loads(
            html.split('<script id="wind-data" type="application/json">')[1].split("</script>")[0]
        )
        assert list(data) == sites
        for a, b in data.values():
            assert a["historical"] and a["newer_version"] == b["run"]["id"]
            assert len(a["windows"]) == len(b["windows"]) == 46
            assert b["previous_id"] == a["comparison_id"] and not b["historical"]
            assert any(row["status_changed"] for row in b["windows"])
        if role == "planner":
            assert "S01" not in html and "W02" not in html and "La Muela" not in html
            assert 'class="tech-filter"' not in html
        else:
            assert "#site-S01" in links
            assert "Plants to review<strong>3</strong>" in html
            assert html == Path("examples/portfolio-operations.html").read_text()
    finally:
        pilot.close()


@pytest.mark.parametrize("path", ["direct", "cache"])
def test_wind_untrusted_run_and_command_refusal(planner, path):
    from collectors.forecasts import Assembly
    from collectors.provenance import Origin

    foreign = Origin("other", "other.invalid", "r1")
    with pytest.raises(PermissionError):
        planner.book.publish(Assembly("foreign", foreign, "model", "W01", planner.clock(), None, 1))
    run = planner.add("A", [10, 10, 10])
    pin = planner.read(path=path)["comparison_id"]
    with pytest.raises(PermissionError):
        planner.query(path=path, comparison_id=pin, command="start turbine")
    run.hours["W01", planner.clock()]["gust"] = 0
    assert planner.read(path=path, comparison_id=pin)["integrity_warning"]
    assert planner.read(path=path, comparison_id=pin, refresh=True)["totals"]["Unknown"] == 46


def test_technology_filters_use_scoped_energy_and_power(dbt_hour):
    from simulator.portfolio import dashboard, prepare

    pilot, user = prepare(dbt_hour, "portfolio")
    try:
        page = dashboard(pilot, user)
        assert page.count('class="tech-filter"') == 2
        for tech, power, energy in [
            ("all", "35.6", "35.8"),
            ("solar", "17.6", "17.8"),
            ("wind", "18", "18"),
        ]:
            banner = page.split(f'data-banner="{tech}"', 1)[1].split("</section>", 1)[0]
            assert f"<strong>{power} MW</strong>" in banner
            assert f"<strong>{energy} MWh</strong>" in banner
            count = 6 if tech == "all" else 3
            assert f"<strong>{count} / {count}</strong>" in banner
        assert "SIM-S01" in page and "MeteoGalicia" not in page
        assert page.count('class="site-summary"') == 6
        assert 'data-icon="sun"' in page and 'data-icon="turbine"' in page
    finally:
        pilot.close()


def test_synthetic_wind_sites_stress_different_limits(dbt_hour):
    import json

    from simulator.portfolio import dashboard, prepare

    pilot, user = prepare(dbt_hour, "portfolio")
    try:
        page = dashboard(pilot, user)
        runs = json.loads(
            page.split('<script id="wind-data" type="application/json">')[1].split("</script>")[0]
        )
        for index in (0, 1):
            hours = {
                s: [values for _, values in sorted(pair[index]["hours"].items())]
                for s, pair in runs.items()
            }
            assert any(row["rain"][3] for row in hours["W01"])
            for row in hours["W02"][6:14]:
                assert row["wind10"][3] and not row["gust"][3] and not row["rain"][3]
            for row in hours["W03"][8:17]:
                assert row["gust"][3] and not row["wind10"][3] and not row["rain"][3]
    finally:
        pilot.close()


def test_missing_wind_report_keeps_solar_totals_complete(dbt_hour):
    from simulator.portfolio import END, dashboard, prepare

    dbt_hour.execute("delete from raw.attempts where site='W02' and slot_end=?", [END])
    pilot, user = prepare(dbt_hour, "portfolio")
    try:
        page = dashboard(pilot, user)
        for tech, power, count, energy in [
            ("all", "29.6", "5 / 6", "35.3"),
            ("solar", "17.6", "3 / 3", "17.8"),
            ("wind", "12", "2 / 3", "17.5"),
        ]:
            banner = page.split(f'data-banner="{tech}"', 1)[1].split("</section>", 1)[0]
            assert f"<strong>{power} MW</strong>" in banner
            assert f"<strong>{count}</strong>" in banner
            assert f"<strong>{energy} MWh</strong>" in banner
            assert ("Partial" in banner) == (tech != "solar")
    finally:
        pilot.close()
