# D1 · Test plan for owner review

**[Stage 4 approved](stage-4.md) · Stage 5 in progress.** The 84 cases below define the acceptance baseline. The [development record](security/stage-5.md) details local checks and unresolved criteria. Formal qualification remains open. [Traceability](traceability.md) links requirements to the planned work.

## Strategy, roles and entry gates

- **Design review.** Owner examines D1 choices, assumptions and expected outcomes. Resolve rule changes in the specification first. Approval covers only the work explicitly selected.
- **Before build approval.** Review D1 against the [approved pilot controls](security/decision.md). Record human acceptance of the affected requirements, contracts, test plan and explicitly selected tasks. Keep the security evidence and assurance gates separate.
- **After build approval.** Developers preserve failing examples first, then test the minimal change. Use deterministic inputs, an injectable UTC clock, local transport doubles and isolated synthetic grants. Validate dbt data tests and compare MetricFlow SQL and results with independent calculations. Run smoke checks on each change and the affected cases after every correction.
- **Integration qualification.** In an explicitly authorized isolated environment repeat the workflow against target services, verified identities, actual clocks, failure injection and a browser. Price and authorize any external or paid work separately. Synthetic load never invokes public providers.
- **Security assurance.** Stage 6 follows implementation and requires independent review of criteria, failures, retests and owner acceptance of remaining risk before QA.
- **Independent QA.** A reviewer independent of the author rebuilds expected values from raw fixture inputs, reproduces both failures and passes, and compares dashboard, chat and MCP under the same authorization and revision. Never use a production metric or simulator fault label as the oracle.
- **Business validation.** A solar operator picks the unexplained shortfall, a planner explains why a window failed, and a manager reconciles tomorrow’s estimate to the two technologies. Record actual decisions, confidence limits, unresolved objections and owner acceptance separately.

