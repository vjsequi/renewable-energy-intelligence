# Forecast quality for six fictional sites

**Stage 5 developer exercise** · February–July 2026 · Europe/Madrid · seed 42

[Measured results](results.md) · [Scoring rules](../../specs/001-portfolio-operations/contracts/decisions.md#coverage-and-scoring) · [Tests](../../tests/forecast_review/test_review.py)

## Findings

- All 312,696 expected five-minute readings and all 26,058 hourly site inputs per forecast vintage were present. Generation stayed within rating. There was no positive solar output at a dark interval midpoint. Each Madrid site-day reconciled to its archived energy.
- The frozen score for 2–31 July reproduces the [earlier developer record](../../specs/001-portfolio-operations/security/stage-5.md#next-day-outlook-and-six-month-simulation) at **24.47 MWh daily MAE and +15.60 MWh bias**. Over all 181 days frozen portfolio MAE was 28.72 MWh and bias was +11.65 MWh. Wind contributed +13.24 MWh daily bias and solar −1.60 MWh before rounding the portfolio sum.
- On 177 common dates, MAE was **28.86 MWh frozen, 19.57 MWh latest and 195.90 MWh persistence**. The first two dates lacked a prior complete baseline. The 23-hour date on 29 March and its reuse as the baseline for 31 March made those two pairs incomparable. Persistence beat frozen on 19 individual dates. Later information did not always help. In April, solar MAE rose from 3.90 to 4.15 MWh. At W03 in July it rose from 11.25 to 12.24 MWh.
- Solar capacity factor rose from 11.78% in February to 28.27% in July while mean frozen radiation rose from 140.46 to 331.09 W/m². Wind capacity factor fell from 45.08% in February to 28.22% in June and rose slightly to 30.92% in July. The directions are consistent with the generator's daylight and wind assumptions. Six simulated months cannot establish annual variation or local climate.

## Reproduce the comparison

Run from the repository root in the pinned Python 3.12 environment with the analytics group installed. The first Python command builds offline dbt views in a temporary local DuckDB warehouse and prints the report. The pipe compares that output with the retained result. A match produces no diff.

```bash
export DBT_SEND_ANONYMOUS_USAGE_STATS=false
uv run --offline --frozen --group analytics python -m simulator.assessment.report | diff -u simulator/assessment/results.md -
uv run --offline --frozen --group analytics pytest -q tests/forecast_review tests/contract/test_simulation.py tests/integration/test_anomalies.py tests/integration/test_outlook.py
uv run --offline --frozen --group analytics pytest -q
```

## Interpretation

The [generator](../outlook.py) uses a shared synthetic weather signal and separate perturbations for each forecast and simulated production. Solar radiation follows the sun angle. Wind includes a seasonal term. Daily weather restarts with a new seed, weakening day-to-day persistence. The second forecast has less injected noise by construction. Results measure this scenario only. They provide no estimate of real-site accuracy, provider quality, commercial value or operational readiness.

## What was available when

- **Frozen at 16:00.** For each next Madrid day the 15:00 run was available at 15:05. The alternative, issued at 15:55, had a first part at 15:58 and final availability at 16:01. The [archive](../../services/summary/freeze.py) sees that alternative during the freeze so a selection based on issue time alone would fail this check. All projection inputs come from forecasts.
- **Latest at 18:00.** The normal bulk archive retains only historical freezes. [The assessment](review.py) generates the second vintage from the same seed and weather function for each date and records the simulated 18:00 central estimate before the day's actuals are produced. This is a separate replay, with no historical publication claim.
- **Persistence.** The [existing reader](../../services/read/outlook.py) chooses one most recent complete local day for the whole group with revisions available strictly before 16:00. On ordinary dates this is two dates before delivery. A mismatch in hour or repeated-hour occurrence drops the comparison without falling back to an easier date.
- **Actuals.** The five-minute report gives mean MW over the preceding interval. Divide each winning MW value by 12 for MWh. Verify grid membership, site-day uniqueness, power bounds and the daily sum, then reopen the archive to validate evidence digests. Both weather columns count the appropriate hourly input for each site, radiation for solar and 100 m wind for wind farms. The generator does not expose a station observation stream. Observation coverage, freshness and errors against observed weather are unavailable.

## Which days count

The [R38 score](../../specs/001-portfolio-operations/spec.md) stays on the last 30 completed local dates, 2–31 July. The runner requests consecutive 30-date windows without overlap, keeps the window boundaries fixed and filters dates before February. The extra monthly and six-month tables are descriptive. Each group sums its own sites before calculating daily error as forecast minus actual. MAE averages absolute daily errors. Bias averages signed daily errors. Every eligible day has equal weight. Missing evidence never counts as zero. Primary uses complete frozen and actual pairs. Three-way comparisons further require a complete latest estimate and eligible persistence on the same target dates.

## Faults and transport

The long run writes one resolved report per slot. There are no raw transport attempts, injected faults, planned outages or labelled anomaly histories in that run. Duplicate and late-arrival rates, detector precision and recall are unavailable. The following controlled examples exercise different paths separately.

| Check | Evidence and expected behavior |
| --- | --- |
| R10–R14 · Duplicate after correction | [Generated retries](../../tests/forecast_review/test_review.py) send 4.2 MW, a correction to 3.9 MW eight minutes later, then a retry of the original. Reverse input order still yields one duplicate and a single 0.325 MWh contribution. |
| R20 · Clock changes | Three-day fixtures around 29 March and 25 October retain 5,112 and 5,256 five-minute readings respectively across all sites. The autumn example is outside the six-month score. |
| R35–R38 · Coverage and revision | The [correction fixture](../../tests/forecast_review/test_review.py) changes a 24 MWh day to 48 MWh exactly at a subsequent cutoff. The revised primary score uses 48 MWh for that earlier date. The persistence forecast still uses 24 MWh. Missing actuals and partial latest inputs have separate exclusions. |
| R39 · Faults, delays and outages | [Generator cases](../../tests/contract/test_simulation.py) cover a frozen meter, shortfall, stop, lost report, eight-minute delay, retry and overlapping maintenance. A site fault label stays in the private fixture. |
| R25–R29 and R52 · Detector cases | [Detector integration cases](../../tests/integration/test_anomalies.py) use six equal readings with a 200 W/m² radiation span, zero and rated plateaus, lower confidence, revised history, maintenance, darkness and recovery. [Scoring cases](../../tests/integration/test_outlook.py) also cover disputed evidence and restoration. |

## Developer evidence

The source baseline was `3c185a920873b1d203d08df3018f22a26e420e86`. Review the assessment and its tests together at the commit containing this record. The original security packet remains unchanged. The data owner can review the simulated assumptions. Independent assurance, QA and stage acceptance remain separate human decisions.

- The first three cases failed before the assessment module existed. Subsequent runs failed on the missing daily scorer (two), period and seasonality functions (two), then common-date totals (one). After implementation all **54 targeted cases** passed, including nine assessment cases and the existing generator, detector and scoring cases. Ruff initially reported a nested context manager and four unnecessary dictionary constructor calls. The final lint and formatting checks passed for the assessment and tests.
- The repository suite passed all 288 tests collected, with no skips or errors. That collection preceded the final common-date energy test. The 54-case targeted rerun included that additional test and exercised the final scorer.
- Two runs with separate temporary warehouses produced the same Markdown. The SHA-256 of `results.md` is `62caf3d097d78edbb87a7cc833159a333f2759dc88845433a5ad2c8b86aa4b18`. A separate arithmetic check reconciled all 181 daily portfolio totals to their six sites, checked forecast minus actual for 1,629 group-date pairs and matched each eligible baseline to its original target two days earlier.
- Python 3.12.14, DuckDB 1.5.6, dbt-core 1.11.17 and dbt-duckdb 1.12.0 came from the existing project environment. `uv lock --check --offline` resolved 120 packages and `uv pip check --offline` found 118 installed packages compatible. No dependency or lockfile changed. These local checks do not cover package advisories, publisher identity or deployment controls.
