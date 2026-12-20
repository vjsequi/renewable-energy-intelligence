# Portfolio requirements review

[Specification](../spec.md) · H3 approved · [D1 ready for bulk review](../review.md)

## Confirmed scope

- [x] Identify the three users and the decisions they face.
- [x] Agree on public weather data, fictional assets and simulated generation.
- [x] Define the portfolio location, size and reporting cadence.
- [x] R7 · Agree on the 60-second limit from receipt to availability across the dashboard, chatbot and MCP server under normal operating conditions.
- [x] R8 · Show “Unavailable” for a missing site report and clearly mark the last known value and timestamp as outdated.
- [x] R9 · Allow two minutes after scheduled arrival before marking a report as missing.
- [x] R10 · Restore late readings to their original intervals, recalculate affected metrics and retain a record of late arrivals.
- [x] R11 · Count identical readings once per site and interval and record duplicates for monitoring.
- [x] R12 · Use the latest figure when a site corrects a reading for the same interval.
- [x] R13 · Place each reading in its five-minute interval using the measurement timestamp, regardless of arrival order or delay.
- [x] R14 · Use the last value received for conflicting readings with the same site and measurement timestamp. Keep the previous value for audit.
- [x] R15 · Sum the available readings for a partial interval, show “Partial” and site coverage, and name the missing sites.
- [x] R16 · Show “Unavailable” and “No data” at 0 of 6 sites and mark the last known total with its timestamp as outdated.
- [x] R17 · Show “No previous reading” and “—” for the last known value and timestamp when no history exists.
- [x] R18 · Report average power in MW over the preceding five minutes and calculate interval energy in MWh.
- [x] R19 · Sum available interval energy for incomplete hours, label partial totals with coverage and recalculate when missing readings arrive.
- [x] R20 · Use Europe/Madrid local midnight boundaries for daily totals and next-day forecasts. Account for skipped and repeated hours.
- [x] R21 · Sum available daily energy across all sites, show coverage for the local day and recalculate partial totals when readings arrive.
- [x] R22 · Keep weather observations visible with their timestamp and label them “Outdated” after 15 minutes.
- [x] R23 · Prioritize free weather APIs and limit consideration of paid options to very low costs.
- [x] R24 · Keep generation visible and pause new weather-based solar warnings until current observations return.

## Discovery questions carried forward

Unchecked items preserve the original discovery and acceptance record. The owner directed use of the [D1 defaults](../review.md) for a single bulk review. The [decision basis](../traceability.md) records which outcomes were explicitly confirmed. The [H3 decision](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523) covers the architecture. The [Stage 3 decision](../security/decision.md) covers the simulated pilot. Stage 4 acceptance remains separate.

