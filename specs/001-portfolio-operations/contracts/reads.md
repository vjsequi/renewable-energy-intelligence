# D1 · Authorized decision queries

[Design](../plan.md) · [Data model](../data-model.md) · [Operations](operations.md)

## Request contract

All adapters call the same read service. Use `POST /v1/decisions/query` over HTTPS for a read-only structured request. Authentication travels outside the body. The browser checks the latest revision through this service. Chat maps a bounded intent to the same fields. MCP exposes the named read tools below with the same argument restrictions. No client can supply SQL, another user's identity, a grant or an arbitrary model name.

| Query / tool | Allowed selection | Additional result |
| --- | --- | --- |
| `generation_overview` | `end` or latest due instant, optional site list and technology | Power, coverage, missing sites, prior reading, current status and ordered detail pages |
| `generation_energy` | Local `from_day` and inclusive `to_day`, `grain` hour or day | MWh, counts and percentage at each elapsed grain |
| `solar_investigations` | Authorized solar subset, time, optional evidence reference | Investigation group, [open reasons](decisions.md#anomaly-detection) and states, time pending, [pending warning details](reads.md#pending-warning-details), [recovery progress](reads.md#recovery-progress), expected and actual MW, site performance factor, shortfall, underperformance duration, radiation time, streaks and exclusions |
| `wind_windows` | One wind site, comparison time, optional pinned comparison ID and explicit refresh | Local windows with offsets, margins, failure hour, gaps, rank, run time, age and revision change |
| `portfolio_outlook` | Target local day, frozen or latest, case, authorized scope | Solar, wind and combined MWh, site-hours, missing hours, issue and retrieval times, cutoff and sensitivity labels |
| `forecast_accuracy` | Last completed local day, technology or portfolio | Eligible counts, exclusions, MAE, signed bias, persistence comparison and actual revision |

Default dashboard period is today in Europe/Madrid. The overview reads the latest due interval and states its actual covered period, including the preceding day at midnight. Support site selection and date ranges. Allow at most 31 days per history request, with narrower periods on rejection. Default page size 25, maximum 50. Opaque page tokens bind scope, normalized request, order, version and expiry. Reject a mismatched token. On expiry restart from a newly authorized first page.

For `solar_investigations`, filter to the authorized selection, combine open reasons by site, apply the [three investigation groups](decisions.md#solar-investigation-groups) and sort before pagination. Keep the entire site entry on one page. Show the current shortfall percentage and duration in group 1, sensor confidence and duration in group 2, and time pending in group 3. The dashboard, chat and MCP must agree for the same scope and revision. Keep a pending warning visible and label its previous assessment as historical.

Return each reason with its own status, time, rule version, measured values and evidence reference. A sensor-only case needs no shortfall warning. Describe the meter as **Suspected frozen sensor** and show the duration, observed radiation range and `sensor_confidence`. Explain lower confidence with the relevant reason, such as “The plant may have stopped generating” at zero or “The plant may have reached its output limit” at rated capacity. Show confidence only on the meter reason. Keep the independent shortfall visible. A reference to earlier evidence remains subject to current grants.

## Solar calculation

On the site assessment and each investigation provide a keyboard-accessible **How was this calculated?** disclosure. Keep the decision, actual MW, expected MW, shortfall and any exclusion visible when collapsed. Offer the same explanation in chat and the same structured evidence through MCP, including for a clear site requested by ID. An empty investigation list alone cannot establish that every site was assessable.

| Calculation evidence | S01 example at 10:15 Madrid on 19 December 2026 |
| --- | --- |
| Source and interval | Simulated 10:10–10:15 output · primary station Xinzo (19027) · observed 800 W/m² at 10:10 +01:00 |
| Inputs | Rated 10 MW · applied factor 0.85 · reference 1,000 W/m² · daylight · minimum 1 MW |
| Expected | 10 × 800 ÷ 1,000 × 0.85 = 6.8 MW · capped at 10 MW if needed |
| Reported and difference | 5.44 MW · 1.36 MW below expected · 20% shortfall |
| Decision | Third consecutive eligible deficit of at least 20% · investigate · 15 minutes |

Return `calculation` with `slot_end`, `assessed_at`, `station` (display name, source and public code), `observed_at`, `radiation_w_m2`, `rating_mw`, `factor`, `minimum_mw`, `daylight`, `uncapped_mw`, `expected_mw`, `actual_mw`, `shortfall_fraction`, `rule_version` and `evidence`. Source everything from one assessment revision. Display the cap when applied. A negative signed shortfall reads as output above expected. Missing or excluded evidence leaves the shortfall null. Show available facts, reason and last valid calculation separately. Never combine current MW with an earlier benchmark to imply a new assessment. More precision must be available when rounded numbers obscure a threshold. See [C66](../test-plan.md#solar-evidence-and-revisions).

## Pending warning details

**Confirmed under R25.** Show these details for each pending warning on the dashboard, in chat and through MCP. Show the plant once and keep each reason’s details separate. The example uses [C61](../test-plan.md#pending-warning-details) at 10:20:01 Madrid time. Use the D1 field names below.

| Operator label | Example | Meaning |
| --- | --- | --- |
| Plant | S01 | Authorized site, shared across the plant’s warnings. |
| Warning | Solar underperformance | The affected rule. Keep a suspected frozen sensor separate. |
| Status | Pending reassessment | The warning remains open. The generation interval has its own status. |
| Reason | Outdated weather observations | Show each current reason for waiting. Preserve the R24 message **Insufficient current weather data** when applicable. |
| Last valid assessment | 10:15 | Time of the most recent eligible assessment for this warning. Keep the measurement interval and observation time separately available. |
| Last recorded shortfall | 32% below expected at 10:15 | Historical underperformance result paired with that assessment. A meter warning has no shortfall of its own. |
| Pending since | 10:20 | Beginning of this warning’s uninterrupted pending period. Display times here use minute precision. |
| Next action | Automatically reassess when current eligible weather returns | Explain what the system is waiting for. Reassessment may leave a warning open. |

**D1 response details.** Return the site with each warning’s type, status, current reason codes, `last_valid_assessment_at`, `last_shortfall_fraction`, `pending_since` and `next_action`. Use full timestamps with offsets. Convert a fraction of 0.32 to 32% for display. Keep the current shortfall null while it cannot be assessed. Return null for an inapplicable historical shortfall and omit that percentage on a meter warning. Preserve actual zeros. Keep the meter’s own last evidence and confidence available.

Derive the next action from the current conditions. For a missing report, reassess on the next eligible generation reading, even if the missing interval is still unfilled. For night, low expected output or maintenance, wait for the next eligible interval after the exclusion ends. If several conditions apply, show all outstanding reasons. As they clear, refresh the explanation. If assessment resumes while recovery is incomplete, replace the obsolete reason with the remaining recovery condition. A refresh, retry or new reason cannot advance the last valid assessment or restart the pending period.

## Recovery progress

**Confirmed under R27 and R52.** On the dashboard, in chat and through MCP, show progress separately for each warning awaiting confirmation of recovery. Use the same evidence revision and effective rule version as the assessment. Read the count, comparison and threshold from the applied rule. The examples below use two S01 scenarios.

| Operator label | Solar underperformance · C63 | Suspected frozen sensor · C64 |
| --- | --- | --- |
| Warning | Solar underperformance | Suspected frozen sensor |
| Latest evidence | Last recorded shortfall 5% | Latest reading 6.46 MW, frozen value 2.4 MW |
| Recovery progress | 1 of 2 readings | 1 of 2 readings |
| Reading required to recover | Shortfall below 10% of expected power | Power different from 2.4 MW |
| Next scheduled assessment | 10:25 | 10:40 |

C64 sets the meter recovery count to two. At its default of one, the first eligible change resolves the meter warning immediately.

**D1 response details.** Return the qualifying count, required count, recovery condition with its unit and reference value, and next scheduled assessment time for each open warning. Compare before rounding. Derive progress from distinct eligible five-minute intervals. Never advance on a retry, page refresh or elapsed time. At the required count, clear that warning immediately and retain its resolution in history. Do not leave a completed counter on the open list.

Use the next scheduled measurement boundary, with the site’s local time and offset. A late evaluation of the 10:20 reading at 10:21 still gives 10:25 for the next scheduled assessment. This time indicates when the next reading is due. Actual assessment depends on eligible evidence. Keep any due but outstanding report visible under its normal status.

On interruption, reset the affected count and retain the [pending details](reads.md#pending-warning-details). When the next eligible assessment time cannot be known, show the condition for resumption and return a null time. Resume the count from the first eligible reading. See [C63 and C64](../test-plan.md#recovery-progress).

## Response contract

Example for a manager authorized for all six sites, immediately after the grace period. This is a fictional example with one absent site.

```json
{
  "query": "generation_overview",
  "sites": ["S01","S02","S03","W01","W02","W03"],
  "end": "2026-12-19T10:05:00+01:00"
}
```

```json
{
  "query": "generation_overview",
  "scope": "assigned-portfolio",
  "status": "Partial",
  "value": 42.5,
  "unit": "MW",
  "coverage": {"reported": 5, "expected": 6, "percent": 83.33},
  "missing": ["S03"],
  "period": {"start": "2026-12-19T10:00:00+01:00", "end": "2026-12-19T10:05:00+01:00"},
  "zone": "Europe/Madrid",
  "source": "simulated_generation",
  "evaluated_at": "2026-12-19T10:07:00+01:00",
  "next_change": "2026-12-19T10:10:00+01:00",
  "revision": "demo-0042",
  "release": "demo-v1",
  "reasons": ["REPORT_MISSING"],
  "integrity_notices": [],
  "evidence": "ev-0042"
}
```

Return measurement and observation instants separately. Supply forecast issue, first retrieval, availability, validity, cutoff and run references when applicable. Distinguish source age, last successful check and current platform delay. Include per-series units, count denominators and missing intervals for arrays. When no eligible data exist, return a null numeric value. Keep prior values and times separately marked outdated. No prior history has null prior value and instant, displayed as “No previous reading” and “—”. On the dashboard, in chat and through MCP, distinguish the status of the interval from the status of the solar warning. Under R25 and R28, each interruption below keeps an existing underperformance warning **Pending reassessment** with recovery at zero.

- For outdated radiation show **Insufficient current weather data**, the outdated observation and its timestamp. Keep any available generation and its coverage visible.
- For missing generation at the [report deadline](events.md#report-clock), show **Unavailable** and a null current value. Show any last known value and timestamp separately as outdated. Exclude the missing slot from reported coverage. Show a weather message only if the weather itself is insufficient. If both inputs fail, show both reasons on the same warning.
- For [night or low expected output](decisions.md#night-and-low-light), show why both solar detectors paused. Keep both types of open warning pending. Show valid generation and coverage, including an actual zero. A pause alone cannot make a reading **Unavailable** or a current observation **Outdated**.
- For [scheduled maintenance](decisions.md#scheduled-maintenance), show the reason for the pause even when no warning is open. Keep each open solar underperformance or frozen sensor warning pending. If maintenance has ended but the latest interval overlapped it, explain why that reading was excluded and show that maintenance has ended. Show reported generation, energy and coverage as usual. A missing report still shows **Unavailable**.

## Integrity information

Every channel must display the same authorized flags and limitations. Return `integrity_notices` on full results as a list, empty if none apply. An unchanged response inherits only the already verified list. Each entry supplies a safe reason code, affected authorized site or group, period, status time and opaque evidence reference subject to the same scope check. Exclude principal, incident and internal review details. Never expose a hidden site's membership through a notice.

- `radiation_change` reports both sample times, absolute change and applied threshold with the affected solar explanation. Keep eligibility and freshness separate.
- `input_disputed` or `input_compromised` identifies an unusable input. Show known breaches alongside Unknown wind windows. Label a disputed frozen total **Historical · integrity warning** and show affected dates and reasons in score exclusions. A reviewed clearance supersedes the active warning and preserves the record of the dispute.
- A notice change invalidates the response version even for identical MW or MWh. Recheck status for historical evidence, pinned comparisons and page continuations. If current integrity cannot be established, withhold the dependent recommendation and indicate service disruption.

## Planning and outlook responses

Use the response envelope above with query-specific data in place of the single power value. Each item carries the supporting evidence reference. Times include offsets. Energy is in MWh. An absent value has a reason. The same contract governs dashboard rows, chat answers and MCP results.

| Query | Records and ordering | When evidence is incomplete |
| --- | --- | --- |
| `wind_windows` | `comparison_id`, site, task, horizon, run, age, newer version and totals by status. Each window has start, end, status, optional rank, peak gust, hourly values and margins, ordered breaches, gaps and revision changes. Show ranked candidates first, then other starts chronologically. | Return every expected start. With no suitable run mark them unknown and return a null run. With no candidates distinguish failed from unknown. Explain why an earlier comparison lost eligibility. Always display “Simulation only. No work authorization.” |
| `portfolio_outlook` | Target date, kind, cutoff or evaluation instant, case, run list by site and totals by portfolio, technology, site and elapsed hour. Each total has MWh, eligible and expected counts, missing site-hours and reasons. Show central first and compare input scenarios side by side. | Partial totals identify excluded sites and hours. With zero eligible site-hours return unavailable and null MWh. An incomplete freeze is a processing status. No promotion of latest into frozen. |
| `forecast_accuracy` | Group, 30-day range, included and excluded dates with reasons, daily frozen and actual references, MAE and signed bias. Return a second comparison on common dates with the baseline date per pair and both methods’ scores. Order dates newest first. | Count each excluded day once per series even with multiple reasons. Display “No comparable days” and null errors for an empty sample. Preserve any valid primary score. |

Use a server-selected current clock for live requests. Historical queries load stored evidence. A caller-supplied time cannot turn an expired forecast into a live recommendation. A pinned comparison ID with refresh creates a separate read result. Historical references have the same site and action checks as live reads.

### Scope by role

| Caller | Available decisions within grants |
| --- | --- |
| Solar operator | Assigned solar generation, energy, investigations and their evidence |
| Wind planner | Assigned wind generation, energy, comparisons and their evidence |
| Portfolio manager | All six decision queries across assigned sites, covering the whole pilot for the full manager grant |
| Permissions owner | Grant management on a separate path. Business data requires a separate business role. |

For multiple roles evaluate **action and site together** per grant before union. Solar access at S01 and wind access at W01 cannot confer other actions at either site. No in-scope sites for an action yields denial. Evidence, rankings, page counts and revision differences inherit the same restrictions. Expose no operational commands.

## Identity, status and display

1. Require identity-provider MFA. Verify signed identity, issuer, audience, intended environment and expiry at the service. Verify the adapter and the actual delegated user independently for chat and MCP. Refuse unsigned identity headers and broad service-account substitutes. If verification or grant lookup fails, deny the data request.
2. Resolve permitted actions and the intersection of currently authorized sites and active sites at each measurement. Default to the authorized population. Reject explicit out-of-scope requests uniformly, without listing excluded sites. A restricted user's implicit overview is labelled “Assigned sites”. Recheck grants before serving any cached page, prior result or evidence reference.
3. Validate input and bound filters before querying. Use `400` for bad selection, `401` for unauthenticated, `403` for disallowed scope or action, `409` for mismatched revision, `429` for request limit and `503` for service disruption. Return a stable reason and safe request reference. A legitimate missing-data result is a successful query. Never include warehouse errors or hidden IDs.
4. Conditional requests include `known_version`, a service-issued token for the exact authorized response, including status, release, grant policy and relevant integrity notices. A verified unchanged result returns `200` with `unchanged=true`, evaluation time, next deadline and version only. The client may reuse only that matching body. Recheck access, status and deadlines before returning unchanged. A change in time-based status alone invalidates the version.
5. The overview shows current power, energy and completeness, then decision summaries and details. Make labels and explanations visible without color. Support keyboard navigation, visible focus, accessible names and text alternatives for charts. Preserve focus during refresh. Announce meaningful state changes without repeatedly announcing the entire page.
6. Chat requests clarification for an ambiguous site or period. Answer only from typed results and quote units, scope, coverage, version and time. MCP tools return the same facts and reason codes. Deny unsupported questions, writes and autonomous actions. No raw chat text in analytics or logs.

## Administration and delegated reads

Apply [CTRL-03 and CTRL-05](../security/access-control-matrix.md) on both paths. Resolve grants before selecting facts and immediately before each disclosure. Refuse an obsolete page or conditional token. If rights changed, discard the prior client view and restart with a newly authorized query. Denied or unverifiable requests return no prior body, counts or unchanged response. Expire sessions and affected versions on revocation.

Only the permissions owner can change grants, through a separate authenticated management path with fresh MFA. Require recorded reason, prior and new grant versions and authorizer. Block self-elevation and unreviewed privilege expansion. Refuse concurrent stale changes. Make the current policy authoritative at the next disclosure even if cache invalidation lags.

Enforce the six typed reads at the service. Treat user input, supplier text and tool output as untrusted data. No arbitrary query, outbound destination, grant operation, work order or plant command is a read. Disable affected adapters if processing terms or user delegation cannot be established. Withhold an answer that lacks authorized evidence. If generated wording misrepresents a result, suspend it and offer only the verified structured result.
