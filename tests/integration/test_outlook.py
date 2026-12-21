from datetime import date, timedelta
from decimal import Decimal as D

import pytest

from services.calendar import day_ends, utc
from services.config.sites import SITES
from services.evidence.integrity import Notices
from services.read.outlook import Outlook
from services.summary.freeze import Archive, clock, hours
from simulator.outlook import issue, season

DAY = timedelta(days=1)
ONE = timedelta(minutes=1)
TARGET = date(2026, 6, 18)


def channels(book, scope, at, expected, action="portfolio_outlook", **options):
    from clients.chat.questions import ask
    from clients.mcp.tools import call
    from services.read.grants import Grants, Session
    from services.read.query import Reader
    from services.read.requests import dispatch
    from services.summary.publish import Cache

    user = Session("manager", True, at + ONE)
    grants = Grants(lambda: at)
    grants.replace(user.subject, {action: scope})
    reader = Reader(grants, None, Cache(), lambda row: None, outlook=Outlook(book))
    request = {"query": action, "page_size": 50, **options}
    for path in ("direct", "cache"):
        assert dispatch(reader, user, request, path=path)["value"] == expected
        for adapter in (call, ask):
            assert (
                adapter(reader, user, action, page_size=50, path=path, **options)["value"]
                == expected
            )


def actual(book, day, site, mwh, late=None, missing=False):
    ends = list(map(utc, day_ends(day)))
    # Flat output in this isolated scoring fixture. Final slot absorbs any residual.
    power = D(mwh) * 12 / len(ends)
    values = {end: power for end in ends}
    values[ends[-1]] = D(mwh) * 12 - sum(list(values.values())[:-1])
    if missing:
        del values[ends[0]]
    return book.record(day, site, values, late or ends[-1] + ONE)


def test_c16_c68_c74_snapshot(dbt_hour):
    book = Archive(dbt_hour)
    api = Outlook(book)
    at = clock(TARGET)
    scope = ("S01", "W01")
    a = issue(book, TARGET, "W01", 1, [12] * 3 + [0] * 21, inferred=True, age=360)
    issue(book, TARGET, "S01", 1, [0] * 9 + [1500] * 4 + [0] * 11)
    issue(book, TARGET, "W01", 2, [12] * 24)
    book.capture(TARGET, at)
    later = at + 4 * ONE
    book.freeze(TARGET, later)
    book.freeze(TARGET, later + ONE)
    frozen = api.forecast(scope, TARGET, later)
    channels(book, scope, later, frozen)
    assert frozen["mwh"] == 100 and frozen["runs"]["W01"]["inferred"]
    assert frozen["runs"]["W01"]["id"] == a.id
    assert frozen["created"] == later and frozen["cutoff"] == at
    latest = api.forecast(scope, TARGET, later, "latest")
    channels(book, scope, later, latest, kind="latest")
    assert latest["mwh"] == 520
    assert dbt_hour.sql(
        "select count(*) from fct_outlooks where kind='frozen' and site='W01'"
    ).fetchone() == (72,)
    other = TARGET + DAY
    book.freeze(other, clock(other) + ONE)
    assert api.forecast(scope, other, clock(other) + ONE)["status"] == "Unavailable"


@pytest.mark.parametrize("target", [date(2026, 3, 29), TARGET, date(2026, 10, 25)])
def test_c17_missing(dbt_hour, target):
    book = Archive(dbt_hour)
    n = len(hours(target))
    for site in SITES:
        issue(book, target, site, 1, [None if site == "S01" else 0] + [0] * (n - 1))
    book.freeze(target, clock(target))
    report = Outlook(book).forecast(tuple(SITES), target, clock(target))
    assert (report["eligible"], report["expected"], report["status"]) == (
        6 * n - 1,
        6 * n,
        "Partial",
    )
    assert report["mwh"] == 0 and report["missing"][0]["site"] == "S01"
    assert len(report["hours"]) == n
    later = Outlook(book).forecast(
        tuple(SITES), target, clock(target) + timedelta(hours=7), "latest"
    )
    assert later["status"] == "Unavailable" and later["mwh"] is None


