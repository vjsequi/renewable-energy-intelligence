"""Independent checks for the Stage 5 synthetic forecast comparison."""

from datetime import date
from decimal import Decimal as D

import pytest

from services.summary.freeze import Archive


@pytest.mark.parametrize(
    "start,slots,folds",
    [
        (date(2026, 3, 28), 5112, []),
        (date(2026, 10, 24), 5256, [0, 1]),
    ],
)
def test_clock_change_preserves_every_slot_and_rejects_late_run_at_freeze(
    dbt_hour, start, slots, folds
):
    from simulator.assessment.review import simulate

    book = Archive(dbt_hour)
    latest, checks = simulate(book, start, 3, seed=8)
    assert sum(row["slots"] for row in checks) == slots
    assert sum(row["hours"] for row in checks) == slots // 12
    assert sum(row["valid_early"] for row in checks) == slots // 12
    assert sum(row["valid_update"] for row in checks) == slots // 12
    assert len(checks) == 18
    day = start.replace(day=start.day + 1)
    assert next(row for row in checks if row["day"] == day)["two_am"] == folds
    for site, snapshot in book.frozen[day].items():
        assert snapshot["run"]["revision"] == 1
        assert latest[day]["runs"][site]["revision"] == 2
        assert latest[day]["runs"][site]["available"] > snapshot["at"]
    assert latest[day]["mwh"] != sum(
        r["central"] for site in book.frozen[day].values() for r in site["rows"]
    )


def test_partial_latest_does_not_remove_frozen_primary_and_pairs_stay_common():
    from simulator.assessment.review import metrics

    # Forecast minus actual: +10 then -5, but only day one has complete latest coverage.
    rows = [
        {"error": D(10), "latest_error": D(-1), "baseline_error": D(-2)},
        {"error": D(-5), "latest_error": None, "baseline_error": D(7)},
        {"error": None, "latest_error": None, "baseline_error": None},
    ]
    scores = metrics(rows)
    assert scores["primary"]["count"] == 2
    assert scores["primary"]["mae"] == D("7.5")
    assert scores["primary"]["bias"] == D("2.5")
    assert [scores[k]["count"] for k in ("frozen", "latest", "persistence")] == [1, 1, 1]
    assert scores["frozen"]["mae"] == 10
    assert scores["latest"]["bias"] == -1
    assert scores["persistence"]["bias"] == -2
    assert metrics(rows[2:])["primary"]["mae"] is None


def test_revised_actual_changes_primary_but_never_leaks_into_persistence(dbt_hour):
    from services.read.outlook import Outlook
    from services.summary.freeze import DAY, HOUR, clock, membership
    from simulator.assessment.review import daily_scores
    from simulator.outlook import issue

    book = Archive(dbt_hour)
    api = Outlook(book)
    first = date(2026, 6, 1)
    target = date(2026, 6, 3)
    latest = {}
    for day in (first, first + DAY, target):
        issue(book, day, "W01", 1, [0] * 24)
        issue(book, day, "W01", 2, [12] * 23 + [None if day == first else 12])
        book.freeze(day, clock(day))
        latest[day] = api.forecast(("W01",), day, clock(day) + 2 * HOUR, "latest")
        ends = membership("W01", day)
        complete = dict.fromkeys(ends, 1)
        if day == first + DAY:
            del complete[ends[-1]]
        book.record(day, "W01", complete, ends[-1])

    # The correction arrives exactly at the later target's cutoff. R38 requires
    # persistence evidence strictly before this clock. Repeat the corrected day.
    corrected = dict.fromkeys(membership("W01", first), 2)
    key = book.record(first, "W01", corrected, clock(target))
    assert book.record(first, "W01", corrected, clock(target) + HOUR) == key
    assert len(book.actuals["W01", first]) == 2

    final, partial, initial = daily_scores(api, ("W01",), latest)
    assert final["baseline_day"] == "2026-06-01"
    assert final["baseline_mwh"] == 24 and final["baseline_error"] == 0
    assert final["latest_error"] == 456 and final["error"] == -24
    assert partial["exclusion"] == "incomplete actual"
    assert partial["error"] is partial["latest_error"] is None
    assert initial["error"] == -48 and initial["latest_error"] is None
    assert initial["comparison_exclusion"] == "no complete baseline"


