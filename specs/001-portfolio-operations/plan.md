# D1 · Portfolio operations low-level design

**Draft for owner review · 20 December 2026**
Branch `codex/001-portfolio-lld` · Feature `001-portfolio-operations` · [Requirements](spec.md) · [Approved H3](architecture.md) · [Review checklist](checklists/requirements.md)

The pilot answers three questions. Which solar plant needs investigation? Which wind maintenance windows deserve a closer look? How many MWh are expected tomorrow? All three answers must be reproducible for a given scope, time and revision.

**Decision boundary.** H3 and ADRs 0003–0006 are approved. Within R25–R49, the owner confirmed the R25 pending warning details, the R25, R28 and R29 decisions on outdated weather, missing or late generation, scheduled maintenance, night and low expected output, the R26 capped solar benchmark, factor, minimum expected output and daylight classification and the R27 opening, recovery and ranking rules, and the recovery progress display for both solar detectors. The remaining settings are proposals. D1 uses them for worked cases and marks the assumptions below. Neither approval of H3 nor inclusion in a test grants permission to implement. Review the affected business rules, contracts, test plan and task selection first.

## Owner decisions during D1 review · 19 December 2026

The project owner selected lightweight intake with downstream duplicate resolution and ordering, long-format weather staging with wide analytical views, and a [weather station dimension and versioned bridge](data-model.md#station-assignments). Each active pilot site has one primary station. Automatic fallback is disabled. The owner also accepted [backward-compatible schema evolution](contracts/events.md#schema-evolution) with concurrent versions during migration. The detailed timing, rollout and validation rules remain part of the D1 draft.

The owner agreed to [quarantine invalid records in BigQuery](contracts/events.md#data-quarantine), retain the original input and continue processing valid records. Individual validation rules remain under review.

The project owner confirmed R52 during this review. Use configurable dbt rules for solar underperformance and suspected frozen sensors, with a separate [BigQuery anomaly history](data-model.md#physical-organization-in-bigquery). Keep valid readings in all production metrics. The owner approved three independently configurable [frozen sensor defaults](contracts/decisions.md#anomaly-detection). Require six identical consecutive five-minute readings (30 minutes) and a solar radiation range of at least 200 W/m² over the same window. Resolve the warning on the first eligible reading that differs from the frozen value by default. If more than one reading is required, count consecutive eligible readings that each differ from the original frozen value. The recovery count is independent of the solar underperformance rule. The owner confirmed that readings at zero or rated capacity remain eligible. Report lower confidence in a suspected sensor fault at those two values.

For R26, the owner approved **0.85 as the default performance factor for each solar plant**, with independent overrides. The [site configuration](data-model.md#logical-entities) and [worked examples](test-plan.md#solar-performance-factor) show how D1 proposes to preserve historical results when a plant's factor changes.

The owner approved five independently configurable [solar detection and recovery settings](contracts/decisions.md#solar-detection-settings). Expected power must reach 10% of rated capacity and actual output must fall at least 20% below expected for three consecutive five-minute intervals. Clear the warning after two consecutive eligible readings with a shortfall strictly below 10% of expected output. At five minutes per reading, opening covers 15 minutes and recovery covers 10 minutes.

## Owner decisions during D1 review · 20 December 2026

For solar underperformance, the owner confirmed that an outdated radiation observation moves an open warning to **Pending reassessment**. Reset recovery, preserve generation and resume automatically with eligible current observations. [C49](test-plan.md#solar-warning-recovery) checks expiry during recovery.

The owner confirmed that a missing generation report at the two-minute deadline makes the interval **Unavailable**. Keep the existing warning **Pending reassessment** and reset recovery. A valid late report restores that interval and triggers reassessment of the affected warning sequence. [C50](test-plan.md#solar-warning-recovery) distinguishes the original live display from the revised history.

The owner confirmed the [scheduled maintenance rule](contracts/decisions.md#scheduled-maintenance) for both solar detectors. Continue recording generation, suspend new warnings, keep existing warnings pending and reset detection and recovery counts. Resume automatically when maintenance ends. The owner also confirmed that any overlap excludes the whole five-minute interval from both detection and recovery. A shared endpoint alone leaves the interval eligible. [C51–C53](test-plan.md#scheduled-maintenance) cover opening, recovery and the exact boundaries.

The owner confirmed the [night and low light rule](contracts/decisions.md#night-and-low-light) for both solar detectors. Preserve valid generation, keep open cases pending and reset opening and recovery counts. Resume automatically in daylight when expected power reaches the configurable minimum and other checks pass. [C54 and C55](test-plan.md#night-and-low-light) cover overnight zeros, resumption and a daytime dip. The owner confirmed using the sun’s elevation at the site at the midpoint of the five-minute interval, including at sunrise and sunset. [C56](test-plan.md#night-and-low-light) covers both crossings and late delivery.

The owner confirmed the [ranking of active underperformance warnings](contracts/decisions.md#solar-warning-ranking). Compare current percentage shortfall first, then duration, then stable site ID. [C57](test-plan.md#solar-warning-ranking) checks the three pilot plants, both tie-breaks and the order visible to a restricted operator.

The owner confirmed [three investigation groups](contracts/decisions.md#solar-investigation-groups) in order. Show active underperformance first, then sites whose only active warning is a suspected frozen sensor, then sites with only pending warnings. A site with both active warnings appears once in the first group with both reasons. [C58–C60](test-plan.md#solar-investigation-groups) cover changes of group, confidence, duration and time pending.

The owner confirmed the [details for each pending warning](contracts/reads.md#pending-warning-details). Show why the warning is waiting, when it became pending, the last valid assessment with its historical shortfall where applicable, and what will trigger reassessment. [C61 and C62](test-plan.md#pending-warning-details) distinguish the previous assessment from live generation and cover two warnings on the same plant.

The owner confirmed [recovery progress](contracts/reads.md#recovery-progress) for both solar detectors. Show each warning’s latest evidence, consecutive qualifying readings against its configured count, recovery condition and next scheduled assessment. [C63 and C64](test-plan.md#recovery-progress) cover delayed evidence, interruptions and independent settings.

The owner confirmed the [R26 expected power formula](contracts/decisions.md#expected-solar-power) for pilot solar investigations. Apply the plant’s factor to the radiation-based estimate and cap the result at rated power. [C65](test-plan.md#solar-capacity-cap) shows how the cap prevents an unwarranted warning. Using forecast radiation for the next-day outlook remains a separate R36 proposal.

## Review map

| Review | Document | Main evidence |
| --- | --- | --- |
| Technical choices | [Research](research.md) | Alternatives, dependencies and qualification work |
| Intake | [Events](contracts/events.md) | Identity, source clocks, retries and conflict resolution |
| Warehouse | [Data model](data-model.md) | Keys, fields, grains, models and metrics |
| Operator decisions | [Decision rules](contracts/decisions.md) | Warning transitions, uninterrupted windows and frozen forecasts |
| Interfaces | [Read contract](contracts/reads.md) | Requests, responses, time boundaries and access |
| Live serving | [Refresh and operations](contracts/operations.md) | Publication races, failures, monitoring, recovery and cost |
| Review and handoff | [Walkthrough](quickstart.md) · [Test plan](test-plan.md) · [Traceability](traceability.md) · [Tasks](tasks.md) | Independent examples, evidence and work order |

## Technical context and boundaries

D1 proposes Python 3.12 services on Cloud Run, SQL models on BigQuery, dbt with its BigQuery adapter, locally compiled MetricFlow definitions, a browser dashboard and read-only chat/MCP adapters. Use pytest, dbt unit and data tests, browser checks and isolated load fixtures after approval. Runtime versions beyond Python require a compatible pinned set and proof of generated query behavior. The [research record](research.md) describes the checks.

| Responsibility | Input and output | Failure boundary |
| --- | --- | --- |
| Simulate and collect | UTC schedules drive six virtual senders, one shared station collector and forecast collection. Persist scheduled inputs and source references for repeatable retries. | A weather outage leaves simulated production visible. Synthetic weather cannot become observed evidence. |
| Accept and distribute | Authenticated intake adds receipt evidence. Pub/Sub independently delivers raw inputs to BigQuery, replay data to Cloud Storage and change signals to the H3 builder. | Confirm acceptance after publish. Track outstanding deliveries and distinguish source silence from a delayed pipeline. |
| Compute | dbt validates, deduplicates, creates expected slots and evaluates decisions. MetricFlow performs scoped aggregation. Scheduled builds maintain historical snapshots and reconcile late changes. | Current views expose corrections without waiting for a full rebuild. Retain the original and revised evidence. |
| Serve | One verified user scope drives a direct query or a matching Firestore revision. Return typed values and decision evidence together. | Refuse unknown access. Reevaluate time-based status even when no events arrive. A stale answer carries an explicit warning. |
| Audit | A separate restricted writer records the decision, input references, model release, access scope reference and observation time. | Flag evidence loss. Never claim that a missing original can be reconstructed from newer inputs. |

## Worked correction across boundaries

At 10:05 a site sends 4.2 MW (submission A), then corrects it to 3.9 MW (B). A retries after B. Intake preserves the receipt evidence of each distinct submission. The selected interval remains B. Its single contribution falls from 0.350 to 0.325 MWh, so complete hour and day totals each fall by 0.025 MWh. Counts are unchanged. Reevaluate any dependent solar warning sequence and score for that day. A frozen forecast and current power at 12:05 remain unchanged. The builder publishes one consistent revision for affected views. A slower build containing only A cannot supersede it. The direct and cached paths must agree for each revision.

## Project structure and delivery sequence

These are proposed implementation locations. Only documentation exists in this change.

| Location | Responsibility |
| --- | --- |
| `config/`, `simulator/`, `collectors/` | Pilot identities, clocks, scenario inputs, source adapters |
| `services/intake/`, `services/summary/`, `services/read/`, `services/evidence/` | Separate write, publication, read and evidence permissions |
| `analytics/` | dbt sources, staging, intermediate models, marts, semantic definitions and data tests |
| `clients/` | Dashboard, chat and MCP adapters |
| `tests/`, `ops/` | Independent fixtures, security and performance evidence, recovery procedures |

1. Qualify tooling and receipt semantics with isolated fixtures. Establish shared actuals, permissions and revision consistency first.
2. Demonstrate the first complete user journey with solar investigation. Wind and next-day projection then use the same validated base. All three are required for the pilot.
3. Compare direct and cached paths for a six-site pilot and separately for 500 synthetic sites with at least 500 active viewers. Cost, service access and real vendor tests require separate authorization.
4. Preserve rerunnable evidence, failures and limitations for independent QA and business validation. Release remains separate.

## Choices requiring owner review

- Adopt, amend or defer the B1 settings for each workflow before authorizing its tasks. In particular the proposed thresholds, exclusions, forecast cutoff, coverage and score definitions determine which actions users see.
- Review the frozen sensor scope and remaining weather conditions in [C36–C42](test-plan.md#anomaly-detection). Check for false alarms when output is legitimately constant.
- D1 proposes that a confirmed receipt awaiting publication appears as **Processing**. If intake status cannot be established at the two-minute boundary, signal a service delay. R9 still applies when a report is genuinely absent.
- D1 proposes that a shortfall in eligible coverage yields a partial forecast and that accuracy uses only complete comparable days. The synthetic wind curve, outage handling and missing-evidence rules are explicit in [decision rules](contracts/decisions.md).
- Resolve ordering ambiguity, generated metric SQL, deadline headroom, regional cost and provider rights with evidence. A failed assumption reopens the relevant decision.

## Constitution check

| Principle | Before planning | After design review by author |
| --- | --- | --- |
| Decisions and examples | US1–US3 identified | Independent examples and exception paths mapped in the test plan |
| Sources, time and freshness | Generation is simulated, stations and forecast runs are distinct | Event clocks, as-of selection, Madrid boundaries and expiry are defined |
| Stage control | [Owner approved H3](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523) | D1 and tests await human review. All tasks remain unchecked |
| Privacy and evidence | Private review with no credentials or provider collection | Scoped reads, provenance, source qualification and retained failures specified |
| Governance | GCP direction and R50–R52 confirmed | No change to principles. No implementation, spend, deployment or release authorization |

No constitutional exception is requested. This check assesses design coverage only.