def test_c18_c73_c82_scoring_revisions(dbt_hour):
    flags = Notices(lambda item: None)
    book = Archive(dbt_hour, notices=flags)
    api = Outlook(book)
    scope = ("S01", "W01")
    # Day two has the short clock-change day as its most recent complete baseline.
    d = date(2026, 3, 30)

    def pair(day, solar, wind, missing=False):
        actual(book, day, "S01", solar)
        return actual(book, day, "W01", wind, missing=missing)

    pair(d - 2 * DAY, 38, 50)
    pair(d - DAY, 38, 50)
    for i in range(3):
        day = d + i * DAY
        issue(book, day, "S01", 1, [0] * 8 + [1500] * 4 + [0] * 12)
        issue(book, day, "W01", 1, [12] * (3 + i) + [0] * (21 - i))
        book.freeze(day, clock(day))
    pair(d, 40, 50)
    pair(d + DAY, 40, 85)
    pair(d + 2 * DAY, 40, 50, True)
    now = clock(d + 5 * DAY)

    def score(sites=scope):
        return api.accuracy(sites, d + 2 * DAY, now)

    start = score()
    assert start["primary"]["count"] == 2
    assert start["primary"]["mae"] == D("7.5") and start["primary"]["bias"] == D("2.5")
    assert start["common"]["mae"] == 10 and start["baseline"]["bias"] == -2
    assert score(("S01",))["primary"]["count"] == 3
    assert len(start["days"]) == 30 and start["days"][1]["comparison_exclusion"] == "clock mismatch"
    first = start["days"][2]
    base = flags.set(book.actual_key("S01", d - 2 * DAY, 1), "disputed", "review")
    assert score()["common"]["count"] == 0 and score()["primary"] == start["primary"]
    flags.set(book.actual_key("S01", d - 2 * DAY, 1), "cleared", "independent", base)
    key = book.frozen[d]["S01"]["rows"][8]["source"]
    warning = flags.set(key, "disputed", "review")
    assert api.forecast(scope, d, now)["warning"]
    assert score()["primary"]["bias"] == -5 and score(("W01",))["primary"]["count"] == 2
    second = book.frozen[d + DAY]["S01"]["rows"][8]["source"]
    blocked = flags.set(second, "disputed", "review")
    assert score()["primary"]["mae"] is None
    blocked = flags.set(second, "confirmed", "compromised", blocked)
    assert score()["primary"]["count"] == 0
    flags.set(second, "cleared", "independent", blocked)
    flags.set(key, "cleared", "independent", warning)
    assert score()["primary"] == start["primary"]
    actual(book, d, "W01", 55, now)
    revised = score()
    channels(book, scope, now, revised, "forecast_accuracy", through=(d + 2 * DAY).isoformat())
    assert revised["primary"]["mae"] == 5 and revised["primary"]["bias"] == 0
    assert revised["baseline"]["bias"] == -7 and revised["days"][2]["forecast"] == first["forecast"]
    assert dbt_hour.sql("select count(distinct evidence) from fct_scores").fetchone()[0] >= 5


def test_short_season(dbt_hour):
    book = Archive(dbt_hour)
    season(book, date(2026, 3, 28), 3, seed=8)
    assert [len(book.frozen[date(2026, 3, d)]["W02"]["rows"]) for d in (28, 29, 30)] == [24, 23, 24]
    assert dbt_hour.sql("select count(*) from raw.actual_revisions").fetchone() == (18,)


def test_scoped_season_export_and_rollover(dbt_hour):
    from clients.dashboard.outlook import page
    from simulator.outlook import add_months, report

    assert add_months(date(2026, 10, 1), 6) == date(2027, 4, 1)
    book = Archive(dbt_hour)
    season(book, TARGET, 2, seed=8)
    data = report(book, TARGET, TARGET + 2 * DAY, 8, ("S01",))
    text = page(data)
    from clients.dashboard.playback import serialize

    assert serialize(data) in text and data["sites"] == {"S01": {"name": "Mérida", "tech": "solar"}}
    assert all(site not in text for site in SITES if site != "S01") and "Tabernas" not in text
    assert "connect-src 'none'" in text and "unsafe-inline" not in text
    assert data["frozen"]["target"] == data["latest"]["target"] == "2026-06-21"
    assert len(data["series"]["all"]["history"]) == 2


def test_c74_rebuild_from_durable_manifest_and_retry(dbt_hour):
    at = clock(TARGET)
    book = Archive(dbt_hour)
    issue(book, TARGET, "S01", 1, [0] * 9 + [1500] * 4 + [0] * 11)
    book.capture(TARGET, at)
    rebuilt = Archive(dbt_hour)
    rebuilt.freeze(TARGET, at + 4 * ONE)
    again = Archive(dbt_hour)
    again.freeze(TARGET, at + 5 * ONE)
    result = Outlook(again).forecast(("S01",), TARGET, at + 6 * ONE)
    assert result["mwh"] == 40 and result["created"] == at + 4 * ONE
    assert dbt_hour.sql("select count(*) from raw.outlook_revisions").fetchone() == (1,)


