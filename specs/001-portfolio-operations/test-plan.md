# D1 · Test plan for owner review

**Status** · All product cases below are **Not run**. This document defines acceptance evidence. The [reference arithmetic](quickstart.md) can be checked independently of any product. B1-dependent results are provisional. [Traceability](traceability.md) links cases, [contracts](plan.md) and proposed work.

## Strategy, roles and entry gates

- **Design review now.** Owner examines D1 choices, assumptions and expected outcomes. Resolve rule changes in the specification first. Approval covers only the work explicitly selected.
- **After build approval.** Developers preserve failing examples first, then test the minimal change. Use deterministic inputs, an injectable UTC clock, local transport doubles and isolated synthetic grants. Validate dbt data tests and compare MetricFlow SQL and results with independent calculations. Run smoke checks on each change and the affected cases after every correction.
- **Integration qualification.** In an explicitly authorized isolated environment repeat the workflow against target services, verified identities, actual clocks, failure injection and a browser. Price and authorize any external or paid work separately. Synthetic load never invokes public providers.
- **Independent QA.** A reviewer independent of the author rebuilds expected values from raw fixture inputs, reproduces both failures and passes, and compares dashboard, chat and MCP under the same authorization and revision. Never use a production metric or simulator fault label as the oracle.
- **Business validation.** A solar operator picks the unexplained shortfall, a planner explains why a window failed, and a manager reconciles tomorrow’s estimate to the two technologies. Record actual decisions, confidence limits, unresolved objections and owner acceptance separately.

**Base fixture.** Use the [six pilot identities](spec.md#pilot-data-and-source-checks) with IDs S01–S03 and W01–W03. Set local time to 19 December 2026 in Madrid unless specified. Start empty unless a prior record is supplied. One manager sees all six, one operator sees S01 and S02, one sees W01 and one subject has no grants. Keep weather and simulation fixtures independent. Freeze version A before applying B. Reset the isolated dataset after each case and retain the evidence outside the reset area.

## P0 · Trust in live generation

| Case | Arrange and exercise | Required result |
| --- | --- | --- |
| C01 · Normal hour | Emit six separate reports at each of 12 ends from 10:05 through 11:00. Hold each at 6 MW. Compare all channels. | 72 unique slots, 36 MW at one end and 36 MWh for the hour. Reject a sum of power across time. |
| C02 · Silence | With no history advance a 10:05 due interval to 10:06:59 and then 10:07:00. Repeat with a prior 4.2 MW at 10:00 and then six measured zeros. | Awaiting before expiry. At expiry unavailable, 0/6, no data, no previous reading and dash timestamp. When history exists show its original time and outdated label. Six zeros produce 0 MW with 6/6. |
| C03 · Receipt race | Accept 10:05 at 10:06:45 and delay warehouse visibility past 10:07. Repeat with receipt exactly at 10:07 and with a stalled progress monitor. Lose an intake instance before its closing record. | No false missing report. D1 proposes Processing with verified receipt or Delayed if uncertain. First receipt due on all channels by 10:07:45. A replacement instance cannot certify the lost epoch. A truly absent report must still satisfy R9. |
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
| C12 · Solar recovery | Start active. Expire weather, then use fresh evidence with expected 6.8 MW and 6.12, 6.2, 6.2 MW actuals. Repeat with an outage, night, a gap and a measured zero. | Pending while stale with last assessment. Exactly 10% does not count. Two qualifying readings clear. Exclusions break streaks. Valid daylight zero counts. |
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
| C25 · Sources | P1. Before authorized live use verify rights and seven local days per site, recording every failed request, required variable and observation age. | Proposed ≥60% of daylight checks current and ≥95% of hourly forecasts usable per site. Report consecutive usable runs, terms, attribution and failures. Requalify before changing site or source. |
| C26 · Cost and retention | P1. Review regional service compatibility and separately priced workloads. Use a virtual clock for expiry and shorter provider restrictions. | Pilot estimate and €5/€8/€10 warnings reported separately from capacity cost. Validate expiry across raw, archives, derived copies and logs. No hidden live calls. |
| C27 · Reproducibility | P0. Repeat the same six-site scenario twice and compare independent inputs and expected decisions. Remove station evidence and inspect fault labels. | Reproducible inputs and results. Simulated power continues, labelled as simulated. Fault truth stays hidden. No synthetic observation enters live assessment. |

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

## Load protocol and evidence

1. Replay the six-site trial with ten viewers, including 60 accepted reports in one minute. Use prior-period corrections to create bursts without adding demo sites. Then isolate 500 synthetic sites and viewers for one hour per path. Send 500 reports within five seconds at a five-minute boundary. Include cold start, synchronized reconnect, late correction and 500 distinct filters or grant sets. Stagger ordinary polling.
2. With one late site compare manager 499/500, assigned operator 9/10, and an unaffected operator with full authorized coverage. Backfill to 500/500 and 10/10. Compare common and distinct scopes on both routes. Increase in steps of 50 viewers within the separately approved trial limit. Record the highest tested passing level, bottleneck and first failure if observed.
3. For each normal valid submission measure first receipt to first retrievable evidence in all three channels and separately to active render. Trace superseded submissions in history. A single R7 result over 60 seconds fails that run. Do not erase cold starts or reclassify misses retrospectively. Report failed and blocked requests separately. Compute nearest-rank p95 per channel and route against 3 seconds for dashboard/MCP and 10 for chat under proposed R45. Track query scans, cache hits, read/write counts, queue depth, retries and cost per hour.

## Exit and reporting

Smoke selection after build approval is C01, C02, C05, C10, C11, C14, C16 and C19. Run affected cases after every fix and all cases before the relevant qualification. Each run records case, inputs, UTC clock, grant scope, release, revision, expected and actual output, status, duration, reviewer, evidence location and issue reference. Preserve failed attempts. Do not overwrite expected data to obtain a pass.

P0 failures block the affected workflow. P1 source and cost evidence is required before live use. Mark unapproved external checks blocked. Any unauthorized disclosure or incorrect business decision requires escalation and re-review of affected requirements. Evidence must distinguish local checks, target-service measurements, independent QA and explicit business acceptance. No test result authorizes spending or release.
