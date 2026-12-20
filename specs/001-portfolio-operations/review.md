# Portfolio operations · D1 bulk review

**20 December 2026 · Stage 4 · Revised D1 awaiting owner review**

The owner asked to finish the low-level design using the recommended answers by default and then review them together. D1 applies that instruction to the remaining choices in [B1](spec.md) and to the contracts, examples and test plan. Explicit decisions in the [decision record](plan.md) take precedence. The [coverage table](traceability.md) distinguishes those decisions from design defaults.

## What changed after Stage 3

The [owner accepted the controls and residual risks](security/decision.md) at `372b8a4` for the simulated pilot. Review [four new examples](test-plan.md#combined-control-cases) alongside the existing workflows.

| Example | What the operator should see |
| --- | --- |
| C81 · Changing sunlight | A 500 W/m² change in ten minutes flags the observation. Eligible readings still count. Frozen-meter detection keeps its separate 200 W/m² range test. |
| C82 · Disputed evidence | A 100 MWh frozen estimate remains visible with a warning. Affected dates leave the accuracy sample. Unaffected wind evidence remains usable. |
| C83 · Revoked access | A user losing S02 must see only S01 after reauthorization, even if the cached total has not changed. |
| C84 · Recovery | A prior trusted build alone cannot restore access. Verify current grants, evidence and settings, then require independent review and owner resumption after compromise. |

## Three decision examples

Start with these three examples. Each uses fictional inputs. The linked contracts explain the edge cases and the numbered checks give the expected evidence.

## What the operator sees

### 1 · Which solar plant merits investigation?

**S01 · Investigate · 20% below expected for 15 minutes.** At 800 W/m², the benchmark for a 10 MW plant with a 0.85 factor is 6.8 MW. Three 5.44 MW readings open one warning. Expand **How was this calculated?** to see the primary station, observation time, rating, applied factor, cap, actual and shortfall. If the station corrects the third interval’s sunlight to 640 W/m², 5.44 MW is on target. Keep the original display and show the revised conclusion.

- **Confirmed.** Open at ≥20% for three eligible readings and recover at <10% for two. Keep the 10% minimum expected share of rating. For a suspected frozen sensor use six identical readings and a radiation range ≥200 W/m². Keep lower confidence at zero or rated output and recover on the first different eligible reading. Settings remain configurable.
- **D1 defaults · R25–R29, R52.** Start with solar generation meters. Both rules use the same observation quality and daylight checks. A station switch cannot manufacture a radiation range. Interrupted cases keep their identity and previous evidence. Neither warning reduces measured energy. Show the explanation in all three channels.

[Calculation](contracts/reads.md#solar-calculation) · [Investigation order](contracts/decisions.md#solar-investigation-groups) · [Correction and station change](test-plan.md#solar-evidence-and-revisions)

### 2 · Which wind window deserves a closer look?

**W01 · 11:00–14:00 ranks first.** For five successive hours from 10:00, gusts are 11, 10, 10, 10 and 11 m/s. With the other conditions satisfied, the middle three hours have the lowest peak. If a revision changes the 12:00 gust to 13 m/s, the planner can see the exact hour and the 1 m/s excess. An open comparison keeps its original evidence and flags the new forecast.

- **D1 defaults · R30–R34.** Compare every three-hour start on the hour that fits in the next 48 elapsed hours. Allow overlapping alternatives. Require 10 m wind ≤8 m/s, gust ≤12 m/s and rain ≤0.5 mm in each hour. Rank by peak gust then earliest start. Missing evidence makes a window unknown even if another check already fails. Show both.
- Treat the limits as fictional inspection filters. A window never grants site access or authorizes work.

[Window rules](contracts/decisions.md#window-evidence-and-refresh) · [Comparison and clock changes](test-plan.md#forecast-selection-and-wind)

### 3 · How much energy is expected tomorrow?

**100 MWh frozen at 16:00 Madrid time · 40 solar + 60 wind.** A forecast issued at 15:55 but ready at 16:01 can change **Latest** only. The original remains the forecast used for evaluation. If one site-hour is missing on a 23-hour day, show the available MWh and **Partial · 137/138**.

- **D1 defaults · R34–R37.** Use one eligible forecast run per site, at most six hours old. Model solar with forecast radiation and the capped benchmark. Use a fictional 100 m hub and a documented wind curve. Combine overlapping outages once. Vary sunlight by ±20% and wind speed by ±10% to illustrate sensitivity. Faster wind can reduce output at cut-out.
- **D1 default · R38.** Measure absolute error and signed bias on complete paired days in the last 30 completed dates. Compare with the last complete pre-cutoff day only on matching dates and clock patterns. A correction can revise actuals and scores while preserving the original forecast and baseline.

[Freeze and projection](contracts/decisions.md#frozen-and-latest-estimates) · [Scoring](contracts/decisions.md#coverage-and-scoring) · [Examples](test-plan.md#outlook-and-scoring)

## Shared decisions and tradeoffs

| Area | D1 choice and consequence |
| --- | --- |
| [Generation and quality](contracts/events.md) · R1–R3, R7–R21, R39, R43 | Lightweight intake confirms publication. Resolve retries and ordering downstream. Quarantine invalid items, preserve valid zero and show only verified contributions. At the two-minute boundary distinguish missing, processing and uncertain delivery. |
| [Weather](contracts/operations.md#controls-and-operations) · R22–R24, R33–R34 | One versioned primary station per site, with no silent fallback. Check observations every two minutes and forecasts hourly subject to rights. Qualify each site over seven local dates at ≥60% current daylight checks and ≥95% usable forecast checks. |
| [Access and answers](contracts/reads.md#scope-by-role) · R40–R44, R50–R51 | Dashboard, chat and MCP share dbt and MetricFlow results. Apply site and action permissions before totals, rankings or evidence. The owner manages grants separately. |
| [Refresh](contracts/operations.md#refresh-ownership) · R7–R10, R44–R46, R51 | Compare direct reads for six sites with shared Firestore summaries at scale. Events and timers drive updates. Visible pages check within 15 seconds and expire at earlier deadlines. Scale fixtures use 500 synthetic sites and at least 500 viewers. |
| [Operations](contracts/operations.md#controls-and-operations) · R45–R49 | Target p95 reads of 3 seconds for dashboard and MCP, 10 for chat, 99% monthly availability and one-hour recovery with 24-hour replay. Plan for 13 months of evidence where allowed, 30 days of logs and a €10 monthly demo target. These targets require measurement. |

## Where to challenge the design

1. **Receipt evidence is the largest technical risk.** The 60-second allocation has no slack. Test missing versus delayed delivery across concurrent intake instances and prove the order of corrections. If either fails, revisit ADR-0004 before relying on live answers. [C03 and C06](test-plan.md) · [C76](test-plan.md#operational-boundaries)
2. **Weather suitability is unproven.** A station can pass the daylight percentage yet rarely provide uninterrupted 30-minute sequences. Report usable sequences separately. Verify forecast heights and hourly meanings, provider rights, model compatibility, regional costs and performance before live use.
3. **Review the [control coverage](test-plan.md#security-coverage) and [work sequence](tasks.md#dependencies-and-incremental-delivery).** Verify the three new pairs of test and delivery tasks for rule changes, credential rotation and build integrity. Assign named operational and independent review duties before use. Stage 4 requires an explicit decision on the revised D1 contracts, test plan, applicable business defaults and tasks selected for implementation.

The GitHub issues preserve the earlier proposals and [H3 approval](architecture.md). This branch records the subsequent design work. All [84 product cases](test-plan.md) and [37 security checks](security/security-test-plan.md) are unrun. All [45 work items](tasks.md) remain unstarted. Scope changes go back to the affected requirement and its examples. This package grants no authority to build, spend, deploy or release.
