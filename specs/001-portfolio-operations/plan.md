# D1 · Portfolio operations low-level design

**[Stage 4 approved](stage-4.md) · 21 December 2026**
Branch `codex/001-portfolio-lld` · Feature `001-portfolio-operations` · [Requirements](spec.md) · [Approved H3](architecture.md) · [Review checklist](checklists/requirements.md)

The pilot answers three questions. Which solar plant needs investigation? Which wind maintenance windows deserve a closer look? How many MWh are expected tomorrow? All three answers must be reproducible for a given scope, time and revision.

**Decision boundary.** H3 and ADRs 0003–0006 are approved. Within R25–R49, the owner confirmed the R25 pending warning details, the R25, R28 and R29 decisions on outdated weather, missing or late generation, scheduled maintenance, night and low expected output, the R26 capped solar benchmark, factor, minimum expected output and daylight classification and the R27 opening, recovery and ranking rules, and the recovery progress display for both solar detectors. The owner authorized the remaining recommendations by default for D1, with a single review of the completed package. Use [the review guide](review.md) and [decision basis per requirement](traceability.md) to distinguish these defaults from explicit confirmations. The owner [approved Stage 3](security/decision.md) and accepted all ten documented risks for the simulated pilot. The [implementation selection](stage-4.md) leaves later business acceptance separate.

## Owner decisions during D1 review · 19 December 2026