def test_c82_cached_pages_and_actuals_after_restart(dbt_hour):
    from services.read.grants import Grants, Session
    from services.read.query import Reader
    from services.summary.publish import Cache

    now = clock(TARGET + 3 * DAY)
    flags = Notices(lambda row: None)
    book = Archive(dbt_hour, notices=flags)
    issue(book, TARGET, "W01", 1, [12] * 24)
    book.freeze(TARGET, clock(TARGET))
    actual(book, TARGET, "W01", 479)
    book = Archive(dbt_hour, notices=flags)
    user = Session("manager", True, now + ONE)
    grants = Grants(lambda: now)
    grants.replace("manager", {"portfolio_outlook": ["W01"], "forecast_accuracy": ["W01"]})
    reader = Reader(grants, None, Cache(), lambda row: None, outlook=Outlook(book))

    def score(**fields):
        return reader.query(user, "forecast_accuracy", **fields)

    def forecast(**fields):
        return reader.query(user, "portfolio_outlook", target=TARGET.isoformat(), **fields)

    first, old = score(), forecast()
    assert first["value"]["primary"]["mae"] == 1
    assert len(score(page_token=first["next_page"])["value"]["days"]) == 5
    source = book.frozen[TARGET]["W01"]["rows"][1]["source"]
    flags.set(source, "disputed", "independent review")
    assert forecast(known_version=old["version"])["value"]["warning"]
    assert score(known_version=first["version"])["value"]["primary"]["count"] == 0
    with pytest.raises(PermissionError):
        score(page_token=first["next_page"])


def test_before_freeze_integrity_and_channel_retest(dbt_hour):
    from clients.chat.questions import question
    from clients.mcp.tools import invoke
    from services.read.grants import Grants, Session
    from services.read.query import Reader
    from services.read.requests import Delegations
    from services.read.windows import WindBook
    from services.summary.publish import Cache

    book = Archive(dbt_hour)
    now = clock(TARGET)
    run = issue(book, TARGET, "W01", 1, [12] * 24)
    key = WindBook.input_key("W01", run.id, hours(TARGET)[0], "hub_wind")
    rev = book.notices.set(key, "disputed", "source review")
    book.freeze(TARGET, now)
    grants = Grants(lambda: now)
    grants.replace("manager", {"portfolio_outlook": ["W01"]})
    user = Session("manager", True, now + ONE)
    reader = Reader(grants, None, Cache(), lambda row: None, outlook=Outlook(book))
    authority = Delegations(grants.clock)

    def check(kind, status, eligible):
        action = "portfolio_outlook"

        def token(channel):
            return authority.issue(user, channel, action, ["W01"])

        direct = reader.query(user, action, kind=kind, path="direct")["value"]
        assert direct["status"] == status and direct["eligible"] == eligible
        assert reader.query(user, action, kind=kind)["value"] == direct
        assert invoke(reader, authority, token("mcp"), action, {"kind": kind})["value"] == direct
        assert (
            question(
                reader,
                authority,
                token("chat"),
                "tomorrow forecast" if kind == "frozen" else "latest forecast",
            )["value"]
            == direct
        )

    check("frozen", "Partial", 23)
    check("latest", "Partial", 23)
    book.notices.set(key, "cleared", "independent", rev)
    check("latest", "Complete", 24)
    check("frozen", "Partial", 23)


def test_outlook_export_preserves_dbt_catalog(tmp_path):
    import duckdb

    from simulator.live import build_views

    destination = tmp_path / "my_forecasts.duckdb"
    path = build_views(tmp_path, filename=destination.name)
    assert path == destination
    with duckdb.connect(str(path), read_only=True) as db:
        assert db.sql("select count(*) from fct_outlooks").fetchone() == (0,)
        assert db.sql("select count(*) from fct_scores").fetchone() == (0,)


def test_c71_c72_all_read_paths(dbt_hour):
    from services.read.maintenance import Schedule, Window
    from services.summary.freeze import Factor

    hour = hours(TARGET)[10]
    due = clock(TARGET)
    later = due + ONE
    plan = Schedule(
        [
            Window("a", "S01", hour + 15 * ONE, hour + 30 * ONE, due, 1),
            Window("b", "S01", hour + 20 * ONE, hour + 45 * ONE, due, 1),
            Window("b", "S01", hour + 20 * ONE, hour + 45 * ONE, later, 2, True),
        ]
    )
    book = Archive(dbt_hour, plan=plan, changes=[Factor("S01", hour + 30 * ONE, due, D("0.8"))])
    issue(book, TARGET, "S01", 1, [800] * 24)
    issue(book, TARGET, "W01", 1, [24] * 24)
    book.freeze(TARGET, due)
    scope = ("S01", "W01")
    for kind, expected in [("frozen", D("3.3")), ("latest", D("4.9"))]:
        report = Outlook(book).forecast(scope, TARGET, later, kind)
        row = report["hours"][10]["by_site"]
        assert row["S01"]["central"] == expected and row["W01"]["higher"] == 0
        assert row["W01"]["lower"] == 20
        channels(book, scope, later, report, kind=kind)
