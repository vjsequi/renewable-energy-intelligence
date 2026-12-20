# Renewable energy portfolio operations

**B1 plus R50–R52 · 20 December 2026 · H3 approved · detailed design under review**
[Decision record](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523) · [Architecture](architecture.md) · [D1 design](plan.md) · [Bulk review](review.md) · [Traceability](traceability.md)

[Portfolio issue](https://github.com/vjsequi/renewable-energy-intelligence/issues/1) · [Review checklist](checklists/requirements.md)

The first version covers six fictional generating sites in mainland Spain. Public weather
observations and forecasts provide context for simulated generation. Operators need to
understand an unexpected drop in output, compare possible work periods and estimate tomorrow's
energy supply. These three decisions are in scope. The detailed rules are ready for bulk review.

## Reading this revision

The project owner confirmed **R1–R24 and R50–R52**. Within R25–R49, the owner confirmed the **R25 pending warning details**, **R25/R28 handling of outdated observations, missing generation, scheduled maintenance, night and low expected output**, **R29 reassessment after late generation**, the **R26 capped solar benchmark, per-plant performance factor, minimum expected output and daylight classification** and the **R27 opening and recovery settings, recovery progress and ranking of active underperformance warnings** during D1 review. Under the owner’s instruction, the remaining B1 recommendations are [D1 design defaults](review.md) for a single bulk review. The earlier proposals in issues #1–#4 retain their original status. R51 takes precedence over R45 for capacity and defines the authorized coverage denominator. Six remains the pilot portfolio size. Examples are review material. The [Stage 3 decision](security/decision.md) approves the [security requirements and their links to R1–R52](security/security-requirements.md) for the simulated pilot. Business acceptance, acceptance of D1 and authorization to build remain separate.

The [18 December baseline](https://github.com/vjsequi/renewable-energy-intelligence/blob/17a5bf240b8970935f1a72e04e0250013a7fa483/specs/001-portfolio-operations/spec.md) preserves the original review. The clarification notes and early examples below reflect that session. The B1 sections retain the subsequent proposals and explicit amendments. The test plan and independent checks are required before the relevant delivery gates.

## Clarifications

### Session 2026-12-18

- Scope — Solar investigations, wind maintenance planning and portfolio forecasting are all included.
- Data — Combine public weather data with simulated generation from fictional assets.
- Weather observations — Keep the value and observation time visible and label the reading “Outdated” once it is more than 15 minutes old.
- Solar warnings — Pause new weather-based warnings for the affected site until current observations return. Keep generation visible and show “Insufficient current weather data” for the assessment.
- Weather costs — Prioritize free weather APIs. Only very low-cost alternatives are open for consideration.
- Geography — Limit the initial portfolio to mainland Spain.
- Size — Include three solar plants and three wind farms.
- Reporting — Each site reports generation every five minutes.
- Local time — Use Europe/Madrid and local midnight boundaries for reporting days and next-day forecasts, accounting for daylight saving changes.
- Measurement — Each timestamp marks the end of the preceding five minutes. The reading is average power in MW. Divide it by 12 to get the energy generated in MWh for those five minutes.
- Hourly energy — Sum available interval energy, label incomplete totals “Partial” with coverage, and recalculate the original hour when missing readings arrive.
- Daily portfolio energy — Apply the same rules across all six sites, using the expected number of readings for the local day, including clock changes.
- Freshness — All three interfaces must make generation reports available within 60 seconds of receipt under normal operating conditions.
- Missing reports — If a report has not arrived two minutes after it was due, show “Unavailable” and label the last known value and timestamp as outdated.
- Late reports — Restore the original interval, recalculate affected metrics and keep a record of the delay.
- Duplicates — Count an identical reading once and record each duplicate for monitoring.
- Corrections — For conflicting values with the same site and measurement timestamp, use the last value received and keep the prior value for audit.
- Measurement time — Use the timestamp of the reading to assign it to its original five-minute interval, even when the reading arrives two hours late.
- Partial totals — Sum the available site readings for the interval, label the total “Partial”, show coverage and identify the missing sites.
- No reports — After two minutes, show “Unavailable”, “0 of 6 sites” and “No data”. Mark the last known total and its timestamp as outdated.
- No history — When no earlier reading exists for the site or portfolio, show “No previous reading” with “—” for its timestamp.

## User scenarios and testing

All three outcomes are required for the pilot. Proposed delivery order is US1 (P1), US2 (P2), US3 (P3). Each can be demonstrated independently on the common portfolio model.

### US1 · Solar operations · [Issue 2](https://github.com/vjsequi/renewable-energy-intelligence/issues/2)

A solar operations manager needs to decide which plants warrant investigation. A fall
in production can have different explanations. Compare the reported output with what the
weather would lead the manager to expect. If the weather is outdated, apply R24 to that site.

**Example for review.** Two similar plants report lower output. One saw a corresponding
fall in sunlight. At the other, sunlight stayed steady. The manager can identify the
second site as a candidate for investigation and see the evidence. R26–R27 give the confirmed detection and recovery defaults. R25, R28 and R29 cover outdated observations, missing or late generation, scheduled maintenance, night and low expected output. The investigation list shows each affected plant once. R27 ranks active underperformance warnings within the first group. R52 covers sites with a suspected frozen sensor and R25 covers pending warnings.

### US2 · Wind maintenance · [Issue 3](https://github.com/vjsequi/renewable-energy-intelligence/issues/3)

A wind farm planner needs to compare forecast periods for a maintenance task. The decision
is which period to examine further. The simulation does not authorize field work.

**Example for review.** Of two proposed periods, one exceeds an agreed limit partway
through the task. The other meets every agreed condition for the full duration. The planner
can distinguish these periods and identify what interrupted the first. See R30–R32 and R34 for the
proposed task, duration, forecast horizon, limits and revisions.

### US3 · Portfolio outlook · [Issue 4](https://github.com/vjsequi/renewable-energy-intelligence/issues/4)

A portfolio manager needs an estimate of tomorrow's energy generation and the contributions
from solar and wind. The manager must be able to tell when the estimate was issued.
The forecast covers the next local calendar day in Europe/Madrid under R20.

**Example for review.** For the same forecast issue time, reporting period and complete
portfolio, 40 megawatt-hours (MWh) from solar and 60 MWh from wind total 100 MWh.
R34–R38 propose a cutoff, partial-coverage policy and accuracy measures for review.

### Edge cases · R25 and R32

An open solar warning becomes **Pending reassessment** when the weather observation becomes outdated or generation is missing at the two-minute deadline. R32 proposes how to handle a forecast change during review.

## Requirements

Read R12 with R14 for receipt order and R11 for retries. R17 supplies the no-history case for R8 and R16. The confirmed regression examples use the entire six-site portfolio. Apply R51 to narrower assignments and to capacity scenarios.

| ID | Confirmed scope |
| --- | --- |
| R1 | Include three fictional solar plants and three fictional wind farms in mainland Spain. |
| R2 | Use public weather observations and forecasts, with generation simulated for the portfolio. |
| R3 | Each of the six sites reports generation once every five minutes. |
| R4 | Support a solar operator deciding which plants merit investigation. |
| R5 | Support a wind planner comparing potential maintenance periods. |
| R6 | Support an energy manager estimating next-day production across the portfolio. |
| R7 | Under normal operating conditions, each generation report must be available through the dashboard, chatbot and MCP server within 60 seconds of the platform receiving it. |
| R8 | When a site misses a five-minute generation report, the dashboard, chatbot and MCP server must show “Unavailable” for that interval. Show the last known value and its original timestamp together, clearly marked as outdated. |
| R9 | Mark a site’s generation for an interval as “Unavailable” two minutes after the scheduled arrival time if the platform has not received the report by then. Apply the display rule in R8. |
| R10 | When a generation report arrives after its interval was marked “Unavailable”, automatically restore the reading to its original site and interval, recalculate all affected metrics and retain a record that the report arrived late. |
| R11 | Count an identical generation report for the same site and five-minute interval only once. Record each duplicate for monitoring. |
| R12 | When reports for the same site and five-minute interval give different figures, use the latest figure as the correct reading. Only that figure contributes to the affected metrics. |
| R13 | Each site reports a reading and the timestamp when it was measured. Use the measurement timestamp to place the reading in its five-minute interval, regardless of arrival order or delay. |
| R14 | If a site sends different values with the same measurement timestamp, use the last value received for that timestamp. Recalculate affected metrics using that value alone and retain the previous value in the audit history. |
| R15 | When some but fewer than six sites report for a five-minute interval, sum only the readings for that interval. Label the total “Partial”, show how many of the six sites reported and name each missing site. Exclude outdated readings from the sum. |
| R16 | If none of the six sites reports for an interval by the end of the two-minute grace period, show portfolio generation as “Unavailable”, coverage as “0 of 6 sites” and status as “No data”. Show the last known total and its original timestamp separately, clearly marked as outdated. |
| R17 | When a site or the portfolio has never reported a reading and the two-minute grace period has expired, show “Unavailable” for current generation, “No previous reading” for the last known value, “—” for its timestamp and “No data” for status. |
| R18 | Each site reports its average power in megawatts (MW) over the five minutes immediately preceding the measurement timestamp. The timestamp marks the end of that interval. Multiply the average power by 5/60 of an hour to calculate energy in megawatt-hours (MWh). |
| R19 | When a site reports some but fewer than 12 readings for an elapsed hour, sum the energy in MWh from the available five-minute intervals only. Leave gaps unestimated. Show “Partial” with the number and percentage of expected readings received. Automatically recalculate the original hour and update coverage as late readings arrive. Remove “Partial” once all 12 intervals are present. |
| R20 | Display times in Europe/Madrid. Each reporting day runs from local midnight to the next local midnight. “Tomorrow” means the next local calendar day for the generation forecast. Use the actual 23, 24 or 25 elapsed hours. Count both occurrences of a repeated hour separately and expect no reports for a skipped hour. Under R18 the reading stamped 00:00 closes the preceding day. |
| R21 | For each Europe/Madrid reporting day, sum the available five-minute energy readings in MWh across the six sites. Leave missing intervals unestimated. Show coverage as a count and percentage of the expected site readings for that day under R20. Label incomplete totals “Partial”. Automatically recalculate the original day and its coverage as late readings arrive. Clear “Partial” when coverage reaches 100% by count. |
| R22 | For live generation reviews, a weather observation is current through 15 minutes after its observation timestamp. Once it is older than 15 minutes, keep the reading and its original timestamp visible and clearly mark it “Outdated” on the dashboard, in chatbot answers and through MCP. Receiving the same observation again does not reset its age. |
| R23 | Prefer free weather APIs for observations and forecasts. Consider a paid option only if it is extremely inexpensive. No paid service or spending limit has been approved. |
| R24 | When a solar site’s weather observation is more than 15 minutes old, pause new weather-based underperformance warnings for that site. Keep generation visible and show “Insufficient current weather data” for the performance assessment across the dashboard, chatbot and MCP. Resume the assessment when a current observation arrives. |

### Confirmed amendments

**R50 · Technology amendment confirmed by the owner · 19 December 2026**
Use dbt for transformations and MetricFlow for shared metrics on Google Cloud. The owner approved BigQuery as the execution engine in [H3](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523).

**Acceptance example.** A five-minute interval at 4.2 MW contributes 0.350 MWh. A correction to 3.9 MW changes it to 0.325 MWh with one interval counted. Verify a common dbt model and MetricFlow definition, matching versions and authorized results on the dashboard, in chat and via MCP.

**R51 · Confirmed build scope and design capacity · 19 December 2026**

- **Build exactly six fictional sites** in mainland Spain, three solar and three wind. Only these six appear in the demo, generate operational readings and use public weather feeds. Retain the ten-viewer scenario in R45 for regression testing.
- **Design for 500 sites and 500+ concurrent dashboard users.** The owner confirmed 500 sites as a design requirement. Treat 500 simultaneous users as a baseline with room to grow. Site counts, permissions and coverage must come from configuration and active assignments. Adding sites must preserve the data model, metric definitions and client contracts.

**Proposed capacity check.** Use isolated synthetic traffic for 500 site identities, separate from the six-site dataset and live weather APIs. Start with 500 active dashboards, then increase concurrency above 500 and record the highest tested level that meets the targets. Receive 500 reports on one five-minute boundary, including a run where they all arrive within five seconds. Test shared overview requests, restricted operator views and distinct filters. Include a 500-client reconnect and corrections to older hours. Preserve R7 for each valid report and measure the proposed R45 response targets separately. Probe chat and MCP alongside the dashboards. No permission can widen on a cache hit.

**Coverage.** Use the sites active for the selected interval and permitted for the caller. For example, a manager with one late site sees 499 of 500 and a partial total. An operator assigned ten sites including the late one sees 9 of 10. Restoring the same interval yields 500 of 500 and 10 of 10. An operator outside the affected group sees no unauthorized name or value. Keep the existing six-site examples for the pilot.

The proposed €10 monthly target applies to the limited demo. Price sustained usage and the capacity test separately before any spending. The request changes the design target only.

**R52 · Anomaly detection and history · owner decision during D1 review · 19 December 2026**

Detect solar underperformance and suspected frozen sensors using configurable dbt rules. Keep a separate anomaly history table in BigQuery. A flag gives the operator a reason to investigate. Valid readings remain eligible for generation, energy and coverage even when both rules flag the same interval. Invalid records follow the separate quarantine process.

**Approved frozen sensor defaults.** Flag a suspected frozen sensor when **six consecutive five-minute readings are identical** (30 minutes of generation) and the **solar radiation range is at least 200 W/m²** over those same intervals. Use the highest observation minus the lowest. Configure the reading count and minimum radiation range independently. The reporting cadence stays at five minutes under R3.

**Approved confidence rule.** Apply the same frozen sensor test at zero and at the site's rated capacity. When the test passes at either value, report **lower confidence** in the suspected sensor fault. A real stop or a plant operating at its limit could explain the readings. This assessment applies only to the meter. Keep the independent underperformance assessment, production totals and coverage unchanged.

**Approved frozen sensor recovery.** By default, resolve the warning as soon as the first subsequent valid, eligible reading differs from the frozen value. Configure the required number of recovery readings independently of the two opening thresholds. For a count above one, each consecutive eligible reading must differ from the original frozen value. The new readings may equal one another. A retry adds no credit. A return to the frozen value or a gap in eligible readings resets progress. Preserve the original case and its resolution in BigQuery. Resolving a meter warning has no effect on a solar underperformance warning.

**Recovery progress · owner decision on 20 December 2026.** For both solar underperformance and suspected frozen sensors, show progress while the warning awaits confirmation of recovery. Identify the warning, show the latest relevant reading, the consecutive qualifying readings so far out of the required count, what the next reading must satisfy and the next scheduled assessment. Use each detector’s applied rule settings. For underperformance show the last recorded shortfall. For a suspected frozen sensor show the reading and the original frozen value. Track the two warnings independently. See [C63 and C64](test-plan.md#recovery-progress).

**Investigation list · owner decision on 20 December 2026.** Show each affected site once, with each open warning and its own status. First show active underperformance in R27 order. If both warnings are active, keep the plant in this first group and show both reasons. Next show sites whose only active warning is a suspected frozen sensor, highest confidence first and then longest duration. Finally show sites awaiting reassessment with no active warnings, longest pending first. See the [grouping examples](test-plan.md#solar-investigation-groups).

**Example for review.** A generation meter reports 4.2 MW in each of six consecutive slots. Radiation ranges from 400 to 600 W/m². The meter meets both defaults and the site still contributes 2.1 MWh with 6/6 coverage. The operator can check the meter before attributing a shortfall to the plant.

The owner added this decision after the B1 proposals in issues #1 and #2. The owner also confirmed the R28 rules for both solar detectors during maintenance (including partial intervals), at night and when expected power falls below the R26 minimum. The [D1 defaults](contracts/decisions.md#anomaly-detection) limit meter detection to the pilot solar generation sensors with the same observation checks as underperformance.

### B1 proposals · R25–R49

#### Solar investigations · #2

- **R25 · Existing warnings.** On 20 December 2026 the owner confirmed that when an observation becomes outdated under R22, the same open solar underperformance warning stays visible as **Pending reassessment**. Reset its recovery count to zero, keep generation visible and show the R24 message. Automatically resume assessment when current eligible observations return. Expiry alone cannot clear the warning. The owner also confirmed that if the generation report is missing at the R9 deadline, show **Unavailable** for that interval under R8, keep the same warning **Pending reassessment** and reset recovery. Scheduled maintenance keeps open warnings pending under R28. The owner confirmed that sites with only pending warnings appear last, longest pending first. **Confirmed pending warning details.** Show the plant, warning type, **Pending reassessment** status, reason for waiting, last valid assessment time, last recorded shortfall where applicable, time the warning became pending and the next automatic action. Label the earlier shortfall as historical. Keep each pending warning’s details visible even when the plant has another active warning.
- **R26 · Expected output.** The owner confirmed a default performance factor of **0.85**, independently configurable for each solar plant. This refines the fixed value in the original B1 proposal. The owner confirmed the pilot benchmark for solar investigations. Multiply rated MW by the ratio of observed solar radiation to 1,000 W/m² and by the plant’s performance factor. Cap the resulting expected power at rated MW before calculating shortfall. The owner confirmed a configurable minimum expected output of **10% of rated capacity** by default. Both detectors require daylight and use the same minimum. Equality qualifies. The owner confirmed using the sun’s elevation at the site at the midpoint of each five-minute measurement interval to determine daylight for both detectors. This also applies to intervals containing sunrise or sunset. The [D1 calculation display](contracts/reads.md#solar-calculation) shows the applied inputs, capped result and actual MW on demand.
- **R27 · Open, rank and clear.** The owner confirmed opening one warning per site after **three consecutive eligible five-minute readings at least 20% below expected**. Configure the shortfall threshold and count independently of each other and the R26 minimum. Three readings cover 15 minutes under R3. A smaller shortfall resets the opening count. The owner confirmed clearing the warning after **two consecutive eligible five-minute readings with a shortfall strictly below 10% of expected output**. Configure the recovery threshold and reading count independently. At the defaults, exactly 10% resets the recovery count and the warning stays active. Recovery takes two intervals (10 minutes). Show the R52 recovery progress for the open warning. **Confirmed ranking.** Rank active underperformance warnings by current percentage shortfall, largest first. For equal percentages, put the longest duration of underperformance first. Break remaining ties by stable site ID.
- **R28 · Gaps and exceptions.** The owner confirmed that weather expiry or missing generation interrupts recovery. Resume automatically with eligible readings under R27. A missing interval contributes neither a zero nor a recovery reading. If a valid late report fills the gap, reassess under R29. **Confirmed scheduled maintenance.** Continue collecting and recording generation at the affected site. Suspend new solar underperformance and frozen sensor warnings. Keep existing warnings **Pending reassessment** and reset both detection and recovery counts for each rule. Exclude any five-minute interval that overlaps scheduled maintenance for any length of time from both detection and recovery. Keep the full valid reading in generation, energy and coverage. Resume automatically with the first eligible interval wholly after maintenance. **Confirmed night and low light.** When the interval is classified as night under R26 or expected output falls below the R26 minimum, keep recording generation and pause both detectors. Keep existing warnings **Pending reassessment** and reset both opening and recovery counts. Resume automatically with eligible daylight readings at or above the minimum. **Other proposed cases.** A measured zero counts. Invalid weather interrupts consecutive readings. Show the reason and keep previous warnings pending until reassessment. Use observations available by evaluation time, never a forecast in place of an observation.
- **R29 · History.** The owner confirmed that a valid late generation report triggers automatic reassessment of its original interval and subsequent affected warning history in measurement order. Retain the late receipt under R10. **Proposed history details.** Use the latest eligible observation at or before the interval end. A later correction updates the affected history and derived state with a revision note. Retain what operators originally saw and suppress duplicate warnings during replay. Show warnings in the product only.

#### Wind planning · #3

- **R30 · Planning task.** Compare three-hour windows for a fictional ground inspection over the next 48 elapsed hours, beginning on whole hours. Rank uninterrupted candidates by lowest peak gust, then earliest start. Show local start, end and forecast age.
- **R31 · Illustrative filters.** For all three hours require forecast wind at 10 m ≤ 8 m/s, gusts ≤ 12 m/s and precipitation ≤ 0.5 mm in each hour. Show the first failing hour and reason. These are synthetic demo filters only. No safety assessment, site access decision or work authorization.
- **R32 · Evidence and revisions.** A missing or stale input makes a window **Unknown**. List no candidate if none qualifies. Show how close each candidate comes to the limits. Keep an open comparison on its original forecast, signal a newer version and show changes on refresh. Preserve previous comparisons.

#### Weather and tomorrow’s energy · #1 and #4

- **R33 · Locations and cost.** Start with six fictional sites near public stations in mainland Galicia. Target €0 for weather APIs. Require attribution, permitted use and a seven-day coverage check for each site. During daylight target current observations at 60% or more of five-minute checks, and usable forecasts at 95% of hourly checks. If a source falls short, change the source or location and retest before considering any paid option.
- **R34 · Freshness.** Keep the 15-minute observation rule. Look for new forecasts hourly. Show source, forecast issue time when available, retrieval time and period covered. For live planning use forecasts through six hours of age. Use the first retrieval of a distinct forecast as a labelled fallback when issue time is unknown. A repeat download never refreshes its age.
- **R35 · Daily snapshot.** At **16:00 Europe/Madrid** freeze the next local day’s estimate using only forecasts already available then. Show hourly and daily MWh by site, solar, wind and portfolio. Keep later estimates separate. Preserve the original for evaluation, even on 23- or 25-hour days.
- **R36 · Projection.** Use forecast solar radiation with the solar benchmark and a documented synthetic power curve with forecast hub-height wind for wind farms. Cap each site at rated output. Apply known planned outages. Include a lower and higher sensitivity case using ±20% sunlight and ±10% wind speed. Label scenarios as illustrations, without probability claims.
- **R37 · Missing forecast inputs.** Sum eligible site-hours only. Show **Partial**, missing sites and hours, and coverage against the day’s expected site-hours. With no eligible inputs show **Unavailable**. Never fill gaps with zero, future forecasts or observed weather.
- **R38 · Accuracy.** Compare the frozen estimate with complete simulated production. Report mean absolute error and signed bias in MWh for the last 30 completed local days, by technology and portfolio. Show eligible days and exclusions. Compare with the last complete local day before the forecast was issued, matching local hours, on common eligible days. Report results even when the simple comparison performs better.

#### Product and data rules · #1

- **R39 · Simulation.** Use a repeatable six-site scenario with normal operation, cloudy weather, faults, planned outages, delayed reports, duplicates and corrections. Label simulated output, station observations, forecasts and estimates separately. Keep known simulated faults hidden from the detection rules.
- **R40 · Dashboard.** Provide an overview and a site view with current power, energy, coverage, freshness, warnings, candidate windows and forecast accuracy. Default to today and allow a date range and site filters. Make status understandable without color and navigable by keyboard.
- **R41 · Chat and MCP.** Offer the same read-only questions about output, anomalies, maintenance windows and forecasts through chat and the Model Context Protocol. Return values with units, time zone, coverage, source and version. Ask for clarification or say when evidence is insufficient. No arbitrary queries, writes or autonomous actions.
- **R42 · Access.** Require sign-in. Solar and wind operators see their assigned sites and relevant decisions. Portfolio managers see all six. Owners manage permissions. Enforce the same restrictions on totals, site names, chat and MCP. Keep all project resources private.
- **R43 · Data quality.** Count valid zero readings. Isolate unknown sites, invalid times, off-grid timestamps, negative values and output above capacity with a reason. Repeated clock hours must be unambiguous. Preserve original receipt order during replay. Display **Awaiting report** during the two-minute grace period. With no readings, show **No data** for an hour or day.
- **R44 · Consistency.** Use one set of definitions for the three interfaces. For the same user, filters and data version, values and statuses must match. Round only for display. Show times in Europe/Madrid and distinguish repeated hours by their offset.

#### Operating limits and acceptance · #1

- **R45 · Scale and speed · pilot profile, expanded by R51.** Support six reports per five minutes, bursts of 60 reports per minute and 10 simultaneous viewers. Preserve the 60-second receipt-to-availability rule for every valid report in normal operation. Target 95% of dashboard and MCP reads within 3 seconds and chat replies within 10 seconds.
- **R46 · Recovery.** Target 99% monthly read availability during the pilot. Flag processing delays, source outages, rejected records and missed cutoffs. Restore service within one hour after a recoverable interruption and support replay of at least 24 hours without losing accepted readings or double counting.
- **R47 · Retention.** Keep site readings, revisions, forecast snapshots and decision evidence for 13 months where permitted. Keep technical logs for 30 days. Exclude credentials, raw chat text and personal data from analytics. Show the date of any retention limit.
- **R48 · Cost and release.** Design toward **€10 per month or less** for the GCP demo with warnings at 50%, 80% and 100%. This is a planning target only. No purchase, deployment, public release or access change is authorized. Review actual pricing, usage rights and confidentiality before any release.
- **R49 · Proof of value.** Require independently checked scenarios for all three workflows, daylight changes, replay, access isolation and matching results across interfaces. Retain evidence and failures. Review design before building. Reopen the relevant requirement if any finding changes the intended outcome.

## Success criteria

For a complete elapsed hour, six sites at twelve five-minute intervals produce **72 expected
site reports**.

**R7 · Example for review.** If the platform receives a report at 10:05:12, all three
interfaces must make it available by 10:06:12. If any one of them first makes it available
at 10:06:13, the report misses the target.

**R8 · Example for review.** A site reported 4.2 MW at 10:00. Once the 10:05 report is considered missing, each interface shows “10:05 · Unavailable” and “Last known · 4.2 MW at 10:00 (outdated)”.

**R9 · Example for review.** A report is due at 10:05. At 10:06:59 the grace period is still open. If the report is still missing at 10:07:00, all three interfaces show “Unavailable” for 10:05. If the platform received the report at 10:06:45, R7 gives it until 10:07:45 to make the reading available under normal conditions.

**R10 · Example for review.** The 10:05 report is marked “Unavailable” at 10:07. The 10:10 reading arrives on time. When the 10:05 report arrives at 10:12, it fills the 10:05 gap and the 10:10 reading remains current. If the other five sites already reported for 10:05, coverage for that interval rises from five of six sites to six of six. The record still shows that the 10:05 report arrived late.

**R11 · Example for review.** A site sends the same 4.2 MW reading for 10:05 twice. The interval contributes one reading of 4.2 MW, and monitoring records one duplicate.

**R12 · Example for review.** A site reports 4.2 MW for 10:05 and then corrects it to 3.9 MW. Both reports arrive in that order. The 10:05 reading becomes 3.9 MW, and the site still counts once for that interval.

**R13 · Example for review.** A site’s 10:05 reading arrives at 12:05, two hours late. The platform fills the 10:05 gap, recalculates the affected metrics and records the delay under R10. The 12:05 interval and any more recent readings are unchanged.

**R14 · Example for review.** For the same site and 10:05 measurement, the platform receives 4.2 MW at 10:06 and 3.9 MW at 12:05. The 10:05 interval now contributes 3.9 MW once. The audit history retains 4.2 MW. The 12:05 interval is unchanged.

**R15 · Example for review.** For 10:05, five sites report 6, 7, 8, 10 and 11.5 MW. Solar 03 is missing. Show “42.5 MW · Partial · 5 of 6 sites reporting · Solar 03 missing”. If Solar 03 later reports 5 MW for 10:05, update that interval to 47.5 MW with 6 of 6 sites reporting and remove the partial label.

**R16 · Example for review.** At 10:07, no reports have arrived for 10:05. Show “Unavailable · 0 of 6 sites · No data” and “Last known total · 47.5 MW at 10:00 (outdated)”. If all six sites instead report zero for 10:05, show 0 MW with 6 of 6 sites reporting.

**R17 · Example for review.** The first reports are due at 10:05. If none has arrived by 10:07, each site and the portfolio show “Unavailable” and “No data”. Each last known value reads “No previous reading” with “—” for the timestamp. Portfolio coverage is 0 of 6 sites.

**R18 · Example for review.** A report of 12 MW timestamped 10:05 covers 10:00 to 10:05. It contributes 1 MWh to that interval. Twelve consecutive five-minute reports averaging 12 MW each, timestamped 10:05 through 11:00, contribute 12 MWh to the hour from 10:00 to 11:00.

**R19 · Example for review.** For 10:00 to 11:00, a site reports 12 MW for 11 intervals. The 10:35 reading is missing. Show “11 MWh · Partial · 11/12 (91.67%)”. When the 10:35 report arrives with 12 MW, update the original hour to “12 MWh · 12/12 (100%)” and clear “Partial”.

**R20 · Example for review.** Each site contributes 276 expected five-minute readings on a 23-hour day, 288 on a 24-hour day and 300 on a 25-hour day. Across six sites that gives 1,656, 1,728 and 1,800 readings respectively. The two readings labelled 02:30 during the autumn clock change represent different instants. Both count. A reading stamped 00:00 covers 23:55 to midnight.

**R21 · Example for review.** On a 23-hour day, the available readings total 420 MWh. One reading is missing. Show “420 MWh · Partial · 1,655/1,656 (99.94%)”. The missing report arrives the following day with 12 MW for five minutes, adding 1 MWh. Update the original day to “421 MWh · 1,656/1,656 (100%)” and clear “Partial”.

**R22 · Example for review.** A station measures wind at 10:00 and the platform receives the reading at 10:12. At 10:15:00 the observation is still current. At 10:15:01 the reading remains visible with its 10:00 timestamp and the label “Outdated”.

**R24 · Example for review.** At 10:16, Solar 01 has a current generation reading of 3.9 MW. Its latest sunlight observation is from 10:00. Show 3.9 MW, keep the 10:00 observation visible as “Outdated” and display “Insufficient current weather data”. Issue no new weather-based warning for Solar 01. At 10:18, a sunlight observation timestamped 10:10 arrives. It is eight minutes old, so assessment resumes.

## Additional examples for review

### Solar · #2 · R22, R24–R29

- At a fictional 10 MW plant, radiation of 800 W/m² gives 6.8 MW expected. Output of 5.44 MW is exactly 20% below expected. Open on the third consecutive eligible reading. A second 10 MW plant with 640 W/m² and the same 5.44 MW is on target.
- At 1,200 W/m² a 10 MW plant with factor 0.85 has a calculated output of 10.2 MW. Cap expected output at 10 MW. An actual 8.1 MW is 19% below expected. Three such readings leave a clear site free of underperformance warnings. See [C65](test-plan.md#solar-capacity-cap).
- Investigate S03 first at 45% below expected for 15 minutes. Of the two sites at 30% below expected, S01 (45 minutes) comes before S02 (20 minutes). See [C57](test-plan.md#solar-warning-ranking) for exact ties and the effect of rounding.
- S01 was 32% below expected at its last valid assessment at 10:15. When the weather becomes outdated just after 10:20, show the earlier assessment and shortfall separately from current generation. Explain that assessment resumes automatically with current eligible weather. See [C61](test-plan.md#pending-warning-details).
- After one eligible reading at 5% below expected for the interval ending at 10:20, the default rule shows **1 of 2 readings**, **shortfall below 10%** and **next scheduled assessment 10:25**. The result at 10:25 depends on the next eligible reading.
- A warning is open at 10:15. The last weather reading is from 10:00. At 10:15:01 retain it as **Pending reassessment** and show the R24 message. No further decline can create a second warning. A pending warning with one eligible recovery reading remains visible until the second. With expected output still 6.8 MW, two consecutive fresh readings of 6.2 MW clear it. Exactly 6.12 MW is a 10% deficit and does not count toward recovery.
- With missing generation show R8. Keep the site’s generation history even when its weather is unusable.
- At a 10 MW solar plant, record a nighttime zero as reported generation. Both detectors remain paused after sunrise while expected output is 0.99 MW. At 1 MW expected, an otherwise eligible zero is a 100% shortfall and can start a fresh run of identical readings. See [C54 and C55](test-plan.md#night-and-low-light).
- If the sun crosses above the horizon at 07:03, the 07:00–07:05 interval counts as night because its midpoint is 07:02:30. The 07:05–07:10 interval counts as daylight. Both detectors still require the minimum expected output and eligible evidence. See [C56](test-plan.md#night-and-low-light).
- During planned maintenance from 10:00 to 10:30, six valid five-minute readings at 2.4 MW contribute 1.2 MWh with 6/6 coverage. Neither solar detector opens or clears a warning. The first eligible reading after maintenance starts a new count. See [C51 and C52](test-plan.md#scheduled-maintenance).
- For maintenance from 10:02 to 10:12, the readings ending at 10:05, 10:10 and 10:15 all overlap the work. Neither detector counts them. The first full interval after maintenance runs from 10:15 to 10:20. See [C53](test-plan.md#scheduled-maintenance).

### Wind · #3 · R30–R34

- For a three-hour comparison, winds of 7, 8 and 6 m/s, gusts of 10, 12 and 11 m/s and 0.2, 0.5 and 0 mm of rain qualify under the fictional filters. An hour with a 13 m/s gust disqualifies the window. Missing required data yields **Unknown** and no candidate. Display known violations even if another field is unknown.
- An open comparison uses version A. Version B crosses a limit. Mark the comparison as superseded, retain A with its time and show the changed hour on refresh. At more than six hours of forecast age, stop presenting its windows as current. Three elapsed hours can have different local clock labels on a clock-change day.
- Treat every result as a simulated comparison. Never issue a go-ahead, create a work order or present thresholds as equipment limits. Real field planning and automated intervention are outside scope.

### Tomorrow’s production · #4 · R20, R33–R38

- At 16:00 Madrid time, use only eligible forecast versions known by the cutoff. A 15:55 issue first received at 16:01 is excluded. Show the issue and retrieval times separately. With no reliable issue time, label first seen time and the uncertainty about model age. At exactly six hours the run is eligible.
- A complete forecast of 40 MWh solar and 60 MWh wind gives 100 MWh. If one site-hour is missing on a 23-hour day, show 137 of 138 site-hours and **Partial**. Revisions update the latest outlook separately. A missed cutoff can only be reconstructed from evidence already available then. Otherwise show **Unavailable**.
- For complete days with forecasts of 100 and 120 MWh against actual simulated totals of 90 and 125 MWh, mean absolute error is 7.5 MWh and average forecast minus actual is +2.5 MWh. List two eligible days. Never score a partial day as zero. For the comparison baseline exclude days without a full set of matching local hours, including mismatched clock changes. A corrected actual can revise the score with an audit entry, never the forecast.

### Shared experience · R1–R24, R39–R49

- Six fictional sites report 72 distinct measurements in a complete elapsed hour. A retry has no additional energy effect. A correction for an existing interval changes that interval, its aggregates and its history. Replaying the same evidence preserves results. Rejection of a bad report cannot hide a subsequent missing interval.
- A signed-in solar viewer assigned two sites asks for the portfolio. Each interface either labels the two-site result with its exact scope or denies an all-site request. The result reveals no other site, warning, count or aggregate. Grant management belongs to the owner. The three business interfaces are read-only.
- The small pilot trial includes ten viewers, a 60-report minute and a delayed source. Every accepted normal report must be readable through all three channels within 60 seconds of first receipt. A gap in data is distinct from service downtime. An interrupted consumer must resume without double counting. Report observed durations, failures and any missed objective. No performance, cost or recovery target has been proven by this requirements review.

### Weather source check · 18 December 2026

[MeteoGalicia](https://www.meteogalicia.gal/datosred/infoweb/meteo/docs/rss/JSON_ultimos10min_es.pdf) publishes ten-minute station measurements. Its [terms](https://www.meteogalicia.gal/web/aviso-legal?request_locale=gl) allow free use with attribution. Two checks of the [station feed](https://servizos.meteogalicia.gal/mgrss/observacion/ultimos10minEstacionsMeteo.action) illustrate why the observation timestamp matters. At 23:54:51 Madrid time, 121 stations had a 23:40 reading. At 23:55:30 the newest reading across 166 stations was still from 23:40, so none met R22. In the second check, 97 stations reported both wind speed and solar radiation with original valid readings. Two snapshots cannot establish typical delay or coverage at the six fictional sites.

Station data provided by MeteoGalicia and the Consellería de Medio Ambiente e Cambio Climático da Xunta de Galicia.

[Open-Meteo](https://open-meteo.com/en/pricing) offers a free non-commercial forecast tier. Its [current conditions](https://open-meteo.com/en/docs) come from weather models and must remain distinct from station measurements. Provider selection remains open.

## Pilot data and source checks

The site names and capacities below are fictional. The station identifiers refer to nearby weather sources and imply no relationship with an operating plant. The sites remain in mainland Spain.

| Site | Type | Rating | Candidate station | Station ID |
| --- | --- | ---: | --- | ---: |
| Solar 01 | Solar | 10 MW | Xinzo | 19027 |
| Solar 02 | Solar | 12 MW | Ourense-Estacións | 10155 |
| Solar 03 | Solar | 8 MW | Bóveda | 10099 |
| Wind 01 | Wind | 20 MW | Camariñas | 10800 |
| Wind 02 | Wind | 24 MW | Corrubedo | 10049 |
| Wind 03 | Wind | 16 MW | Foz | 10103 |

**Evidence from a single check** on 19 December 2026 at 00:02:17 Madrid time. All six candidates returned original valid station readings of global solar radiation, temperature, 10 m wind speed and gusts. Each observation was about 12 minutes old. Earlier samples included a period when every station was outdated. A nighttime response cannot establish daylight coverage. See the [station catalogue](https://servizos.meteogalicia.gal/mgrss/observacion/listaEstacionsMeteo.action), [observations](https://servizos.meteogalicia.gal/mgrss/observacion/ultimos10minEstacionsMeteo.action) and [field definitions](https://www.meteogalicia.gal/datosred/infoweb/meteo/docs/rss/JSON_ultimos10min_es.pdf). Station data provided by MeteoGalicia and the Consellería de Medio Ambiente e Cambio Climático da Xunta de Galicia under the [published terms](https://www.meteogalicia.gal/web/aviso-legal?request_locale=gl).

**Qualification before live use** under R33. For seven full local days, count the five-minute daylight slots with all required current measurements and the hourly forecast checks that have complete required variables and horizon. Count failures in the denominator. Report each site separately. A station shortfall cannot be cured by relabelling model data as observations or extending R22. Verify attribution, redistribution, retention rights and the applicable [forecast terms](https://open-meteo.com/en/terms) before adoption. The [forecast documentation](https://open-meteo.com/en/docs) distinguishes variables and averaging periods. No provider commitment or paid access is assumed.

## Remaining decisions

- Review the [D1 defaults](review.md) and their exceptions as a package with the business owner. Retain the six-site regression even when qualifying the 500-site design.
- Establish source rights and suitability, operating limits, and cost evidence before live use. No provider or spending is authorized.
- Review the [security coverage in D1](test-plan.md#security-coverage), contracts, test plan and selected [tasks](tasks.md) at Stage 4 before implementation.