**Base fixture.** Use the [six pilot identities](spec.md#pilot-data-and-source-checks) with IDs S01–S03 and W01–W03. Set local time to 19 December 2026 in Madrid unless specified. Start empty unless a prior record is supplied. One manager sees all six, one operator sees S01 and S02, one sees W01 and one subject has no grants. Keep weather and simulation fixtures independent. Freeze version A before applying B. Reset the isolated dataset after each case and retain the evidence outside the reset area.

## P0 · Trust in live generation

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C01 · Normal hour | Emit six separate reports at each of 12 ends from 10:05 through 11:00. Hold each at 6 MW. Compare all channels. | 72 unique slots, 36 MW at one end and 36 MWh for the hour. Reject a sum of power across time. |
| C02 · Silence | With no history advance a 10:05 due interval to 10:06:59 and then 10:07:00. Repeat with a prior 4.2 MW at 10:00 and then six measured zeros. | Awaiting before expiry. At expiry unavailable, 0/6, no data, no previous reading and dash timestamp. When history exists show its original time and outdated label. Six zeros produce 0 MW with 6/6. |
| C03 · Receipt race | Accept 10:05 at 10:06:45 and delay warehouse visibility past 10:07. Repeat with receipt exactly at 10:07 and with a stalled progress monitor. Lose an intake instance before its closing record. | No false missing report. Show Processing with verified receipt or Delayed if uncertain. First receipt due on all channels by 10:07:45. A replacement instance cannot certify the lost epoch. A truly absent report must still satisfy R9. |
| C04 · Partial and late | At 10:05 use S01=6, S02=7, W01=8, W02=10 and W03=11.5 MW. Accept a current 10:10 report, then S03=5 MW for 10:05 at 10:12. | Initially 42.5 MW, 5/6 and S03 missing. Original slot becomes 47.5 MW with 6/6. Preserve late evidence and the newer current reading. |
| C05 · Correction | Accept A=4.2 MW, B=3.9 MW for the same site and end. Redeliver A, retry A, then replay in reverse storage order. Finally issue new C=4.2. | Before C, 0.325 MWh once with prior 0.350 auditable. Count sender retry separately from broker redelivery. C deliberately restores 0.350. Recompute affected aggregates, never another interval. |
| C06 · Conflict | Reuse an ID with mutated content. Try two distinct conflicting reports with indistinguishable intake order, lost acknowledgment and skewed replicas. | Preserve original evidence. Reject reuse, surface ambiguous order and isolate it. A retry or load timestamp cannot select the winner. Reopen ADR-0004 if order is not reliable. |
| C07 · Missing energy | At a 12 MW site remove one of twelve slots, then restore it. Remove all slots in an hour and all readings in a day. | 11 MWh, 11/12, 91.67%, Partial becomes 12 MWh complete. Empty groups have no numeric energy and zero coverage. |
| C08 · Clock changes | Enumerate 29 March, 1 July and 25 October 2026. Restore 12 MW at the next midnight to a spring day with 420 MWh and one missing closing slot. | 1,656 / 1,728 / 1,800 expected slots. Two offset-distinct autumn 02:30 slots. No skipped spring hour. 420 MWh at 1,655/1,656 becomes 421 MWh complete on the original day. |
| C09 · Quality | Submit an unknown site, off-grid end, ambiguous repeated time, negative MW, above-rating MW, null and valid zero. Advance the clock. | Only valid zero contributes. Rejections include reasons and never conceal missing slots, change current coverage or leak other sites. |
| C10 · Weather | Observe at 10:00, receive 10:12, repeat at 10:14. Check 10:15:00 then 10:15:01 without new evidence. Supply a 10:10 sample at 10:18 for a slot ending 10:15. | Current through 15 minutes. Then outdated with original time. Keep generation visible, suspend new warnings, explain insufficient weather and resume eligible assessment at 10:18. |

## P0 · Operator workflows

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C11 · Solar opening | Compare 10 MW S01 at 800 W/m² and 5.44 MW for three consecutive daylight slots with 12 MW S02 at 600 W/m² and 6.12 MW. Also try 5.441 MW on S01. | S01 is exactly 20% below 6.8 MW and opens only on three. S02 meets its own expectation. 5.441 is insufficient to qualify. Show ranked reasons. |
| C12 · Solar recovery | Start active. Expire weather, then use fresh evidence with expected 6.8 MW and 6.12, 6.2, 6.2 MW actuals. Repeat with an outage, night, a gap and a measured zero. | Pending while stale with last assessment. Exactly 10% restores active status with no recovery credit. Two qualifying readings clear. Exclusions break streaks. Valid daylight zero counts. |
| C13 · Temporal evidence | Deliver a 10:05 slot at 10:18 with a 10:10 radiation drop. Correct an earlier opening slot above the opening threshold in power and replay. | The later observation cannot explain 10:05. Recompute dependent state using eligible evidence only. Preserve original display and suppress duplicate warnings. |
| C14 · Wind limits | Run the [two-block walkthrough](quickstart.md). Introduce a missing gust and a known rain excess together. Then supply two complete equal-peak candidates. | Equality qualifies. 13 m/s fails in hour two. Unknown retains known violations. Earliest wins the tie. No work authorization. |
| C15 · Wind revisions | Keep run A open. Introduce B with a violation. Check A exactly six hours old and just beyond. Repeat across autumn clock change and horizon end. | Pin A and flag B. Refresh explains changed hour. Expiry removes current eligibility. Three elapsed hours required. No partial end-of-horizon window. |
| C16 · Forecast cutoff | Freeze at 16:00 with 40 MWh solar and 60 MWh wind. Add issue 15:55 first received 16:01. Simulate a missed job and a repeat download with missing issue time. | Frozen 100 MWh remains. Latest may differ. Reconstruct only from pre-cutoff evidence. Without it show unavailable. First retrieval stays fixed and labelled. |
| C17 · Forecast coverage | On 23/24/25-hour local days remove one site-hour, then all. Separately try W01 at 12 and 25 m/s, including half an hour of known outage at 12. | 137/138, 143/144, 149/150 Partial. No inputs yields unavailable. D1 curve produces 20, 0 and 10 MWh respectively. Sensitivity cases carry no probability claim. |
| C18 · Accuracy | Use complete paired days 100 vs 90 and 120 vs 125 MWh. Add a partial day. Correct the first actual to 95. Include a clock-mismatched baseline. | Two eligible days. MAE 7.5 and bias +2.5 MWh initially, then 5 and 0 MWh. Retain prior score and original forecasts. Exclude mismatched baseline pairs. |

## Integration, recovery and release evidence

| Case | Priority and exercise | Required result |
| --- | --- | --- |
| C19 · Access | P0. Warm the shared result as manager. Request all sites as S01/S02 operator, replay a manager page token, revoke the grant, expire credentials and disable grant lookup. | An implicit overview covers only assigned sites. An explicit unauthorized request is denied uniformly. No leaked identity, count, timing metadata specific to hidden sites or cached value after denial. |
| C20 · Clients | P0. Replay one model release through all clients. Use keyboard only, hide color, issue ambiguous chat and ask MCP to write. | Same numbers, reason codes, version, clock and scope. Labels remain readable, focus persists, chat clarifies and MCP denies. Redact raw conversations. |
| C21 · Publication | P0. Deliver a signal before its row. Delay epoch A, publish B, retry A. Drop a page and force cache loss during 500 reconnects. | No regressing revision or torn page. Only one fallback per identical result, bounded global work and no unauthorized reuse. Rebuild matches direct reads. |
| C22 · Refresh | P0. Hold a revision fixed through weather expiry, midnight and a permission change. Hide and resume an active tab. | Active checks within 15 seconds. Deadline reevaluation even without data change. Pause hidden polling and recheck on return. Do not reuse stale responses. |
| C23 · Capacity | P0. Run the load protocol below and compare cold, warm and recovered reads for each interface. | Preserve every R7 deadline and report latency percentiles and maximum passing concurrency separately. |
| C24 · Recovery | P0. Interrupt a subscription, delay archive delivery and replay 24 hours with duplicate and older corrected inputs into isolation. Fail a reconciliation deliberately. | No double counting, no switch on disagreement, prior state recoverable. Measure one-hour recovery and 99% monthly target separately. An hour-long trial cannot prove monthly availability. |
| C25 · Sources | P1. Before authorized live use verify rights and seven local days per site, recording every failed request, required variable and observation age. | Target ≥60% of daylight checks current and ≥95% of hourly forecasts usable per site. Report consecutive usable runs, terms, attribution and failures. Requalify before changing site or source. |
| C26 · Cost and retention | P1. Review regional service compatibility and separately priced workloads. Use a virtual clock for expiry and shorter provider restrictions. | Pilot estimate and €5/€8/€10 warnings reported separately from capacity cost. Validate expiry across raw, archives, derived copies and logs. No hidden live calls. |
| C27 · Reproducibility | P0. Repeat the same six-site scenario twice and compare independent inputs and expected decisions. Remove station evidence and inspect fault labels. | Reproducible inputs and results. Simulated power continues, labelled as simulated. Fault truth stays hidden. No synthetic observation enters live assessment. |

**C27 minute averages.** Use the [simulator contract](contracts/events.md#repeatable-simulation) with five one-minute values of 4, 5, 6, 5 and 4 MW and a fully unavailable third minute due to planned maintenance. Expect (4 + 5 + 0 + 5 + 4) ÷ 5 = 3.6 MW and 0.3 MWh. Replay with a delayed retry. The energy remains unchanged. Verify that only the simulator and test harness see the minute inputs and truth labels.

## P0 · Station assignments

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C28 · Switch and replay | Change S01 from station A to B at 10:00. Supply distinct valid radiation readings at both stations. Deliver the slot ending 10:00 after the slot ending 10:05. Replay the original revision after a later reassignment. | The first interval uses A and the next uses B, regardless of arrival order. Evidence identifies each assignment revision. Replaying the original decisions reproduces both mappings. Revised evidence invalidates only affected summaries. |
| C29 · Invalid mapping | Try an overlap, a five-minute gap, an unknown station, priority 2 and a change at 10:02 in separate candidate revisions. Also remove a mapping during an isolated read. | Reject each invalid revision before activation. An unresolved read signals a configuration error. Generation remains visible and the assessment cannot silently choose another station. |
| C30 · Shared station | Assign S01 and S02 to the same primary for one slot. Supply 6 MW each, fresh temperature and radiation older than 15 minutes. A different station has fresh radiation. Query those two sites only. | One station sample per variable, two distinct site slots, 12 MW total, 1 MWh and 2/2 generation coverage. Preserve radiation age. Both solar assessments report insufficient current weather with no new warnings or automatic fallback. |

## Schema evolution

**Priority P0.** Use isolated fixtures for [schema evolution](contracts/events.md#schema-evolution). Enable the hypothetical generation major 2 only for the migration and replay cases.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C31 · Additive change | Submit consecutive schema 1 slots at 4.2 MW. Omit the optional temperature in the first and include 42.5 °C in the second. Read both with the prior and updated mappings. | Both readers return 0.350 MWh per slot and 0.700 MWh total. The updated mapping sees null then 42.5. Both raw envelopes are preserved. |
| C32 · Coexistence and correction | For S01 at 10:05 submit A (v1, 4.2 MW), then B (v2, 3,900 kW), then retry A. For S02 at the same end submit v1 at 6 MW. Query those two sites. Finally send a distinct S01 correction C (v1, 4.2 MW). | After retry, S01 contributes 0.325 MWh once. The pair gives 9.9 MW, 0.825 MWh and 2/2 coverage. C restores 4.2 MW for S01 despite its lower schema version. Reusing B's ID with a changed body is a conflict. |
| C33 · Retirement and replay | Try missing and unknown majors. After all live v1 generation senders migrate and retries drain, retire that live major. Submit a new v1 generation report, a supported v1 observation and a v2 generation report. Replay archived C32 inputs in reverse storage order, then repeat without the v1 decoder. | Missing, unknown and retired live majors yield 400 with a reason and create no valid slot. Other enabled pairs remain accepted. Full replay reproduces C32 with unchanged clocks, coverage and revisions. Without the decoder, flag incomplete recovery and block promotion. |

## Data quarantine

**Priority P0.** Exercise the [quarantine contract](contracts/events.md#data-quarantine) with the R43 bounds. Query only the named sites for the five-minute slot ending 10:05.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C34 · Mixed validity | Publish S01 = 150 MW and S02 = 6 MW. Retry S01 unchanged. At 10:07 inspect the pair after processing. Correct S01 to 4.2 MW with a fresh ID. Replay the inputs. | S01 is unavailable with a rejection reason. S02 contributes normally. Partial result is 6 MW, 0.500 MWh and 1/2. Correction yields 10.2 MW, 0.850 MWh and 2/2. One resolved case retains the original receipt, rule, first detection time and correction link through replay. Raw content is restricted. |
| C35 · Valid zero | Publish S01 = 0 MW in daylight with 800 W/m² of current radiation. Then publish a distinct revision of −3 MW. Read S01 and inspect restricted quarantine history. | The original zero remains the winner with 0 MW, 0 MWh and 1/1 coverage. It remains eligible for the solar assessment. Only the negative revision opens a quarantine case. No extra slot or extra warning observation is counted. |

## Anomaly detection

**Priority P0.** R52 confirms both detectors, separate history and the [frozen sensor defaults](contracts/decisions.md#anomaly-detection). Use the defaults unless a case overrides one parameter. Confidence is lower at zero and rated power. The default meter recovery count is one. For a higher recovery count, each consecutive eligible reading must differ from the original frozen value. Solar recovery uses the separate R27 settings. Apply the confirmed [maintenance boundary](contracts/decisions.md#scheduled-maintenance) and [night and low light rule](contracts/decisions.md#night-and-low-light) to both detectors. Use the same observation eligibility for both rules. Use S01 at 10 MW in daylight, one primary assignment and a fresh observation for each slot. Keep simulator labels hidden. Check both direct and cached paths against the same revision.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C36 · Meter only | From 10:05 through 10:30 supply six identical 4.2 MW averages and radiation of 400, 440, 480, 520, 560 and 600 W/m². Repeat with the final observation at 599 W/m². In a third run use 400, 600, 480, 520, 560 and 400 W/m² and retry slot five before slot six. | Five unique slots cannot open a case even at 200 W/m² of variation. At six slots a 200 W/m² range opens one case even when the first and last observations match. A 199 W/m² range opens none. Peak expected output is at most 5.1 MW, so no shortfall warning. All runs give 2.1 MWh, 6/6 and no rejection. |
| C37 · False alarms | Vary C36 independently with constant sunlight, night, a planned outage, a missing slot, stale radiation, an assignment switch or a middle reading of 4.2001 MW. | No frozen sensor case in any variant. Equal displayed values cannot hide a real change. Missing generation gives 5/6 coverage. A weather gap alone leaves 6/6. |
| C38 · Both reasons | Use the first C36 run with 2.4 MW throughout. Refresh repeatedly and retry the final report. Compare dashboard, chat and MCP for an assigned user and a user without S01 access. | Even the lowest expectation is 3.4 MW. One shortfall opens on slot three, one meter case on slot six. Show the authorized user one site with two reasons. Only two openings persist. Count 1.2 MWh and 6/6 once. No name, value or evidence leaks outside scope. |
| C39 · Recovery and correction | After the first C36 run let radiation expire, then resume with fresh evidence and 4.3 MW. Separately replay that run with a later correction from 4.2 to 4.32 MW at 10:15. Replay the revised inputs twice. | Expiry makes the case pending. The new eligible value resolves it. In the correction run withdraw the original opening, preserve the prior result and revise the six-slot total to 2.11 MWh with 6/6. No duplicate transitions or reset of detection time. |
| C40 · Rule revision | Repeat the first C36 run with just the minimum range changed to 201 W/m². Separately change only the count to seven and add a seventh 4.2 MW slot with 400 W/m² at 10:35. Replay the original revision. Try overlapping versions, a zero count and a negative minimum. | Neither override opens at slot six. The seven-slot version opens at 10:35 after 35 minutes with 2.45 MWh and 7/7. Original evidence still reproduces one opening at 10:30 under the six-slot and 200 W/m² defaults. All versions retain 2.1 MWh over the first six slots. Reject invalid configurations and retain the last verified version. |
| C41 · Confidence at zero and rated power | Repeat the first C36 run at constant 0 MW, then separately at 10 MW. Compare with 4.2 MW and 9.9999 MW before rounding. Check history, dashboard, chat and MCP. Repeat at both limits with a 199 W/m² range. | At 200 W/m² each run opens one meter case on slot six. Only 0 and 10 MW have lower confidence, explained by a possible stop or output limit respectively. Both have 6/6 coverage, contributing 0 and 5 MWh respectively. Zero also opens the shortfall warning on slot three with no sensor confidence on that reason. Rated output opens no shortfall. No meter case opens at 199 W/m². |
| C42 · Independent recovery | Start with both C38 warnings at 10:30. Supply 5.1 MW and 600 W/m² at 10:35 and 10:40. Retry 10:35. Repeat with only `recovery_readings` set to 2 throughout. | With the default, the first change from 2.4 MW resolves the meter at 10:35. Under the R27 defaults the shortfall stays active until 10:40. With two required, the retry adds no credit and the meter resolves at 10:40. Both slots differ from the frozen value. Each run preserves one meter opening and one resolution. Replay reproduces the same history and all channels agree. |

**C42 variants.** With two required, return to 2.4 MW at 10:40 or omit that slot. In either run 5.1 MW at 10:45 alone cannot resolve the case. A second eligible 5.1 MW at 10:50 resolves it. Reject zero, negative and fractional recovery counts before activating a rule version.

During qualification compare detections with hidden fault labels, including legitimate constant output. Report false alarms per site-day, detection delay, missed faults and windows with insufficient evidence separately.

## Solar performance factor

**Priority P0.** R26 confirms the [capped power calculation](contracts/decisions.md#expected-solar-power), the 0.85 default and separate overrides per solar plant. The factor bounds, version selection and forecast treatment below are D1 defaults. Use fictional factors for these checks only.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C43 · Per-plant benchmark | Start clear. Repeat C11 with S01 at 5.44 MW under 800 W/m² for three slots. First omit the override, then run separately with S01 set to 0.80. Leave S02 at its default under 600 W/m². Compare the three channels. Try 0, −0.1 and 1.1 as explicit overrides. | S01 expects 6.8 MW at 0.85 and 6.4 MW at 0.80. Only the 20% shortfall opens on slot three under the R27 defaults. The other shortfall is 15%. Show the applied factor. Both runs yield 1.36 MWh and 3/3 for S01. S02 still expects 6.12 MW. Reject invalid overrides before activation. |
| C44 · Effective time and replay | Set S01 to 0.80 from 10:30, previously 0.85. Deliver the slot ending 10:30 after the one ending 10:35 at 800 W/m². Replay both after a later update. Separately freeze a 10:00–11:00 daylight forecast with 800 W/m² throughout, no outage and only 0.85 known by cutoff. Add the 10:30 change after cutoff and recompute the latest estimate. | The two slots use 0.85 and 0.80 respectively, including on replay. The frozen hour stays at 6.8 MWh. Under the R36 default the new estimate gives 0.5 × 6.8 + 0.5 × 6.4 = 6.6 MWh. Preserve both revisions. |

## Solar warning detection

**Priority P0.** Test the [R26–R27 opening settings](contracts/decisions.md#solar-detection-settings) independently of the recovery settings. Start each run clear. Use S01 at 10 MW, a fixture factor of 0.80, daylight, fresh radiation, no outage and consecutive five-minute intervals.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C45 · Exact boundaries | Supply 125 W/m² and 0.8 MW per slot. Retry the second slot before the third. In separate runs change only the middle slot to 124.99 W/m² with 0.79 MW, or keep 125 W/m² and use 0.8001 MW. | The baseline expects 1 MW, exactly 10% of rating, with a 20% shortfall. No warning after two slots or the retry. Open once after three. In the variants, 0.99992 MW expected falls below the floor despite a qualifying shortfall, and 0.8001 MW gives only 19.99% shortfall. Each breaks the sequence even if rounded for display. |
| C46 · Independent overrides | Repeat the C45 baseline with only the minimum expected fraction raised to 0.11, then only the opening shortfall fraction raised to 0.21, then only the count raised to four. Replay the original revision. Test zero counts, fractional counts and fractions outside the D1 bounds. | Neither percentage override permits opening. With four required, open only after 20 minutes. The original revision still opens after 15 minutes. The 0.11 minimum also excludes the meter readings. The other overrides affect only underperformance. The two recovery counts and meter opening thresholds remain unchanged. Reject invalid configurations before activation. |

## Solar warning recovery

**Priority P0.** Start each run with an active S01 shortfall warning. Use five-minute slots with 6.8 MW expected whenever the evidence is eligible. Check the [R27 defaults](contracts/decisions.md#solar-detection-settings) against the full precision readings in the dashboard, chat and MCP evidence.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C47 · Strict boundary | Supply 6.46, 6.12, 6.1201 and 6.46 MW in order. Retry slot three before delivering slot four. Replay the same evidence. | The first reading earns one recovery credit. Exactly 10% shortfall in slot two resets the count. Slot three qualifies before rounding, even though its displayed MW may equal slot two. The retry adds no credit. Clear once on slot four and retain one resolution on replay. |
| C48 · Independent settings | Supply 6.46, 6.46, 6.8 and 6.8 MW. Compare the defaults with two separate rule versions. Change only the recovery threshold to 5% in one and only the solar recovery count to three in the other. | The default clears on slot two. With the 5% threshold, the first two readings are exactly on the boundary and the warning clears on slot four. With three required it clears on slot three. The opening settings, 10% minimum expected share of capacity and frozen sensor recovery count remain unchanged. |
| C49 · Weather expires during recovery | Start active. At 10:15 assess 6.2 MW against 6.8 MW expected using radiation measured at 10:02. Check 10:17:00 and 10:17:01 without new input. Fetch the same observation again. Receive 6.2 MW for 10:20. At 10:21 deliver eligible radiation measured at 10:19. Keep the benchmark at 6.8 MW and supply 6.2 MW again at 10:25. | At exactly 15 minutes the recovery count remains one. After expiry the same warning is pending with zero credit. A repeat fetch changes nothing. At 10:20 all channels still show generation, outdated radiation and the R24 message. At 10:21 assessment resumes automatically and the 10:20 slot earns one credit. Only the 10:25 slot clears the warning. Direct and cached paths agree. Replaying the same evidence preserves one case. |
| C50 · Missing generation during recovery | With fresh weather throughout, supply 6.2 MW at 10:15. Omit 10:20 and inspect at 10:21:59 and 10:22:00. Supply 6.46 MW at 10:25. At 10:28 send 6.3 MW for 10:20 and retry it. Compare direct and cached results in all channels. | No early missing declaration. At 10:22 show **Unavailable**, 6.2 MW at 10:15 separately as outdated, the same warning pending and zero recovery credit. No weather error. At 10:25 there is one new credit. After backfill, 10:15 and 10:20 form a qualifying pair. Revised history clears at 10:20 and remains clear at 10:25. Preserve the original pending display and late receipt. Restore 0.525 MWh once and keep 6.46 MW current. |

**C50 variants.** A valid receipt at exactly 10:22 for 10:20 avoids a missing declaration even if the warehouse is behind (C03). Separately repeat the late case with 5.44 MW for 10:20. The revised shortfall is 20% and the 10:25 reading earns only the first recovery credit. The warning must remain open.

## Scheduled maintenance

**Priority P0.** Verify the [confirmed maintenance rule](contracts/decisions.md#scheduled-maintenance) for S01 from 10:00 to 10:30 unless the case specifies other times. Use daylight, a 10 MW rating, factor 0.85 and fresh station observations. Times identify interval ends. Compare dashboard, chat and MCP through direct and cached reads. Check that the schedule affects only S01 and that both boundaries take effect without waiting for a report.

| Case | Inputs | Expected evidence |
| --- | --- | --- |
| C51 · Maintenance interrupts detection | Start clear with two qualifying consecutive 2.4 MW readings at 600 W/m². During maintenance send six 2.4 MW readings ending 10:05 through 10:30, with radiation of 400, 440, 480, 520, 560 and 600 W/m² respectively. Repeat the six readings and radiation sequence from 10:35 through 11:00. | Maintenance contributes 1.2 MWh and 6/6 coverage. Despite qualifying shortfalls and a radiation range of 200 W/m², neither rule opens. Both start counting again at 10:35. Underperformance opens at 10:45 and the meter warning at 11:00. An unaffected site with the same inputs continues assessing throughout. |
| C52 · Maintenance interrupts recovery | Seed two open cases with one recovery credit each. The frozen value is 2.4 MW. Set meter recovery to two readings. Supply 6.2 MW at 800 W/m² throughout maintenance and again at 10:35 and 10:40. Retry the 10:35 report. | At 10:00 retain both cases pending with zero credits. No maintenance reading clears either one. At 10:30 both are still pending. At 10:35 each earns one credit, even on retry. Both resolve once at 10:40 using their original case IDs. With the default meter count of one and zero initial meter credits, the meter resolves at 10:35 and underperformance at 10:40. |
| C53 · Partial maintenance intervals | Schedule maintenance from 10:02 to 10:12. Start clear. Supply 2.4 MW every five minutes from 10:05 through 10:30 at 600 W/m². Repeat with the 10:15 report delivered at 10:21 and retried. | Exclude the readings ending at 10:05, 10:10 and 10:15 from both detectors. They contribute 0.6 MWh with 3/3 coverage once received. At 10:15 maintenance has ended, but the on-time reading still overlaps it. Counting starts at 10:20. After backfill the 10:20 reading remains current and the first credit stands. Underperformance opens at 10:30 in both runs. |

**C51 late report variant.** Withhold the reading ending 10:10. Show **Unavailable** at 10:12, with 5/6 coverage and 1.0 MWh for the maintenance period at 10:30. Backfill at 10:37 and retry. Restore 6/6 and 1.2 MWh once. The post-maintenance counts and opening times stay unchanged.

**C53 recovery variant.** Start with both cases open and a frozen value of 2.4 MW. Keep the 10:02–10:12 schedule. Use the default recovery counts and supply 6.2 MW at 800 W/m² from 10:05 through 10:25. Both cases stay pending through 10:15. The meter resolves at 10:20 and underperformance at 10:25.

**C53 boundary variants.** For maintenance from 10:05 to 10:10, exclude only the reading ending at 10:10. The reading ending at 10:05 belongs to the preceding sequence and the one ending at 10:15 starts a new one. For maintenance from 10:04:59 to 10:05:01, exclude both the 10:05 and 10:10 readings. Each overlaps maintenance by one second.

## Night and low light

**Priority P0.** Check [both detectors](contracts/decisions.md#night-and-low-light) on S01, rated at 10 MW, with the C45 factor override of 0.80 and fresh observations. Use five-minute readings and the default 10% minimum. For C54 and C55 supply the daylight classification separately. C56 checks the midpoint rule itself. Compare direct and cached results in dashboard, chat and MCP.

| Case | Inputs | Expected evidence |
| --- | --- | --- |
| C54 · Zero output overnight | Begin clear with two qualifying daylight zeros. Continue reporting 0 MW throughout the night at 0 W/m². After sunrise supply 124.99 W/m², then 125, 165, 205, 245, 285 and 325 W/m². Keep actual output at zero. | Six reported night slots give 0 MWh and 6/6 coverage. Both opening counts reset. The first daylight reading expects 0.99992 MW and remains excluded. At 125 W/m² expected power reaches 1 MW. Start both counts at one. Underperformance opens at 205 W/m², the third eligible slot. The meter case opens with lower confidence at 325 W/m², the sixth, with a fresh 200 W/m² range. |
| C55 · Low light during recovery | Start with two open cases, a frozen value of 2.4 MW and one recovery credit each. Set meter recovery to two. In daylight supply 0.96 MW at 124.99 W/m², then twice at 125 W/m². Retry the first 125 W/m² reading. | The dip contributes 0.08 MWh but resets both counts and leaves both cases pending. Even a displayed 1 MW cannot qualify the unrounded 0.99992 MW. At 1 MW expected the shortfall is 4% and the meter differs from 2.4 MW. Each case earns one credit, unchanged by the retry. Only the second eligible slot resolves both original cases. |
| C56 · Sunrise and sunset | Use synthetic site elevation crossings at 07:03 rising and 19:03 setting on the same day. Check intervals ending at 07:00, 07:05, 07:10 and 19:00, 19:05, 19:10. Isolate daylight with otherwise eligible inputs. Repeat with the 07:05 report arriving at 07:11. | Both detectors classify the morning slots as night, night, daylight and the evening slots as daylight, daylight, night. The 07:05 and 19:05 midpoints are 07:02:30 and 19:02:30. The late 07:05 reading still counts as night and contributes to generation once. The 07:10 reading stays current. |

**C55 night variant.** Replace the dip with a night slot. To isolate the daylight check, give the rule an otherwise qualifying expected 1 MW and 0.96 MW actual as synthetic test inputs. Neither case may recover. With the default meter count of one and zero initial meter credits, the first eligible daylight change clears the meter while underperformance needs both eligible readings.

**C56 boundary and replay checks.** Use synthetic midpoint elevations of −0.001°, 0° and +0.001°. Under the D1 convention only the last is daylight, even if all display as 0°. With expected power of 0.99992 MW, even that daylight slot remains ineligible. Replay the same measurements after a later site configuration change and use a station whose horizon crossing differs from the plant’s. Verify the original site version and midpoint in the evidence. Changing the display time zone leaves the classification unchanged.

## Solar warning ranking

**Priority P0.** Test the [R27 order](contracts/decisions.md#solar-warning-ranking) in dashboard, chat and MCP through direct and cached reads. Use the three pilot ratings, fresh observations of 800 W/m² throughout, daylight, factor 0.85 and no exclusions. End all runs at the same measurement time. Begin clear and supply each plant’s actual MW for every five-minute slot in its run.

| Case | Inputs | Expected evidence |
| --- | --- | --- |
| C57 · Active warnings | S01 (10 MW) reports 4.76 MW for nine slots. S02 (12 MW) reports 5.712 MW for four slots. S03 (8 MW) reports 2.992 MW for three slots. Read as the manager and as the S01/S02 operator, including one result per page. | Expected MW are 6.8, 8.16 and 5.44 respectively. The manager sees S03 (45%, 15 min), S01 (30%, 45 min), S02 (30%, 20 min). The operator sees S01 then S02, with no gaps or references to S03. Both paths return the same order for each scope and revision. |

**C57 tie-breaks.** Keep power values unchanged. Swap S01 and S02 run lengths. S02 must now precede S01. Give both four slots and reverse their input order. The D1 ascending ID convention puts S01 before S02 every time. S03 leads throughout.

**C57 precision.** Return to the original durations and change only S02’s latest actual to 5.7119 MW. Both percentages display as 30.00% at two decimal places. S02 now has a slightly larger shortfall than S01 and ranks second behind S03 despite its shorter run. Retry the report. The order and durations stay unchanged.

## Solar investigation groups

**Priority P0.** Check [investigation groups](contracts/decisions.md#solar-investigation-groups) on the dashboard, in chat and through MCP with the same scope and revision. Compare direct and cached reads. Repeat with one site per page and reversed input order. Use the three pilot plants and default rules. Times are local to Madrid.

| Case | Inputs | Expected evidence |
| --- | --- | --- |
| C58 · Both warnings and independent recovery | At 10:30 give S01 both active warnings from C38, S02 an active meter warning at rated power and S03 a pending shortfall. Hold the other sites’ states steady. At 10:35 and 10:40 supply S01 with 2.4 MW and fresh 300 W/m². Retry 10:35. At 10:45 supply 2.55 MW at 300 W/m². | At 10:30 the manager sees S01, S02, S03 in groups 1, 2, 3 respectively. Show S01 once with both reasons and 1.2 MWh for the original six slots. At 2.55 MW expected, 2.4 MW is about 5.88% short. The first recovery credit leaves S01 in group 1. At 10:40 the shortfall clears and S01 moves to group 2 ahead of S02, keeping its original meter case. At 10:45 the meter resolves and S01 leaves the list. Retain both histories. |
| C59 · Sensor confidence and duration | End three constant runs together. Alternate eligible radiation between 400 and 600 W/m². S01 reports 4.2 MW for 30 minutes, S02 reports its rated 12 MW for 60 minutes and S03 reports 4 MW for 40 minutes. | All three belong to group 2. The two standard confidence sites appear first, S03 then S01 by duration. S02 has lower confidence despite the longest run. Reduce S03 to 30 minutes and expect S01, S03, S02 under the D1 site ID tie-break. |
| C60 · Pending duration | Set both S02 reasons pending at 09:55, S03 at 10:05 and S01 at 10:15. Add another interruption to S02 at 10:25. Read the list at 10:30. | The pending periods are 15, 35 and 25 minutes respectively. Group 3 shows S02, S03, S01. S02 has one entry and two reasons. The extra interruption preserves its pending start. The S01/S02 operator sees only S02 then S01, with no gaps or references to S03. |

**C60 mixed states.** In independent revisions give S02 an active meter case with a pending shortfall, then an active shortfall with a pending meter case. Expect one entry with both reasons in group 2 and group 1 respectively. Separately keep one S02 reason pending from 09:55 and the other from 10:20. At 10:30 show 35 minutes pending. Resolve the older case at 10:30 and expect 10 minutes pending, moving S02 behind S01.

## Pending warning details

**Priority P0.** Compare all [eight operator fields](contracts/reads.md#pending-warning-details) through direct and cached reads on the dashboard, in chat and through MCP. Use Madrid time, daylight and the S01 default factor. Read each revision as an authorized operator and check that a user without S01 access cannot retrieve its details.

| Case | Inputs | Expected evidence |
| --- | --- | --- |
| C61 · Historical shortfall | Start with an open shortfall warning. At 10:15 assess 4.624 MW against 6.8 MW expected using 800 W/m² measured at 10:05. Check at 10:20:00. Receive 6.46 MW for 10:20 at 10:20:01. Refresh and retry. | At exactly 10:20:00 the observation is still current. At 10:20:00.000001 the same S01 solar underperformance warning enters **Pending reassessment** for outdated weather. Show **Insufficient current weather data**. Keep the 10:15 assessment and its 32% historical shortfall together. Display pending since 10:20 and automatic reassessment when eligible weather returns. Show 6.46 MW as current generation with no current shortfall. A retry leaves both times unchanged. |
| C62 · Two warnings and two interruptions | Use C38 at 10:30. Schedule maintenance from 10:32 to 10:40. Omit the report ending at 10:35. Check at 10:37 with fresh weather. Receive valid reports at 10:40 and 10:45. At 10:45 use 5.1 MW and 600 W/m². | At 10:37 show one S01 entry with two warnings pending since 10:32. Explain maintenance and missing generation and show the next eligible report after maintenance as the trigger. Both last valid assessments are at 10:30. Only the underperformance reason shows the historical 52.94% deficit. The meter retains its own 2.4 MW evidence. The 10:40 reading overlaps maintenance. At 10:45 the meter resolves and the shortfall warning remains pending with its original start and a new 0% result. |

**C61 resumption.** At 10:21 assess the 10:20 report using newly available 800 W/m² measured at 10:19. The shortfall is 5%. Update the last valid assessment to 10:21, keep the 10:20 pending start and replace the weather explanation with the remaining recovery condition. A second 6.46 MW reading at 10:25 with eligible weather clears the warning. Preserve the earlier display in history.

## Recovery progress

**Priority P0.** Compare [recovery details](contracts/reads.md#recovery-progress) on the dashboard, in chat and through MCP. Check direct and cached reads at the same revision. Use S01 in daylight with the default performance factor. Times are local to Madrid. Keep the two warning states independent.

| Case | Inputs | Expected evidence |
| --- | --- | --- |
| C63 · Progress after delayed evidence | Continue C61. At 10:21 the delayed observation permits assessment of 6.46 MW for 10:20 against 6.8 MW expected. Refresh and retry the report before the next interval. Supply 6.46 MW again at 10:25. | The underperformance warning remains pending with 5% shortfall, **1 of 2 readings**, requirement **shortfall below 10%** and next scheduled assessment **10:25**. The pending start remains unchanged. No retry credit. The second qualifying interval resolves the warning once. |
| C64 · Independent rule settings | Start with both C38 cases open at 10:30 and frozen power of 2.4 MW. Use a rule version throughout this run requiring three consecutive readings with shortfall below 8% and two consecutive meter readings that each differ from the frozen value. Use fresh 800 W/m² throughout recovery. Supply 6.46 MW at 10:35 and 6.256 MW at 10:40. | At 10:35 show 5% shortfall and **1 of 3** below 8% for underperformance. Show 6.46 MW and **1 of 2** different from 2.4 MW for the meter. Both next assessments are 10:40. At 10:40 exactly 8% resets underperformance to **0 of 3**. The meter resolves because both readings differ from 2.4 MW. Only the underperformance warning remains open. |

**C63 interruption variant.** Repeat C49 and inspect the first qualifying reading at 10:15. After the observation expires, both serving paths replace 1 of 2 with 0 of 2 and show the weather reason. Under the D1 default the next eligible assessment time is unknown. A repeat fetch adds no credit. After evidence arrives at 10:21 the first new credit gives 1 of 2 with 10:25 as the next scheduled assessment.

**C64 defaults and history.** Repeat from the start using the default rules. The meter resolves at 10:35 on the first change. Solar progress at 10:35 is 1 of 2 below 10% and the 8% reading resolves it at 10:40. Read the original override revision again. Its 10:35 display still shows 1 of 3 and 1 of 2 with the original conditions. No resolved warning appears as awaiting confirmation.

## Solar capacity cap

**Priority P0.** Verify the [R26 benchmark](contracts/decisions.md#expected-solar-power) independently of the read service. Start each run clear. Use S01 at 10 MW in daylight, no maintenance and three consecutive five-minute intervals with fresh, eligible observations. Compare direct and cached results in dashboard, chat and MCP.

| Case | Inputs | Expected evidence |
| --- | --- | --- |
| C65 · Cap before comparing | Supply 1,200 W/m² and 8.1 MW in each interval with factor 0.85. Repeat at 8 MW actual. | The calculation gives 10.2 MW before the cap and 10 MW expected. At 8.1 MW the shortfall is 19%. No warning opens. An uncapped comparison would incorrectly exceed 20%. At 8 MW the shortfall is exactly 20% and one warning opens on the third interval. Actual totals are 2.025 MWh and 2 MWh respectively, each with 3/3 coverage. |

**C65 factor variant.** Set the plant factor to 0.80. Verify 9.6 MW expected at 1,200 W/m² and exactly 10 MW at 1,250 W/m². Apply the factor before capping. Preserve the original station readings for the sensor rule.

## Solar evidence and revisions

**P0.** Use S01 in daylight. Compare the detail view, chat and MCP with the same evidence, including after a correction.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C66 · Explain the decision | Use C11 with Xinzo 19027 and an 800 W/m² sample at 10:10 for the 10:15 assessment. Expand [the calculation](contracts/reads.md#solar-calculation). Correct that observation to 640 W/m². Separately withhold radiation and try the C65 cap. | Original 10 × 0.85 × 0.8 = 6.8 MW. The 1.36 MW gap is 20%. The revised benchmark equals 5.44 MW and the qualifying run breaks. Retain the original explanation and actuals. Without weather return null shortfall. In C65 show 10.2 before and 10 MW after the cap. |
| C67 · Broken sequence | Use S01 at 2.4 MW. Supply three slots at 400 W/m² from A then three at 600 W/m² from B, changing the assignment at the shared boundary. Separately withdraw the third sample as invalid while a recent earlier value is still available. Replay the old sample. | No six-slot meter window spans the switch. The shortfall case opened at slot three, goes pending at the switch and reactivates on the next eligible deficit under the same ID. In the separate withdrawal run no opening is justified at slot three. A replay cannot undo the withdrawal. Both runs still yield 1.2 MWh and 6/6. |

## Forecast selection and wind

**P0.** Start each case independently. Use W01, the fictional ground inspection and [one selected run](contracts/events.md#observation-and-forecast-revisions) at each decision instant. Check the historical view as well as refreshed results.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C68 · Multipart cutoff | Run A issued at 10:00 is ready at 10:15. B issued at 15:55 has part one at 15:58 and final availability at 16:01. Repeat part one. B lacks a gust for one hour but has hub wind. Repeat with A having no issue and first seen at 10:00. | At 16:00 A is exactly eligible and frozen. Show inferred age in the fallback run. At 16:01 B can supply the latest estimate. Wind windows needing that gust are unknown even if A supplied it. A duplicate cannot complete B. Without B, A expires just after 16:00. |
| C69 · Sliding candidates | Start at 10:00, use five hours with 7 m/s wind, 0.2 mm rain and gusts 11, 10, 10, 10, 11 m/s. Leave all later hours empty. At the same controlled 10:00 clock, advance the input revision. Change the 12:00 gust to 13 and remove 11:00 wind in a new run. | Initially 46 starts. Rank 11:00 before 10:00 then 12:00, with gust margins 2, 1, 1 m/s. The other 43 are unknown. Refresh gives zero candidates, 45 unknown, one failed at 12:00. Show the −1 m/s breach even with a gap. Preserve A. |
| C70 · Elapsed time and measurements | Start at 10:10 and then separately at 01:00 on both Madrid clock-change dates in 2026. Use C14 passing values. Remove one of the repeated autumn hours. In separate runs supply instantaneous wind or hub wind alone in place of mean 10 m wind. | At 10:10 there are 45 starts from 11:00 through 07:00 two dates later. At 01:00 the first end is 05:00 +02:00 in March and 03:00 +01:00 in October. Removing either autumn occurrence makes that window unknown. Wrong variable support also gives unknown. Never authorize work. |

## Outlook and scoring

**P0.** Exercise the [frozen and latest estimates](contracts/decisions.md#frozen-and-latest-estimates) and compare the same authorized results on all channels. Each projection fixture covers one hour unless specified.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C71 · Overlapping outages | At cutoff S01 has 800 W/m² forecast for 10:00–11:00, factor 0.85 changing to 0.80 at 10:30 and outages 10:15–10:30 and 10:20–10:45. Cancel the latter after cutoff. | Freeze 15 min at 6.8 and 15 min at 6.4 MW, giving 3.3 MWh central, 2.64 lower and 3.96 higher. Count one site-hour per case. Latest central is 1.7 + 3.2 = 4.9 MWh. The frozen inputs stay unchanged. |
| C72 · Curve and coverage | Give W01 separate hourly 100 m means of 3, 6, 12, 24 and 25 m/s. Try a full planned outage first with valid 12 m/s then with missing hub wind. Also remove solar radiation during a night hour. | Central outputs are 0, 20/9, 20, 20 and 0 MWh. At 24 m/s the lower-input case gives 20 MWh and the higher one gives 0. The full outage with a valid input is covered at zero. Both missing-weather variants lose the site-hour. |
| C73 · Fair comparison | Use C18 before correction. First day persistence predicts 88 MWh. The second baseline has a mismatched day shape. On a third day remove a wind actual only, with solar forecast and actual both 40 MWh. Correct the first portfolio actual from 90 to 95. | Portfolio primary initially uses two days, MAE 7.5 and bias +2.5 MWh. On the common day only, model MAE 10 and bias +10 versus baseline 2 and −2 MWh. Day three still counts for solar with zero error. After correction primary MAE is 5 and bias 0. Baseline stays 88 and its common-day error is now −7. |
| C74 · Lost freeze job | At 16:00:00 record eligibility for the C16 total. Run the delayed job twice at 16:04 after a newer version appears. Repeat without any provable cutoff manifest or recoverable contemporaneous inputs. Query before cutoff, after the missed cutoff and after reconstruction. | Awaiting cutoff, then delayed, then one frozen 100 MWh result with original cutoff and separate creation time. No duplicate rows or scoring pairs. Without proof the frozen answer is unavailable. The later estimate never substitutes. If all dates are excluded, errors are null with zero eligible dates. |

## Operational boundaries

**P0 except C75 (P1).** Use synthetic identities, outage clocks and local fixtures only. Repeat reads on both serving paths.

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C75 · Source qualification | Simulate seven normal Madrid dates, 700 daylight checks with 420 current, 168 hourly checks with 160 usable. Remove one qualifying observation, then separately one forecast. Count network failures. | 420/700 = 60% and 160/168 ≈ 95.24% meet the targets. 419/700 or 159/168 fail. Never average sites together or remove outage minutes. Record rights separately. |
| C76 · Missing or in transit | At 10:07 for 10:05 show three 6 MW winners, S01 processing, S02 confirmed absent and W01 uncertain. Resolve W01 as missing, then deliver S01 at 4 MW with original receipt 10:06:45. Repeat with an older publisher completing last. | Partial 18 MW, 3/6. Only S02 is confirmed missing initially. Reconcile to 22 MW, 4/6 with S02 and W01 absent. S01’s R7 deadline stays 10:07:45. Older publication cannot regress coverage. Record a 10:07:46 delivery as a miss. |
| C77 · Mixed roles | Give one user solar access to S01 and wind access to W01. Request both generation values, S01 evidence, W01 windows, manager scores and a stolen comparison reference to W02. Revoke W01 while paging and fail grant lookup. | Return only the two authorized sites and relevant decisions. Deny scores and the foreign comparison. Revocation invalidates the old page even on a cache hit. Unverified access discloses nothing. |
| C78 · Source and environment | Accept a registered collector for its source. Attempt a different source, a synthetic load identity at pilot intake and changed contents under the same forecast part ID. Replay during a missing source register version. | Only authorized origins can publish. Reject unauthorized scope with 403. Isolate disputed contents and preserve earlier decisions. Unverified provenance blocks promotion and raises a source incident. |
| C79 · Evidence outage and expiry | Record an authorized recommendation and read its history. Attempt a write as a client. Stop the restricted evidence writer before the next recommendation. Restore a backup after a shorter source retention limit. | Prior evidence remains accessible only while authorized and retained. Deny the client write. Withhold the new recommendation and signal degraded service. The backup cannot resurrect expired inputs. Identify missing proof without disclosing raw values. |
| C80 · Timer race | With no new submission advance through C61 expiry, then deliver a newer valid observation before an old timer retries. Refresh from two dashboards, chat and MCP, then disconnect a dashboard at its next deadline. | One pending transition and reset at expiry. No old timer can replace the newer decision. No extra detector credit, vendor requests or rebuild per viewer. The disconnected page labels the old state historical until authorized revalidation. |

## Combined control cases

These P0 cases connect the security checks to operator decisions. Use separate synthetic runs. Compare every affected read on both paths through dashboard, chat and MCP. Preserve all earlier cases. See [local checks](security/stage-5.md) for partial coverage. Formal execution remains open.

| Case | Independent fixture and action | Required result |
| --- | --- | --- |
| C81 · Diagnostic versus eligibility | For daylight S01 start clear with 10 MW, factor 0.85 and original-valid readings ten minutes apart. Compare 300 → 799 and 300 → 800 W/m² in separate trials. At the second sample measure 5.44 MW. Repeat with a 20-minute gap, reassignment, or a later invalid sample. | Differences of 499 and 500 give expected outputs of 6.7915 and 6.8 MW. Only the second flags and reaches exactly 20% shortfall, earning one opening count. Neither opens a warning alone. No pair across a gap or change. Invalid quality interrupts assessment. Valid generation always counts. Check the separate R52 boundary in C36. |
| C82 · Disputed freeze | Before the C18 correction use 100 vs 90 and 120 vs 125 MWh with eligible baselines. Freeze day one as in C16. Introduce the 16:01 run, then dispute the frozen solar input with the earlier page cached. Run separate variants with both dates disputed, only a baseline disputed, confirmed compromise and independently cleared original evidence. | Keep 100 MWh at cutoff with warning, Latest separate. Remove day one from affected primary and common sets. The portfolio now has one day, MAE 5 and bias −5 MWh. Wind stays eligible. No dates gives null and reasons. A baseline-only dispute preserves the primary. Confirmed compromise keeps the exclusion and warning. Clearance restores two dates, MAE 7.5 and bias +2.5 by new revision if otherwise eligible. Preserve earlier evidence. |
| C83 · Same facts, changed permission | Warm the C04 manager result of 47.5 MW on six sites. Authorize a separate operator for S01 and S02. With no change to readings, revoke S02 between page selection and disclosure. Retry the prior page, evidence and conditional version. Interrupt grant lookup separately. | The operator initially sees 13 MW and 2/2. Reject obsolete scope, discard the view and return no unchanged signal. A fresh authorized overview gives 6 MW and 1/1. Deny explicit S02 evidence. No results on failed grant lookup. Verify separate administration, MFA and grant audit. |
| C84 · Rollback with an incident hold | Stage the C43 factor change without review, then with independent approval. Simulate an advisory against the current build, a declared compromise and loss of the evidence writer. Try restoring a known-good digest with stale grants, missing checks or no second review. Then provide complete verified evidence and the owner's resumption decision in the fixture. | No unreviewed activation or mixed settings. Retain the 20% and 15% examples under their own versions. Block promotion on each defect. Withhold affected new recommendations while recording the incident separately. Only a verified digest, reviewed settings, current scope and restored evidence may resume after authorization. Measure elapsed recovery including review. |

## Security coverage

The [Stage 3 decision](security/decision.md) sets the pilot baseline. The [security test plan](security/security-test-plan.md) defines the exact fixtures, assertions and evidence for **37 planned cases**. Each row links to the enforcing D1 contract. The [reverse mapping](security/security-test-plan.md#mapping-to-d1) identifies the product cases and [work items](tasks.md). A case reference records planned coverage only.

| Control and contract | Allowed | Denied | Failure | Additional checks | Proposed tasks |
| --- | --- | --- | --- | --- | --- |
| CTRL-01 · [Producer checks](contracts/events.md#authenticated-submission) | ST-01A | ST-01B | ST-01C | ST-01D, ST-01E | T004, T007, T008, T010, T037, T041, T044 |
| CTRL-02 · [Source checks](contracts/events.md#observation-and-forecast-revisions), [flags](contracts/decisions.md#weather-integrity) and [withdrawals](contracts/decisions.md#withdrawn-evidence) | ST-02A | ST-02B | ST-02C | ST-02D | T003, T005, T009, T011, T012, T015, T017, T019, T020, T021, T022, T023, T024, T026, T028, T029, T030, T031, T032, T033, T034, T037, T038 |
| CTRL-03 · [Current grants](contracts/reads.md#administration-and-delegated-reads) | ST-03A | ST-03B | ST-03C | — | T006, T014, T016, T017, T018, T035 |
| CTRL-04 · [Rule changes](contracts/operations.md#reviewed-settings) | ST-04A | ST-04B | ST-04C | — | T003, T011, T015, T019, T021, T023, T026, T031, T040, T043 |
| CTRL-05 · [Delegated reads](contracts/reads.md#administration-and-delegated-reads) | ST-05A | ST-05B | ST-05C | — | T006, T014, T016, T020, T022, T023, T025, T027, T028, T030, T033, T034, T035 |
| CTRL-06 · [Publication](contracts/operations.md#integrity-and-publication) | ST-06A | ST-06B | ST-06C | ST-06D | T006, T010, T015, T016, T017, T018, T023, T034, T035, T037 |
| CTRL-07 · [Load and recovery](contracts/operations.md#controls-and-operations) | ST-07A | ST-07B | ST-07C | ST-07D | T006, T010, T016, T017, T018, T036, T037, T038 |
| CTRL-08 · [Workload access](contracts/operations.md#identity-and-evidence) | ST-08A | ST-08B | ST-08C | — | T001, T002, T007, T008, T009, T037, T038, T041, T044 |
| CTRL-09 · [Audit and expiry](contracts/operations.md#identity-and-evidence) and [recovery](contracts/operations.md#incident-recovery) | ST-09A | ST-09B | ST-09C | ST-09D | T006, T015, T017, T032, T034, T037, T038, T039, T040, T043 |
| CTRL-10 · [Supply chain](contracts/operations.md#build-and-release-evidence) | ST-10A | ST-10B | ST-10C | ST-10D | T001, T002, T039, T042, T045 |

Run with the safeguards enabled. Preserve the [incident exercise and results](security/security-test-plan.md#incident-exercise-and-results) separately from routine recovery. Record correct denials as expected behavior and inability to run a required check as blocked. No failed check or missing evidence is covered by the pilot risk decision. Retain findings and independent retests against the implementation revision for Stage 6 before QA.

## Load protocol and evidence

1. Enable the complete security path, including policy checks, evidence writes and byte limits. Record grant revocation lag, denied requests, ingestion isolation and backlog. Replay the six-site trial with ten viewers, including 60 accepted reports in one minute. Use prior-period corrections to create bursts without adding demo sites. Then isolate 500 synthetic sites and viewers for one hour per path. Send 500 reports within five seconds at a five-minute boundary. Include cold start, synchronized reconnect, late correction and 500 distinct filters or grant sets. Stagger ordinary polling.
2. With one late site compare manager 499/500, assigned operator 9/10, and an unaffected operator with full authorized coverage. Backfill to 500/500 and 10/10. Compare common and distinct scopes on both routes. Increase in steps of 50 viewers within the separately approved trial limit. Record the highest tested passing level, bottleneck and first failure if observed.
3. For each normal valid submission measure first receipt to first retrievable evidence in all three channels and separately to active render. Trace superseded submissions in history. A single R7 result over 60 seconds fails that run. Do not erase cold starts or reclassify misses retrospectively. Report failed and blocked requests separately. Compute nearest-rank p95 per channel and route against 3 seconds for dashboard/MCP and 10 for chat under the R45 defaults. Track query scans, cache hits, read/write counts, queue depth, retries and cost per hour.

## Exit and reporting

Smoke selection after build approval is C01, C02, C05, C10, C11, C14, C16 and C19. Run affected cases after every fix and all cases before the relevant qualification. Each run records case, inputs, UTC clock, grant scope, release, revision, expected and actual output, status, duration, reviewer, evidence location and issue reference. Preserve failed attempts. Do not overwrite expected data to obtain a pass.

P0 failures block the affected workflow. P1 source and cost evidence is required before live use. Mark unapproved external checks blocked. Any unauthorized disclosure or incorrect business decision requires escalation and re-review of affected requirements. Evidence must distinguish local checks, target-service measurements, independent QA and explicit business acceptance. No test result authorizes spending or release.
