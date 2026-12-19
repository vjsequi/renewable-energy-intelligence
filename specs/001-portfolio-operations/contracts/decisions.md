# D1 · Operator decisions

[Requirements](../spec.md) · [Data model](../data-model.md) · [Worked examples](../quickstart.md)

**Review status.** R1–R24 and R50–R51 are confirmed. The B1 rules in R25–R49 and the detailed choices below are candidates for the owner. Examples illustrate simulated decisions only. They convey no operating safety limits.

## Shared calendar and evidence

Use one evaluation instant and one immutable set of eligible inputs for a response. Select records actually available by that instant. An input may be used for a later historical reassessment without rewriting the answer previously shown. Keep the two results separately.

Construct each day from Madrid midnight to the next Madrid midnight. Enumerate in UTC. The slot ending at 00:00 belongs to the preceding day. Repeated local hours carry different offsets. A skipped hour contributes no expected slots. Today's full-day coverage uses the entire expected day under R21. Label a separate elapsed-only query explicitly. For slots still ahead, exclude them from missing-site alarms. Show the previous authorized value and original time as outdated when required. With no history use “No previous reading” and “—”. A complete measured zero remains a valid result.

## US1 · Solar investigation · R4, R22, R24–R29

For each active solar site, process slots in measurement order. Resolve the [primary station at slot start](../data-model.md#station-assignments). Use its latest original valid radiation observation measured at or before slot end and available by assessment. Another station or a fresher temperature reading cannot replace missing or outdated radiation. If a newer reading for that instant corrects an older one, use the valid correction at the requested revision. Never substitute forecast or synthetic driver data.

- Live eligibility uses actual assessment time minus observation time. At exactly 900 seconds it is current. Beyond 900 seconds mark it **Outdated**, show the time, suspend new warnings and show **Insufficient current weather data**. No eligible observation means insufficient evidence. A newer observation after the interval cannot explain that interval.
- For historical reassessment use the original slot evaluation clock for the freshness test and separately record the correction time. A retrospective result is labelled revised. Live resumption requires eligible current evidence. A renewed download cannot extend age.
- Propose daylight when the solar elevation at the site at slot midpoint is above zero, derived with versioned site coordinates and a fixed astronomical calculation. Treat missing position as ineligible. A planned outage overlapping a slot excludes it. Show the exclusion reason.
- Expected MW = min(rating, rating × observed W/m² ÷ 1,000 × 0.85). Require at least 10% of rating. Shortfall = (expected − actual) ÷ expected. A valid zero counts. Rank active warnings by descending shortfall, then longest qualifying duration, then stable site ID.

| Prior state | Eligible new evidence or event | Result |
| --- | --- | --- |
| Clear | Shortfall ≥20% | Increment consecutive opening count. At three, open one warning. A smaller deficit resets the count. |
| Active | Shortfall <10% | Increment recovery. Clear at two consecutive eligible readings. |
| Active | Shortfall ≥10% | Reset recovery and stay active. Exactly 10% does not qualify for recovery. |
| Clear or open | Missing generation, night, low expected power, outage or invalid/stale weather | Reset both counts. Keep an existing warning pending with its last assessment time. A gap cannot clear or create one. |
| Pending | First fresh eligible result | At ≥10% restore active. Below 10% retain pending with recovery count one. Clear only on a second consecutive result below 10%. |

Advance at most once per slot, including when a screen is refreshed. On a correction, replay from the preceding stable state. Preserve the earlier warning, revised sequence and reasons. Prevent duplicate warnings on replay. Show evidence in the product only.

## US2 · Wind maintenance · R5, R20, R30–R34

Evaluate a fictional three-hour ground inspection in the interval from evaluation time through 48 elapsed hours later. Start at the first whole hour at or after evaluation. Include only windows that finish within the horizon. Step by one elapsed hour. Convert to local time and offset for the user.

1. Choose the most recent eligible run for the site known by evaluation, using issue time or a labelled first-seen fallback. Use a single version for the comparison. Age ≤6 hours qualifies. If the run is too old or unavailable, return unknown with the reason.
2. For each of three elapsed hours require mean 10 m wind ≤8 m/s, maximum gust ≤12 m/s and precipitation ≤0.5 mm. Preserve the margin for each criterion. A threshold equality passes. Unknown units or missing required values give **Unknown**. If a violation is also known, show the first violating hour and reason alongside the gap.
3. Complete windows with any excess are **Failed**. Others are **Candidate**. Rank candidates by lowest maximum gust, earliest UTC start, then site. An empty candidate list gives counts and reasons for failures and unknowns. Never present a work authorization.
4. Pin an open comparison to its run. Signal supersession when a newer run appears. Explicit refresh produces a new comparison with changed hours and preserves the previous one. Expired comparisons remain historical only.

## US3 · Tomorrow’s energy · R6, R20, R33–R38

Freeze one estimate for the next local day at 16:00 Europe/Madrid. The job checks the local due date and is idempotent by cutoff and target day. Use every elapsed delivery hour (23, 24 or 25). Partition forecasts by site, version and technology.

**As-of selection.** For each site, use the newest eligible run by issue time, then first retrieval, from the approved location. When issue is missing, label first seen and unknown model age. Require issue if present, retrieval and confirmed availability all ≤ cutoff. Use the same six-hour eligibility bound as live planning. Use one run per site, retain the list of contributing runs and leave uncovered hours missing. Reject future issues. If a job runs late, reconstruct only from contemporaneous evidence. Where the original state cannot be demonstrated, return unavailable. Later updates use a distinct latest estimate.

**Candidate projection assumptions.** Use mean forecast radiation and the R26 benchmark for solar. Apply physical zero at darkness only when the required input is available. For wind use forecast hub-height wind in m/s. Propose this illustrative curve for all three fictional farms, subject to owner review.

| Hub-height speed v | Fraction of installed MW |
| --- | --- |
| v < 3 or v ≥ 25 | 0 |
| 3 ≤ v < 12 | (v³ − 3³) ÷ (12³ − 3³) |
| 12 ≤ v < 25 | 1 |

Require the correct variable for each technology. Cap power at rating. Multiply power by the available fraction of the delivery hour, using the union of planned outages known by cutoff. Ignore later outage notices for a frozen estimate. Missing weather remains missing. Illustrate sensitivity by rerunning the same eligible hours with sunlight multiplied by 0.8 and wind by 0.9, then by 1.2 and 1.1. Label by input direction. Wind cut-out means higher input can reduce output. These are illustrative cases without probabilities.

**Coverage and scoring.** Sum eligible site-hours for each technology and the authorized portfolio. Show counts, missing sites and hours. Partial data yields **Partial**. No eligible data yields **Unavailable**. For each group, compare the frozen central case with complete simulated actuals for the same scope and elapsed periods. Over the last 30 completed local days, exclude incomplete pairs and show counts and reasons. Report mean absolute error and signed bias in MWh. Recompute scores when actuals change and keep the original score and estimate. For the persistence comparison select the most recent complete local day available before issue, match wall hour and occurrence, and exclude mismatched day shapes. Compare both methods on common eligible dates. Do not select a different baseline after observing the outcome.
