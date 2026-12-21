"""Reproduce the Stage 5 February–July 2026 synthetic assessment on stdout."""

from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from services.config.sites import SITES
from services.read.outlook import Outlook
from services.summary.freeze import Archive
from simulator.assessment.review import (
    SEED,
    START,
    STOP,
    common_dates,
    daily_scores,
    metrics,
    simulate,
)
from simulator.live import build_views


def periods(rows):
    """The reader returns newest first. Filter exclusions only after slicing dates."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["day"][:7]].append(row)
    return {
        "Last 30 days": metrics(rows[:30]),
        "Six months": metrics(rows),
        **{month: metrics(groups[month]) for month in sorted(groups)},
    }


def seasonality(rows, tech):
    sites = [row for row in rows if SITES[row["site"]]["tech"] == tech]
    capacity_hours = sum(SITES[r["site"]]["rating_mw"] * r["hours"] for r in sites)
    energy = [r["energy"] for r in sites]

    def mean(field):
        n = sum(r[f"valid_{field}"] for r in sites)
        return D(sum(r[f"{field}_sum"] for r in sites)) / n if n else None

    return {
        "capacity_factor": D(100) * sum(energy) / capacity_hours
        if capacity_hours and None not in energy
        else None,
        "frozen_mean": mean("early"),
        "latest_mean": mean("update"),
    }


def energy_totals(rows):
    comparable = common_dates(rows)
    columns = ("actual_mwh", "forecast_mwh", "latest_mwh", "baseline_mwh")
    return tuple(sum(r[key] for r in comparable) if comparable else None for key in columns)


def number(value):
    return "—" if value is None else f"{value:,.2f}"


def score(pair):
    return "—" if not pair["count"] else f"{pair['mae']:.2f} / {pair['bias']:+.2f}"


def write_report(series, checks):
    print("# Simulated forecast results")
    print(f"\nStage 5 developer exercise · {START} through 2026-07-31 · Madrid · seed {SEED}")
    print("\n## Coverage and seasonality")
    print("\nFive-minute MW readings count once per winning slot. Weather counts are valid")
    print("hourly forecast inputs at 16:00 and 18:00. Means include dark hours. Each")
    print("capacity factor is simulated MWh divided by rated MW × elapsed hours.")
    print(
        "\n| Month | Slots / due | Weather 16 / 18 / due each | Solar W/m² 16 / 18 | Solar % | Wind m/s 16 / 18 | Wind % |"
    )
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    months = defaultdict(list)
    for row in checks:
        months[row["day"].strftime("%Y-%m")].append(row)
    for label, rows in [*months.items(), ("Total", checks)]:
        hours = sum(r["hours"] for r in rows)
        slots = sum(r["slots"] for r in rows)
        early = sum(r["valid_early"] for r in rows)
        update = sum(r["valid_update"] for r in rows)
        line = f"| {label} | {slots:,} / {12 * hours:,} | {early:,} / {update:,} / {hours:,} |"
        for tech in ("solar", "wind"):
            stats = seasonality(rows, tech)
            line += f" {number(stats['frozen_mean'])} / {number(stats['latest_mean'])} | {number(stats['capacity_factor'])} |"
        print(line)
    print(
        f"\nAcross {len(checks):,} distinct site-days, {sum(r['night_output'] for r in checks):,} solar slots had positive output"
        " when the sun was at or below the horizon at the midpoint."
    )
    print("\n## Energy on common days")
    print("\nTotals cover the same eligible dates for all four columns in each row.")
    print("\n| Group | Days | Actual MWh | Frozen MWh | Latest MWh | Persistence MWh |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    for name, rows in series.items():
        numbers = " | ".join(map(number, energy_totals(rows)))
        print(f"| {name} | {len(common_dates(rows))} | {numbers} |")
    print("\n## Daily errors")
    print("\nEach cell gives **MAE / signed bias** in MWh per day. Positive bias means")
    print("overprediction. Primary uses complete frozen and actual pairs. The last three")
    print("columns share exactly the same dates. A dash means no eligible days.")
    print(
        "\n| Period | Group | Primary n | Frozen primary | Common n | Frozen 16:00 | Latest 18:00 | Persistence |"
    )
    print("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    results = {name: periods(rows) for name, rows in series.items()}
    for period in results["portfolio"]:
        for name, groups in results.items():
            m = groups[period]
            print(
                f"| {period} | {name} | {m['primary']['count']} | {score(m['primary'])} |"
                f" {m['frozen']['count']} | {score(m['frozen'])} | {score(m['latest'])} | {score(m['persistence'])} |"
            )
    print("\n## Exclusions from the three-way comparison")
    exclusions = defaultdict(list)
    for name, rows in series.items():
        for r in rows:
            reason = r["comparison_exclusion"]
            if not reason and r["latest_error"] is None:
                reason = "incomplete latest"
            if reason:
                exclusions[(r["day"], reason)].append(name)
    print()
    for (day, reason), names in sorted(exclusions.items()):
        group = "all groups" if len(names) == len(series) else ", ".join(names)
        print(f"- {day} · {reason} · {group}")


def main():
    groups = {"portfolio": tuple(SITES)}
    for tech in ("solar", "wind"):
        groups[tech] = tuple(s for s in SITES if SITES[s]["tech"] == tech)
    groups.update({s: (s,) for s in SITES})
    with TemporaryDirectory() as folder, duckdb.connect(str(build_views(Path(folder)))) as db:
        latest, checks = simulate(Archive(db), START, (STOP - START).days, SEED)
        # Restore and verify archive digests before taking the official 30-day scores.
        api = Outlook(Archive(db))
        series = {name: daily_scores(api, scope, latest) for name, scope in groups.items()}
    write_report(series, checks)


if __name__ == "__main__":
    main()