- [x] R25 and R28 · On 20 December 2026 the owner confirmed keeping the warning pending, resetting recovery, showing generation and automatically resuming when current observations return.
- [x] R8–R10, R25, R28 and R29 · On 20 December 2026 the owner confirmed that missing generation at the two-minute deadline leaves the warning pending and resets recovery. A valid late reading triggers reassessment of the original slot and subsequent affected history.
- [ ] Review [forecast freshness](../contracts/events.md#observation-and-forecast-revisions) including the six-hour limit and first retrieval fallback.
- [ ] Verify provider coverage, publication delay, permitted use, attribution and costs across the six sites.
- [x] R25, R28 and R52 · On 20 December 2026 the owner confirmed that [scheduled maintenance](../contracts/decisions.md#scheduled-maintenance) preserves generation, pauses new warnings for both solar rules, keeps existing warnings pending, resets detection and recovery counts and ends with automatic resumption.
- [x] R18, R28 and R52 · On 20 December 2026 the owner confirmed that any overlap with scheduled maintenance excludes the whole five-minute reading from detection and recovery for both rules. Retain all valid generation. A shared endpoint alone does not count as overlap. See [C53](../test-plan.md#scheduled-maintenance).
- [x] R25, R26, R28 and R52 · On 20 December 2026 the owner confirmed that [night or expected output below the minimum](../contracts/decisions.md#night-and-low-light) pauses both solar detectors. Keep valid generation and pending cases, reset opening and recovery counts and resume automatically once eligible. The minimum includes equality.
- [x] R26, R28 and R52 · On 20 December 2026 the owner confirmed using solar elevation at the site at the midpoint of each five-minute measurement interval for both detectors, including at sunrise and sunset. See [C56](../test-plan.md#night-and-low-light).
- [x] R4 and R27 · On 20 December 2026 the owner confirmed ranking active underperformance warnings by largest current percentage shortfall, then longest duration, then stable site ID. See [C57](../test-plan.md#solar-warning-ranking).
- [x] R4, R25, R27 and R52 · On 20 December 2026 the owner confirmed [one entry per affected solar site](../contracts/decisions.md#solar-investigation-groups). Show active underperformance first, including both reasons when both are active. Next show suspected frozen sensors by confidence then duration. Show sites awaiting reassessment last, longest pending first.
- [x] R25 · On 20 December 2026 the owner confirmed the [pending warning details](../contracts/reads.md#pending-warning-details). Show plant, warning type, status, reason, last valid assessment time, last recorded shortfall where applicable, pending start and next automatic action.
- [x] R25, R27 and R52 · On 20 December 2026 the owner confirmed [recovery progress](../contracts/reads.md#recovery-progress) for both warning types. Show the warning, its latest evidence, qualifying readings out of the configured count, recovery condition and next scheduled assessment.
- [ ] Confirm remaining solar eligibility conditions.
- [ ] Confirm wind task, duration, constraints and forecast revisions.
- [ ] Review the [cutoff, coverage and accuracy defaults](../contracts/decisions.md#frozen-and-latest-estimates).
- [ ] Agree on role visibility, interfaces and operating limits.
- [ ] Validate normal and exceptional examples for each decision.
- [ ] Record explicit business acceptance of the remaining R25–R49 settings and reviewed examples.

## Later decisions

- [x] R50 · Owner confirmed dbt and MetricFlow in [issue #1](https://github.com/vjsequi/renewable-energy-intelligence/issues/1).
- [x] R51 · Owner confirmed six pilot sites, design for 500 sites and at least 500 concurrent viewers. Coverage follows active assignments.
- [x] The owner approved [H3 and ADRs 0003–0006](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523) for detailed design on 19 December 2026.
- [x] R26 · Owner confirmed a default solar performance factor of 0.85, configurable separately for each plant. The owner also confirmed the [expected solar power formula](../contracts/decisions.md#expected-solar-power) on 20 December 2026. Cap the result at rated power before computing shortfall. See [C65](../test-plan.md#solar-capacity-cap).
- [ ] R26 · Review the [expandable calculation](../contracts/reads.md#solar-calculation) and matching chat and MCP evidence.
- [x] R26–R27 · Owner confirmed the configurable 10% minimum expected share of capacity, 20% shortfall and three consecutive readings. Both percentage comparisons include equality.
- [x] R27 · Owner confirmed a shortfall strictly below 10% for two consecutive eligible readings to clear a solar warning. Both recovery settings are independently configurable.
- [x] R52 · During D1 review the owner selected a separate BigQuery anomaly history table and configurable dbt rules for solar underperformance and frozen sensors. Valid readings still count.
- [x] R52 · Owner confirmed two independently configurable [frozen sensor opening thresholds](../contracts/decisions.md#anomaly-detection). Require six identical consecutive five-minute readings (30 minutes) and a solar radiation range of at least 200 W/m² in that window.
- [x] R52 · Retain detection at zero and rated capacity with lower confidence in the suspected sensor fault. Assess underperformance independently.
- [x] R52 · Resolve a frozen sensor warning on the first eligible reading that differs from the frozen value by default. Keep the required recovery count independently configurable.
- [x] R52 · For a higher recovery count, require consecutive eligible slots that differ from the original frozen value. Count retries only once per slot.
- [ ] Review eligible sensors and remaining weather conditions.
- [ ] Owner accepts [D1](../plan.md), [test plan](../test-plan.md) and selected [tasks](../tasks.md) before implementation.

A recorded decision does not establish operational performance. Preserve failed trials and repeat the agreed checks independently.