The project owner selected lightweight intake with downstream duplicate resolution and ordering, long-format weather staging with wide analytical views, and a [weather station dimension and versioned bridge](data-model.md#station-assignments). Each active pilot site has one primary station. Automatic fallback is disabled. The owner also accepted [backward-compatible schema evolution](contracts/events.md#schema-evolution) with concurrent versions during migration. The detailed timing, rollout and validation rules remain part of the D1 draft.

The owner agreed to [quarantine invalid records in BigQuery](contracts/events.md#data-quarantine), retain the original input and continue processing valid records. The [D1 validation rules](contracts/events.md#data-quarantine) apply by default.

The project owner confirmed R52 during this review. Use configurable dbt rules for solar underperformance and suspected frozen sensors, with a separate [BigQuery anomaly history](data-model.md#physical-organization-in-bigquery). Keep valid readings in all production metrics. The owner approved three independently configurable [frozen sensor defaults](contracts/decisions.md#anomaly-detection). Require six identical consecutive five-minute readings (30 minutes) and a solar radiation range of at least 200 W/m² over the same window. Resolve the warning on the first eligible reading that differs from the frozen value by default. If more than one reading is required, count consecutive eligible readings that each differ from the original frozen value. The recovery count is independent of the solar underperformance rule. The owner confirmed that readings at zero or rated capacity remain eligible. Report lower confidence in a suspected sensor fault at those two values.

For R26, the owner approved **0.85 as the default performance factor for each solar plant**, with independent overrides. The [site configuration](data-model.md#logical-entities) and [worked examples](test-plan.md#solar-performance-factor) show how D1 preserves historical results when a plant's factor changes.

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

The owner confirmed the [R26 expected power formula](contracts/decisions.md#expected-solar-power) for pilot solar investigations. Apply the plant’s factor to the radiation-based estimate and cap the result at rated power. [C65](test-plan.md#solar-capacity-cap) shows how the cap prevents an unwarranted warning. R36 applies the formula separately to forecast radiation for the next-day outlook.

## Completion for bulk review

The initial D1 draft preceded the new security stage. The following business defaults remain subject to owner review.

- **R25–R29 and R52** · Explain [solar calculations](contracts/reads.md#solar-calculation), apply common eligibility to the two solar rules and preserve cases across [configuration changes](contracts/decisions.md#changes-during-an-investigation).
- **R30–R34** · Select a [complete delivery](contracts/events.md#observation-and-forecast-revisions) with explicit variable gaps. Use the three-hour ground inspection, inclusive limits, margins and [pinned comparisons](contracts/decisions.md#window-evidence-and-refresh).
- **R35–R38** · Freeze at 16:00 Madrid. Separate [later projections](contracts/decisions.md#frozen-and-latest-estimates) from the original, record outages once and score only comparable days.
- **R39–R49** · Apply the repeatable simulator, read-only [role and site scopes](contracts/reads.md#scope-by-role), [refresh and recovery rules](contracts/operations.md#refresh-ownership) and [evidence plan](test-plan.md). R51 governs scale. Live tests and cost remain unproven.

## Stage 4 reconciliation

Apply [the approved controls](security/security-architecture.md) to all three workflows. The [control matrix](test-plan.md#security-coverage) connects each one to the enforcing contract, allowed, denied and failure checks and planned tasks.

- Protect the lightweight [intake](contracts/events.md#authenticated-submission) before publication. Bind each attempt to its verified producer and policy. Keep deduplication and ordering downstream.
- Distinguish a [suspicious observation](contracts/decisions.md#weather-integrity) from [withdrawn evidence](contracts/decisions.md#withdrawn-evidence). Preserve generation, known wind breaches and original forecasts. Suspend only dependent comparisons.
- Check current [access](contracts/reads.md#administration-and-delegated-reads) and [input integrity](contracts/operations.md#integrity-and-publication) even on unchanged, pinned or cached results. Rehearse isolated recovery with current grants, retention and review.
- T040–T045 add tests and delivery work for [setting releases](contracts/operations.md#reviewed-settings), [credential rotation](contracts/operations.md#identity-and-evidence) and [software provenance](contracts/operations.md#build-and-release-evidence). Include shared prerequisites when selecting work.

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

D1 uses Python 3.12 services on Cloud Run, SQL models on BigQuery, dbt with its BigQuery adapter, locally compiled MetricFlow definitions, a browser dashboard and read-only chat/MCP adapters. Use pytest, dbt unit and data tests, browser checks and isolated load fixtures after approval. Runtime versions beyond Python require a compatible pinned set and proof of generated query behavior. The [research record](research.md) describes the checks.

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

These are target implementation locations. Follow the [selected work and progress](tasks.md) and retain the [first development evidence](security/stage-5.md).

| Location | Responsibility |
| --- | --- |
| `config/`, `simulator/`, `collectors/` | Pilot identities, clocks, scenario inputs, source adapters |
| `services/intake/`, `services/summary/`, `services/read/`, `services/evidence/` | Separate write, publication, read and evidence permissions |
| [`terraform/`](../../terraform/README.md) | Owner-selected infrastructure as code for Stage 5. The first increment defines the delivery path and replay isolation. |
| `analytics/` | dbt sources, staging, intermediate models, marts, semantic definitions and data tests |
| `clients/` | Dashboard, chat and MCP adapters |
| `tests/`, `ops/` | Independent fixtures, security and performance evidence, recovery procedures |

1. Qualify tooling and receipt semantics with isolated fixtures. Establish shared actuals, permissions and revision consistency first.
2. Demonstrate the first complete user journey with solar investigation. Wind and next-day projection then use the same validated base. All three are required for the pilot.
3. Compare direct and cached paths for a six-site pilot and separately for 500 synthetic sites with at least 500 active viewers. Cost, service access and real vendor tests require separate authorization.
4. Preserve rerunnable evidence, failures and limitations for Stage 6 independent security assurance. Require explicit human acceptance before Stage 7 independent QA and again before Stage 8 business validation. Release remains separate.

## Review and evidence still needed

Use the [three examples and risks](review.md) together. Changes to outcomes reopen the relevant requirement and examples. Verify receipt order, proof of absence, SQL compatibility, delivery timing, detection quality, regional cost and provider rights with evidence during the appropriate authorized work. Preserve prior evidence when a finding reopens a decision.

## Constitution check

| Principle | Before planning | After design review by author |
| --- | --- | --- |
| Decisions and examples | US1–US3 identified | Independent examples and exception paths mapped in the test plan |
| Sources, time and freshness | Generation is simulated, stations and forecast runs are distinct | Event clocks, as-of selection, Madrid boundaries and expiry are defined |
| Stage control | [Owner approved H3](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523) | [D1 and test plan approved for selected work](stage-4.md) |
| Security | The eight-stage protocol arrived during D1 | [Stage 3 accepted](security/decision.md). [All ten controls](test-plan.md#security-coverage) are mapped. Independent assurance remains open. |
| Privacy and evidence | Private review with no credentials or provider collection | Scoped reads, provenance, source qualification and retained failures specified |
| Governance | GCP direction and R50–R52 confirmed | No change to principles. Only the first implementation scope is authorized. No spend, deployment or release |

The [security checklist](checklists/security.md) records the owner decision. This review assesses design coverage only. Stage 6 requires independent evidence and renewed risk acceptance.
