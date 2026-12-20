# D1 · Requirement coverage

[Specification](spec.md) · [Test cases](test-plan.md) · [Work items](tasks.md) · [Architecture](architecture.md)

Follow a row from the requirement to its principal design section, one or more independent checks and the work that would deliver it. These are planned links. Nothing in this matrix records a product test as passed. **D1 default** means the owner authorized the recommendation for [bulk design review](review.md). Explicit confirmations remain distinct. The R25–R49 business record and stage gates are separate.

| ID | Decision basis | Design concern | Test cases | Tasks |
| --- | --- | --- | --- | --- |
| R1 | Confirmed | [Six pilot sites](data-model.md) | C01, C27 | T002, T003, T004, T007, T008, T041, T044 |
| R2 | Confirmed | [Public weather and simulated output](contracts/events.md) | C10, C25, C27, C28, C29, C30, C75, C78, C81 | T003, T005, T008, T009, T011, T012, T015, T017, T037, T038 |
| R3 | Confirmed | [Five-minute cadence](contracts/events.md) | C01, C08, C53, C56, C63 | T004, T007, T008, T012, T041, T044 |
| R4 | Confirmed | [Solar investigation groups](contracts/decisions.md#solar-investigation-groups) | C11, C12, C13, C36, C38, C41, C57, C58, C59, C60, C61, C62, C63, C64, C65, C66, C67, C81 | T005, T011, T019, T020, T021, T022, T023 |
| R5 | Confirmed | [Wind comparison](contracts/decisions.md) | C14, C15, C68, C69, C70 | T024, T025, T026, T027, T028 |
| R6 | Confirmed | [Next-day outlook](contracts/decisions.md) | C16, C17, C18, C68, C71, C72, C73, C74, C82 | T015, T017, T029, T030, T031, T032, T033, T034 |
| R7 | Confirmed | [First receipt to availability](contracts/operations.md) | C03, C23, C76, C80 | T006, T007, T010, T017, T018, T035, T036 |
| R8 | Confirmed | [Last known and missing](contracts/reads.md) | C02, C03, C50, C51, C62, C76 | T004, T006, T016, T018, T035 |
| R9 | Confirmed | [Two-minute deadline](contracts/events.md) | C02, C03, C50, C51, C62, C76 | T006, T007, T010, T012, T018, T035 |
| R10 | Confirmed | [Late recovery](contracts/events.md) | C04, C08, C34, C50, C51, C53, C56, C73, C76 | T007, T011, T012, T017, T032, T034 |
| R11 | Confirmed | [Duplicate identity](contracts/events.md) | C05, C06, C32, C42, C45, C47, C50, C51, C52, C53, C55, C57, C58, C61, C63 | T004, T007, T011, T041, T044 |
| R12 | Confirmed | [Revised figure](contracts/events.md) | C05, C06 | T004, T007, T011, T012, T041, T044 |
| R13 | Confirmed | [Measurement instant](contracts/events.md) | C04, C08, C50, C51, C53, C56 | T004, T007, T011, T012, T041, T044 |
| R14 | Confirmed | [Receipt ordering and audit](contracts/events.md) | C05, C06, C32, C34, C35 | T004, T007, T010, T011, T015, T041, T044 |
| R15 | Confirmed | [Partial power and site coverage](data-model.md) | C04, C19, C23, C34, C76 | T012, T013, T016, T035 |
| R16 | Confirmed | [Silence versus actual zero](contracts/reads.md) | C02, C09, C35, C41, C54 | T012, T016, T018 |
| R17 | Confirmed | [First interval without history](contracts/reads.md) | C02 | T012, T016 |
| R18 | Confirmed | [Average MW to MWh](data-model.md) | C01, C05, C07, C31, C32, C41, C51, C53, C54, C55, C58, C65 | T004, T011, T012, T013 |
| R19 | Confirmed | [Site hour with gaps](data-model.md) | C07 | T012, T013 |
| R20 | Confirmed | [Madrid day and clock changes](data-model.md) | C08, C15, C17, C70, C73, C82 | T012, T024, T026, T029, T031, T032 |
| R21 | Confirmed | [Daily energy and backfill](data-model.md) | C07, C08, C73 | T012, T013, T017 |
| R22 | Confirmed | [Observation age](contracts/decisions.md) and [change flags](contracts/decisions.md#weather-integrity) | C10, C22, C30, C49, C61, C63, C66, C75, C80, C81 | T005, T009, T011, T012, T015, T017, T018, T019, T021, T023, T038 |
| R23 | Confirmed | [Weather cost and rights](research.md) | C25, C26, C75 | T003, T038 |
| R24 | Confirmed | [Pause new solar warnings](contracts/decisions.md) | C10, C12, C29, C30, C37, C39, C49, C61, C63, C66, C80, C81 | T005, T011, T012, T015, T017, T018, T019, T021, T022, T023 |
| R25 | Weather expiry, missing generation, maintenance, night, low expected output, pending order and display fields confirmed | [Pending reassessment](contracts/decisions.md#solar-detection-settings) and [display fields](contracts/reads.md#pending-warning-details) | C10, C12, C22, C49, C50, C51, C52, C53, C55, C58, C60, C61, C62, C63, C67, C80, C81 | T005, T011, T015, T017, T018, T019, T020, T021, T022, T023 |
| R26 | Capped formula, factor, shared minimum and midpoint daylight rule confirmed, input display by default | [Expected power](contracts/decisions.md#expected-solar-power), [minimum](contracts/decisions.md#solar-detection-settings) and [daylight](contracts/decisions.md#night-and-low-light) and [inputs](contracts/reads.md#solar-calculation) | C11, C43, C44, C45, C46, C54, C55, C56, C65, C66, C81, C84 | T003, T005, T011, T017, T019, T020, T021, T022, T023, T040, T043 |
| R27 | Opening, recovery, progress display and active warning ranking confirmed | [Open and clear](contracts/decisions.md#solar-detection-settings), [rank](contracts/decisions.md#solar-warning-ranking) and [show recovery](contracts/reads.md#recovery-progress) | C11, C12, C38, C41, C42, C43, C45, C46, C47, C48, C49, C50, C51, C52, C53, C54, C55, C57, C58, C60, C61, C62, C63, C64, C65, C66, C67, C80, C81, C84 | T005, T011, T019, T020, T021, T022, T023, T040, T043 |
| R28 | Weather expiry, missing generation, maintenance, night and low expected output confirmed, other exceptions by default | [Interruptions](contracts/decisions.md#solar-detection-settings), [maintenance](contracts/decisions.md#scheduled-maintenance) and [low light](contracts/decisions.md#night-and-low-light) | C12, C13, C27, C37, C41, C49, C50, C51, C52, C53, C54, C55, C56, C61, C62, C63, C67, C81 | T005, T008, T011, T015, T017, T018, T019, T021, T023, T040, T043 |
| R29 | Late generation reassessment confirmed, other history details by default | [Revised warning history](contracts/decisions.md) and [revision rules](contracts/events.md#observation-and-forecast-revisions) | C13, C28, C44, C50, C66, C67, C81 | T005, T011, T012, T015, T017, T019, T021, T022, T023, T040, T043 |
| R30 | D1 default | [Fictional inspection](contracts/decisions.md) and [horizon](contracts/decisions.md#window-evidence-and-refresh) | C14, C15, C69, C70 | T024, T025, T026, T027, T028, T040, T043 |
| R31 | D1 default | [Inclusive limits](contracts/decisions.md) and [margins](contracts/decisions.md#window-evidence-and-refresh) | C14, C69, C70 | T024, T025, T026, T028, T040, T043 |
| R32 | D1 default | [Comparison history](contracts/decisions.md) and [refresh](contracts/decisions.md#window-evidence-and-refresh) | C14, C15, C68, C69, C70, C82 | T005, T011, T015, T017, T024, T025, T026, T027, T028, T040, T043 |
| R33 | D1 default | [Source suitability](research.md) and [qualification](contracts/operations.md#controls-and-operations) | C25, C27, C28, C29, C75, C78, C81, C82 | T003, T005, T009, T011, T012, T015, T017, T019, T023, T037, T038 |
| R34 | D1 default | [Forecast age](contracts/decisions.md) and [run selection](contracts/events.md#observation-and-forecast-revisions) | C15, C16, C68, C70, C74, C75, C78 | T005, T009, T011, T015, T017, T024, T026, T029, T031, T038 |
| R35 | D1 default | [Frozen 16:00 estimate](contracts/decisions.md) and [manifest](contracts/decisions.md#frozen-and-latest-estimates) | C16, C17, C44, C68, C71, C73, C74, C82 | T005, T011, T015, T017, T029, T030, T031, T032, T034, T040, T043 |
| R36 | D1 default | [Projection and sensitivities](contracts/decisions.md) and [segment rules](contracts/decisions.md#frozen-and-latest-estimates) | C17, C44, C68, C71, C72 | T003, T009, T011, T029, T031, T032, T034, T040, T043 |
| R37 | D1 default | [Partial forecast](contracts/decisions.md) and [coverage](contracts/decisions.md#coverage-and-scoring) | C17, C71, C72, C73, C74, C82 | T005, T011, T015, T017, T029, T030, T031, T032, T033, T034, T040, T043 |
| R38 | D1 default | [Accuracy and persistence](contracts/decisions.md) and [scoring](contracts/decisions.md#coverage-and-scoring) and [disputes](contracts/decisions.md#withdrawn-evidence) | C18, C73, C74, C82 | T005, T011, T015, T017, T029, T030, T032, T033, T034, T040, T043 |
| R39 | D1 default | [Repeatable simulation](contracts/events.md) | C27, C78 | T002, T004, T005, T007, T008, T041, T042, T044, T045 |
| R40 | D1 default | [Accessible dashboard](contracts/reads.md) and [refresh](contracts/operations.md#refresh-ownership) | C20, C22, C66, C77, C80, C81, C82, C83 | T006, T014, T016, T018, T022, T027, T033, T035 |
| R41 | D1 default | [Read-only chat and MCP](contracts/reads.md) | C19, C20, C66, C77, C79, C80, C81, C82, C83 | T006, T014, T016, T018, T035 |
| R42 | D1 default | [Site isolation](contracts/reads.md) and [roles](contracts/reads.md#scope-by-role) and [delegation](contracts/reads.md#administration-and-delegated-reads) | C19, C21, C23, C38, C57, C60, C61, C62, C77, C78, C79, C83, C84 | T005, T006, T007, T014, T016, T017, T018, T035, T037, T041, T044 |
| R43 | D1 default | [Invalid values and gaps](contracts/events.md#data-quarantine) | C02, C07, C08, C09, C33, C34, C35, C68, C70, C76, C78, C81 | T004, T005, T007, T009, T011, T012, T015, T017, T041, T044 |
| R44 | D1 default | [One meaning across channels](contracts/reads.md) | C20, C21, C22, C38, C41, C42, C43, C47, C48, C49, C50, C51, C52, C53, C54, C55, C56, C57, C58, C59, C60, C61, C62, C63, C64, C65, C66, C67, C68, C69, C70, C71, C72, C73, C74, C76, C77, C80, C81, C82, C83 | T006, T013, T014, T015, T016, T017, T018, T023, T028, T034, T035, T042, T045 |
| R45 | D1 default | [Pilot load and response speed](contracts/operations.md) | C23 | T018, T036 |
| R46 | D1 default | [Recovery and availability](contracts/operations.md) and [resumption](contracts/operations.md#incident-recovery) | C21, C24, C33, C34, C74, C76, C78, C79, C80, C82, C84 | T004, T006, T007, T010, T011, T015, T017, T018, T031, T035, T037, T038, T040, T042, T043, T045 |
| R47 | D1 default | [Retention and minimization](contracts/operations.md) | C20, C26, C79, C84 | T006, T015, T037, T038, T041, T044 |
| R48 | D1 default | [Pilot cost and release](contracts/operations.md) and [artifact verification](contracts/operations.md#build-and-release-evidence) | C26, C84 | T015, T036, T037, T038, T039, T041, T042, T044, T045 |
| R49 | D1 default | [Independent evidence](plan.md) and [assurance examples](test-plan.md#security-coverage) | C11, C14, C16, C20, C23, C24, C27, C75, C79, C81, C82, C83, C84 | T002, T015, T023, T028, T034, T035, T037, T038, T039, T040, T041, T042, T043, T044, T045 |
| R50 | Confirmed | [dbt and MetricFlow](data-model.md) | C01, C05, C20, C31, C32, C34, C35, C40, C73 | T001, T004, T011, T012, T013, T021, T032, T040, T042, T043, T045 |
| R51 | Confirmed | [Scoped coverage at scale](contracts/operations.md) | C19, C21, C23, C76, C77, C80, C83 | T003, T004, T006, T007, T014, T016, T017, T018, T035, T036, T041, T044 |
| R52 | Confirmed | [Anomaly rules and history](contracts/decisions.md#anomaly-detection), [grouping](contracts/decisions.md#solar-investigation-groups) and [recovery progress](contracts/reads.md#recovery-progress) | C11, C12, C13, C35, C36, C37, C38, C39, C40, C41, C42, C45, C46, C47, C48, C51, C52, C53, C54, C55, C56, C58, C59, C60, C62, C64, C67, C80, C81 | T005, T008, T011, T012, T015, T017, T018, T019, T020, T021, T022, T023, T040, T043 |

## Security coverage

The [approved requirements](security/security-requirements.md) map each SEC ID to the applicable business requirements. Follow the matching CTRL ID in the [control matrix](test-plan.md#security-coverage) for the contract, all 37 allowed, denied, failure and supplemental checks and their work items. The [security test mapping](security/security-test-plan.md#mapping-to-d1) links each control back to product fixtures and the [decision](security/decision.md) fixes the accepted risk scope. C81–C84 extend the original 80 cases.

## Decision coverage

| Accepted decision | Primary risks | Evidence |
| --- | --- | --- |
| ADR-0003 | Inconsistent or overbroad answers | C19–C20, T014–T016, T035 |
| ADR-0004 | Receipt ambiguity and independent export loss | C03–C06, C24, T007, T010, T037 |
| ADR-0005 | Unit, calendar or grain drift | C01, C05, C07–C08, C18, T011–T013, T032 |
| ADR-0006 | Obsolete or unscoped summaries, deadline misses | C19, C21–C24, T017–T018, T036–T037 |

## Contract handoff

The [field dictionary](data-model.md) is authoritative for constraints. [Tasks](tasks.md) cite each field at its implementing task. Site configuration maps to T003, receipts to T007, generation and outages to T008, observations and forecasts to T009, station dimension, versioned assignments, radiation checks and quarantine to T011, slots and aligned weather to T012, grants to T014, evidence and integrity notices to T015, summaries and policy versions to T017, warnings, detector settings and anomaly history to T021, windows to T026, outlooks to T031 and score pairs to T032. Map reviewed configuration releases to T043.
