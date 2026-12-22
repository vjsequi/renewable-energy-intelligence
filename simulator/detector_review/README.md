# Six-month solar detector challenge

With the repository's Python 3.12 development environment, run from the root

```sh
python -m pytest -q -s tests/detector_review
```

This offline Stage 5 developer test supplies one continuous fictional S01 timeline to
[`assess`](../../services/read/solar.py) under the [approved defaults](../../specs/001-portfolio-operations/contracts/decisions.md#anomaly-detection).
It covers 1 February through 31 July 2026 in Europe/Madrid, including 276 intervals
on 29 March and 288 on each other date (52,116 five-minute slots). The fixture uses
midpoint solar elevation, coarse daylight bands and invented MW and W/m² pairs.
[Expected events](../../tests/detector_review/test_solar.py) stay outside detector inputs.

Each month includes these challenges from the interval ending at 12:05 local time.

| Day | Inputs and expected outcome |
| --- | --- |
| 1 | At 800 W/m², 5.44 MW opens shortfall on reading three. Exactly 10% below expected gives no recovery credit. Missing generation interrupts recovery. |
| 8, 15, 22 | Six equal readings span 200 W/m². Expect standard frozen confidence at 4.2 MW and lower confidence at zero or 10 MW. Zero also opens shortfall. Low light then pauses both warnings. |
| 4, 11 | A deficit just under 20% and a 199 W/m² range each stay clear. |
| 18, 25 | Missing readings or low light interrupt zero runs before either opening. |

On the initial run, 24 injection days produced **12/12 shortfall and 18/18 frozen
openings**, with zero misses and zero extra openings across all 181 days. Six days
had both warnings. The 157 control days include 24 boundary or interruption days.
The test matches each opening once by rule and exact instant, then checks the
complete history including confidence, 18 pending transitions and 30 resolutions.

These repeated examples measure rule behavior only. They are separate from the
unlabelled bulk outlook replay. They bypass ingestion, weather qualification, dbt
and forecast scoring. No real-site accuracy or independent QA claim follows.