def test_month_boundary_does_not_extend_thirty_day_score_or_shift_local_target(dbt_hour):
    from services.read.outlook import Outlook
    from simulator.assessment.review import daily_scores, simulate

    book = Archive(dbt_hour)
    latest, _ = simulate(book, date(2026, 3, 29), 4, seed=3)
    rows = daily_scores(Outlook(book), ("W01",), latest)
    assert [row["day"] for row in rows] == ["2026-04-01", "2026-03-31", "2026-03-30", "2026-03-29"]
    assert rows[1]["comparison_exclusion"] == "clock mismatch"
    assert rows[1]["baseline_error"] is None and rows[1]["error"] is not None
    assert rows[0]["comparison_exclusion"] is None


def test_retried_original_after_late_correction_does_not_restore_stale_power(start):
    from services.intake.staging import Reading, winners
    from simulator.gateways import attempts, generate

    first, _ = generate("S01", start, 71, fault="frozen", previous=4.2)
    correction, _ = generate("S01", start, 71, fault="frozen", previous=3.9)
    deliveries = attempts([first], {"S01": [0, 481]}) + attempts([correction], {"S01": [480]})
    received = [
        Reading("S01", start, event["submission"], at, 1, D(str(event["payload"]["power_mw"])))
        for at, event in deliveries
    ]
    result = winners(reversed(received))
    assert result.duplicates == 1
    assert len(result.values) == 1
    assert result.values["S01", start].mw / 12 == D("0.325")


def test_last_thirty_days_do_not_backfill_exclusion_from_start_of_month():
    from simulator.assessment.report import periods

    rows = [
        {"day": f"2026-07-{d:02}", "error": D(2), "latest_error": D(-1), "baseline_error": D(3)}
        for d in range(31, 0, -1)
    ]
    rows[0].update(error=None, latest_error=None, baseline_error=None)
    rows[-1].update(error=D(62))
    scores = periods(rows)
    assert scores["Last 30 days"]["primary"]["count"] == 29
    assert scores["Last 30 days"]["primary"]["mae"] == 2
    assert scores["2026-07"]["primary"]["count"] == 30
    assert scores["2026-07"]["primary"]["mae"] == 4


def test_seasonality_uses_capacity_hours_and_all_hours_for_the_weather_mean():
    from simulator.assessment.report import seasonality

    rows = [
        {
            "site": "S01",
            "hours": 23,
            "energy": 115,
            "early_sum": 2300,
            "valid_early": 23,
            "update_sum": 2200,
            "valid_update": 22,
        },
        {
            "site": "S02",
            "hours": 23,
            "energy": 0,
            "early_sum": 4600,
            "valid_early": 23,
            "update_sum": 4500,
            "valid_update": 23,
        },
    ]
    solar = seasonality(rows, "solar")
    assert solar["capacity_factor"] == D(11500) / D(506)
    assert solar["frozen_mean"] == 150
    assert solar["latest_mean"] == D(6700) / D(45)
    rows[0].update(energy=None)
    assert seasonality(rows, "solar")["capacity_factor"] is None


def test_energy_totals_use_only_the_same_four_comparable_values():
    from simulator.assessment.report import energy_totals

    complete = {
        "actual_mwh": D(9),
        "forecast_mwh": D(10),
        "latest_mwh": D(8),
        "baseline_mwh": D(11),
        "error": D(1),
        "latest_error": D(-1),
        "baseline_error": D(2),
    }
    clock_mismatch = complete | {"baseline_error": None}
    missing_update = complete | {"latest_error": None, "latest_mwh": None}
    assert energy_totals([complete, clock_mismatch, missing_update]) == (9, 10, 8, 11)
    assert energy_totals([clock_mismatch]) == (None,) * 4
