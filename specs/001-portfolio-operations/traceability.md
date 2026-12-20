# D1 · Requirement coverage

[Specification](spec.md) · [Test cases](test-plan.md) · [Work items](tasks.md) · [Architecture](architecture.md)

Follow a row from the requirement to its principal design section, one or more independent checks and the work that would deliver it. These are planned links. Nothing in this matrix records a product test as passed.

| ID | Owner status | Design concern | Test cases | Tasks |
| --- | --- | --- | --- | --- |
| R1 | Confirmed | [Six pilot sites](data-model.md) | C01, C27 | T002, T003, T008 |
| R2 | Confirmed | [Public weather and simulated output](contracts/events.md) | C10, C25, C27, C28, C29, C30 | T003, T005, T008, T009, T011, T012, T038 |
| R3 | Confirmed | [Five-minute cadence](contracts/events.md) | C01, C08, C53, C56, C63 | T004, T008, T012 |
| R4 | Confirmed | [Solar investigation groups](contracts/decisions.md#solar-investigation-groups) | C11, C12, C13, C36, C38, C41, C57, C58, C59, C60, C61, C62, C63, C64, C65 | T019, T020, T021, T022, T023 |
| R5 | Confirmed | [Wind comparison](contracts/decisions.md) | C14, C15 | T024, T025, T026, T027, T028 |
| R6 | Confirmed | [Next-day outlook](contracts/decisions.md) | C16, C17, C18 | T029, T030, T031, T032, T033, T034 |
| R7 | Confirmed | [First receipt to availability](contracts/operations.md) | C03, C23 | T007, T010, T017, T018, T036 |
| R8 | Confirmed | [Last known and missing](contracts/reads.md) | C02, C03, C50, C51, C62 | T004, T016, T018 |
| R9 | Confirmed | [Two-minute deadline](contracts/events.md) | C02, C03, C50, C51, C62 | T007, T010, T012, T018 |
| R10 | Confirmed | [Late recovery](contracts/events.md) | C04, C08, C34, C50, C51, C53, C56 | T007, T011, T012, T017 |
| R11 | Confirmed | [Duplicate identity](contracts/events.md) | C05, C06, C32, C42, C45, C47, C50, C51, C52, C53, C55, C57, C58, C61, C63 | T004, T007, T011 |
| R12 | Confirmed | [Revised figure](contracts/events.md) | C05, C06 | T007, T011, T012 |
| R13 | Confirmed | [Measurement instant](contracts/events.md) | C04, C08, C50, C51, C53, C56 | T007, T011, T012 |
| R14 | Confirmed | [Receipt ordering and audit](contracts/events.md) | C05, C06, C32, C34, C35 | T004, T007, T010, T011, T015 |
| R15 | Confirmed | [Partial power and site coverage](data-model.md) | C04, C19, C23, C34 | T012, T013, T016 |
| R16 | Confirmed | [Silence versus actual zero](contracts/reads.md) | C02, C09, C35, C41, C54 | T012, T016, T018 |
| R17 | Confirmed | [First interval without history](contracts/reads.md) | C02 | T012, T016 |
| R18 | Confirmed | [Average MW to MWh](data-model.md) | C01, C05, C07, C31, C32, C41, C51, C53, C54, C55, C58, C65 | T004, T011, T012, T013 |
| R19 | Confirmed | [Site hour with gaps](data-model.md) | C07 | T012, T013 |
| R20 | Confirmed | [Madrid day and clock changes](data-model.md) | C08, C15, C17 | T012, T026, T031 |
| R21 | Confirmed | [Daily energy and backfill](data-model.md) | C07, C08 | T012, T013, T017 |
| R22 | Confirmed | [Observation age](contracts/decisions.md) | C10, C22, C30, C49, C61, C63 | T005, T009, T011, T012, T018, T021 |
| R23 | Confirmed | [Weather cost and rights](research.md) | C25, C26 | T003, T038 |
| R24 | Confirmed | [Pause new solar warnings](contracts/decisions.md) | C10, C12, C29, C30, C37, C39, C49, C61, C63 | T005, T011, T012, T018, T021, T022 |
| R25 | Weather expiry, missing generation, maintenance, night, low expected output, pending order and display fields confirmed | [Pending reassessment](contracts/decisions.md#solar-detection-settings) and [display fields](contracts/reads.md#pending-warning-details) | C10, C12, C22, C49, C50, C51, C52, C53, C55, C58, C60, C61, C62, C63 | T017, T018, T019, T020, T021, T022, T023 |
| R26 | Capped formula, factor, shared minimum and midpoint daylight rule confirmed, input display proposed | [Expected power](contracts/decisions.md#expected-solar-power), [minimum](contracts/decisions.md#solar-detection-settings) and [daylight](contracts/decisions.md#night-and-low-light) | C11, C43, C44, C45, C46, C54, C55, C56, C65 | T003, T017, T019, T021, T022, T023 |
| R27 | Opening, recovery, progress display and active warning ranking confirmed | [Open and clear](contracts/decisions.md#solar-detection-settings), [rank](contracts/decisions.md#solar-warning-ranking) and [show recovery](contracts/reads.md#recovery-progress) | C11, C12, C38, C41, C42, C43, C45, C46, C47, C48, C49, C50, C51, C52, C53, C54, C55, C57, C58, C60, C61, C62, C63, C64, C65 | T019, T021, T022, T023 |
| R28 | Weather expiry, missing generation, maintenance, night and low expected output confirmed, other exceptions proposed | [Interruptions](contracts/decisions.md#solar-detection-settings), [maintenance](contracts/decisions.md#scheduled-maintenance) and [low light](contracts/decisions.md#night-and-low-light) | C12, C13, C27, C37, C41, C49, C50, C51, C52, C53, C54, C55, C56, C61, C62, C63 | T008, T017, T018, T019, T021, T023 |
| R29 | Late generation reassessment confirmed, other history details proposed | [Revised warning history](contracts/decisions.md) | C13, C28, C44, C50 | T005, T011, T012, T015, T017, T021, T023 |
| R30 | Proposed | [Fictional inspection](contracts/decisions.md) | C14, C15 | T024, T026, T027 |
| R31 | Proposed | [Inclusive limits](contracts/decisions.md) | C14 | T024, T026 |
| R32 | Proposed | [Comparison history](contracts/decisions.md) | C14, C15 | T025, T027, T028 |
| R33 | Proposed | [Source suitability](research.md) | C25, C27, C28, C29 | T003, T005, T009, T011, T012, T038 |
| R34 | Proposed | [Forecast age](contracts/decisions.md) | C15, C16 | T005, T009, T026, T031 |
| R35 | Proposed | [Frozen 16:00 estimate](contracts/decisions.md) | C16, C17, C44 | T029, T031, T034 |
| R36 | Proposed | [Projection and sensitivities](contracts/decisions.md) | C17, C44 | T003, T029, T031, T032 |
| R37 | Proposed | [Partial forecast](contracts/decisions.md) | C17 | T030, T031, T032, T033 |
| R38 | Proposed | [Accuracy and persistence](contracts/decisions.md) | C18 | T029, T032, T034 |
| R39 | Proposed | [Repeatable simulation](contracts/events.md) | C27 | T002, T004, T008 |
| R40 | Proposed | [Accessible dashboard](contracts/reads.md) | C20, C22 | T016, T018, T022, T027, T033, T035 |
| R41 | Proposed | [Read-only chat and MCP](contracts/reads.md) | C19, C20 | T006, T016, T035 |
| R42 | Proposed | [Site isolation](contracts/reads.md) | C19, C21, C23, C38, C57, C60, C61, C62 | T006, T014, T016, T017, T035 |
| R43 | Proposed | [Invalid values and gaps](contracts/events.md#data-quarantine) | C02, C07, C08, C09, C33, C34, C35 | T004, T007, T011, T012 |
| R44 | Proposed | [One meaning across channels](contracts/reads.md) | C20, C21, C22, C38, C41, C42, C43, C47, C48, C49, C50, C51, C52, C53, C54, C55, C56, C57, C58, C59, C60, C61, C62, C63, C64, C65 | T013, T015, T016, T017, T018, T035 |
| R45 | Proposed | [Pilot load and response speed](contracts/operations.md) | C23 | T018, T036 |
| R46 | Proposed | [Recovery and availability](contracts/operations.md) | C21, C24, C33, C34 | T004, T007, T010, T011, T017, T037 |
| R47 | Proposed | [Retention and minimization](contracts/operations.md) | C20, C26 | T015, T037, T038 |
| R48 | Proposed | [Pilot cost and release](contracts/operations.md) | C26 | T036, T038, T039 |
| R49 | Proposed | [Independent evidence](plan.md) | C11, C14, C16, C20, C23, C24, C27 | T002, T023, T028, T034, T039 |
| R50 | Confirmed | [dbt and MetricFlow](data-model.md) | C01, C05, C20, C31, C32, C34, C35, C40 | T001, T004, T011, T012, T013, T021, T032 |
| R51 | Confirmed | [Scoped coverage at scale](contracts/operations.md) | C19, C21, C23 | T003, T014, T017, T018, T036 |
| R52 | Confirmed | [Anomaly rules and history](contracts/decisions.md#anomaly-detection), [grouping](contracts/decisions.md#solar-investigation-groups) and [recovery progress](contracts/reads.md#recovery-progress) | C11, C12, C13, C35, C36, C37, C38, C39, C40, C41, C42, C45, C46, C47, C48, C51, C52, C53, C54, C55, C56, C58, C59, C60, C62, C64 | T008, T011, T012, T015, T017, T019, T020, T021, T022, T023 |

## Decision coverage

| Accepted decision | Primary risks | Evidence |
| --- | --- | --- |
| ADR-0003 | Inconsistent or overbroad answers | C19–C20, T014–T016, T035 |
| ADR-0004 | Receipt ambiguity and independent export loss | C03–C06, C24, T007, T010, T037 |
| ADR-0005 | Unit, calendar or grain drift | C01, C05, C07–C08, C18, T011–T013, T032 |
| ADR-0006 | Obsolete or unscoped summaries, deadline misses | C19, C21–C24, T017–T018, T036–T037 |

## Contract handoff

The [field dictionary](data-model.md) is authoritative for constraints. [Tasks](tasks.md) cite each field at its implementing task. Site configuration maps to T003, receipts to T007, generation and outages to T008, observations and forecasts to T009, station dimension, versioned assignments and quarantine to T011, slots and aligned weather to T012, grants to T014, evidence to T015, summaries to T017, warnings, detector settings and anomaly history to T021, windows to T026 and outlooks to T031.
