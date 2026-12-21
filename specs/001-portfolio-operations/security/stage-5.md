# Stage 5 developer evidence · First offline increment

**21 December 2026 · [Implementation `7d97d1a367675ee28d062b5afd0bf7977bda74b9`](https://github.com/vjsequi/renewable-energy-intelligence/commit/7d97d1a367675ee28d062b5afd0bf7977bda74b9) · [Approved scope](../stage-4.md)**

Codex exercised synthetic inputs in the isolated Python environment. The project owner (vjsequi) reviews the implementation. A separate human assurance reviewer remains to be designated. No deployment revision exists. This record supplies development evidence only. Independent execution and disposition of the 37 [security scenarios](security-test-plan.md) remain open.

## Reproduction and observations

The [setup](../../../README.md) runs 50 pytest checks with socket access disabled in the pytest process. The dbt subprocesses use local DuckDB fixtures with anonymous usage reporting disabled. The last full local run before committing passed all 50 checks in 27.26 seconds. These are unit, contract and integration tests. A passing test that checks one part of a scenario cannot establish the complete acceptance case.

| Relevant checks | Observed evidence | Outstanding |
| --- | --- | --- |
| ST-01A–D, ST-08A–C | [Intake](../../../tests/contract/test_intake.py) exercised matching originals, corrections and retries for all six sites and denied all 30 wrong pairs for all three operations. [Rotation](../../../tests/contract/test_workloads.py) preserved site scope and rejected stale or foreign bindings. | Real token issuance, resource boundaries, key retrieval, revocation lag and incident exercise |
| ST-02A–C, ST-06D | [Models](../../../tests/integration/test_metrics.py) checked a 500 W/m² change, a quality withdrawal, age through 900 s, the cap and grace handling. [Source tests](../../../tests/contract/test_weather.py) checked the 499/500 boundary, completeness and expiry. | Approved source acquisition, provenance, all corrections and live receipt proof |
| ST-03, ST-05, ST-06A–C | [Read tests](../../../tests/contract/test_decisions.py) denied scope changes during disclosure and denied grant outages. [Solar replay](../../../tests/integration/test_solar.py) compared direct results with the typed chat and tool adapters. | End-user delegation, live authentication, policy enforcement at stores, pagination, polling, concurrent Firestore publication and connector qualification |
| ST-04, ST-09 | [Settings tests](../../../tests/contract/test_settings.py) rejected self-review, stale parents and audit loss on a factor rollback. [Evidence tests](../../../tests/contract/test_evidence.py) checked notice order, audit failure and synthetic expiry. | Trusted change workflow, full rules and site timelines, persistent evidence, independent recovery and expiry across copies |
| ST-10 | [Candidate tests](../../../tests/contract/test_provenance.py) denied missing checks, changed digest, stale lock, failed dependency report and self-review. [Inventory](../../../ops/compatibility.md) records dependency and adapter evidence. | Scan results here are test inputs. Real dependency advisory, source, secret, infrastructure and provenance reviews and signed build evidence remain outstanding. Promotion blocked. |
| ST-07, ST-01E, ST-02D and recovery | No operational result. No live test authorization assumed. | 60-second path, sustained capacity, cost, recovery drills, production-equivalent fault tests and disputed forecast handling in later scope |

## Failures and retest record

Development started from `877b80a`. The initial 28 foundation checks failed on absent modules or policy files. Three evidence checks and sixteen solar checks also failed before their respective implementations. No standalone test-only commit was published. The following defects were reproduced locally and the fixes and regression checks are in the implementation revision linked above.

| Input | Initial result | Retest |
| --- | --- | --- |
| C01 · Six sites, retries, redelivery and a negative correction | Ambiguous producer column in receipt staging | Qualify the producer from the intake row. Exactly 72 slots, 36 MWh, invalid item isolated. |
| S01 · 10 MW, 0.85, 600 W/m² | Intermediate decimal multiplication overflowed | Widen the rating operand. The calculation yields 5.1 MW. |
| C08 · Fixture at 09:05 UTC on 19 December | Host time zone inserted 10:05 as UTC | Set storage sessions to UTC. The final slot renders at 11:00 Madrid. Sum decimal power before division to preserve 32.928 MWh in the solar demonstration. |
| C03/C50 · Unknown delivery and absent row | Missing was returned at the scheduled instant. Unresolved delivery interrupted recovery. | Before grace show awaiting. After grace require proven absence. Preserve processing and delayed states and do not advance across an unresolved slot. |
| C38 · Repeated history reads | The initial test setup omitted the separate history writer | Invoke the writer twice before querying. Three unique transitions remain. Review the harness independently at assurance. |

The manager's synthetic hour returned six sites and 32.928 MWh. S01 had concurrent shortfall and frozen sensor warnings. S02 had a 20% shortfall. In the separate S01-only session, JSON and the dashboard snapshot returned 2.4 MWh, two reasons and no other site ID. These results do not authorize any physical operation.

## Remaining implementation scope

The initial shared code is an offline demonstration. It uses synthetic verified identities and a synchronous recorder, local settings, grant and cache objects, an isolated warehouse and a separate transition writer. The dashboard is a static authorized snapshot. Chat and MCP are in-process typed adapters. No public endpoint, scheduler, cloud database or provider was configured.

Complete the unmarked [task criteria](../tasks.md) before relying on live behavior. In particular, reconcile full correction history and withdrawals, settings changes, partial readings, time-driven pauses between reports, and cross-interface evidence. The 500-site exercise, retention enforcement and recovery need separate verification. Preserve RISK-01 through RISK-10 and refer any scope changes or actual failures to the project owner.

## Terraform and replay

**21 December 2026 · [Implementation 0466d3f0025b710ae7d7af3cde376f786c9acda4](https://github.com/vjsequi/renewable-energy-intelligence/commit/0466d3f0025b710ae7d7af3cde376f786c9acda4)** · Parent `4a0d729` · T007, T010, T044 and T045 in progress. Codex ran these development checks. Owner review by vjsequi and separate independent retests remain pending. These findings are confined to offline fixtures. Preserve the existing risk decisions.

Use the [Python setup](../../../README.md#run-the-solar-example) and [Terraform checks](../../../terraform/README.md#reproduce-the-local-checks). The complete run passed 66 pytest tests in 35.98 seconds. The frozen environment, Python dependency compatibility, Ruff checks and formatting passed. The operator demonstration still showed S01 only, 2.4 MWh from 12 of 12 reports and both warnings.

| Area | Failure or simulated fault | Correction and retest |
| --- | --- | --- |
| C03, C06, ST-06D | A missing broker acknowledgment produced a synthetic publication reference. Tightening acceptance then exposed a fixture without an acknowledgment. | [The publisher](../../../services/intake/delivery.py) awaits a positive broker reference. A timeout after dispatch returns 503. Retrying preserves the first deadline. [The fixture](../../../analytics/fixture.py) now stages the bytes from the transport table. |
| C01, ST-01, ST-06D | A duplicate export and a separate producer retry can overstate energy. An incomplete close followed by an empty report falsely classified a site as unavailable. | [Warehouse checks](../../../tests/integration/test_metrics.py) produced 75 rows, 74 message IDs, 72 valid intervals and 36 MWh. [Progress checks](../../../tests/contract/test_delivery.py) preserve unresolved sequence positions and require independent delivery evidence. Uncertain silence remains Delayed. |
| R46, ST-06D | Omit the same accepted attempt on all three paths. Restore in reverse delivery order with a duplicate, a correction and a retry of the original report. | [The 24-hour fixture](../../../tests/integration/test_delivery.py) compared all paths with independent acknowledgments, detected the missing attempt and recovered 1,730 distinct attempts. The local ordering oracle retained 1,728 valid slots and 863.75 MWh. The 3 MW correction to a 6 MW slot reduced the day by 0.25 MWh. |
| C26, C79, ST-09D | A retry carrying a later rights cutoff outlived the original during a local restore. | [Recovery checks](../../../tests/contract/test_replay.py) enforce the earliest cutoff across the complete submission history, withhold unverified sources and test the 31 January 2023 to 29 February 2024 expiry boundary. Live deletion across stores and backups remains open. |
| ST-01, ST-08, ST-10 | Initial mock tests lacked resource declarations. Identity assertions needed distinct mock account values at plan time. | [Eight mock runs](../../../terraform/tests/foundation.tftest.hcl) passed, including denial of production scope, invalid project ID and pilot cache activation. Empty-state pilot and scaled test plans showed 31 and 34 additions respectively, zero removals. Inspected resource types and grants. No public members, account keys, project-level grants or sender data grants were present in those plans. See [tool inputs](../../../ops/compatibility.md#infrastructure-tools). |

**Before operational use** verify clock order and suspension cutoffs, durable epoch registration, archive decoding, effective permissions, source rights, log and business expiry, workload isolation and signed builds. Test service deadlines, H3 refresh, replay promotion and the one-hour recovery objective with independent evidence. These checks used no live provider, deployment, grant or acceptance transition. RISK-01, RISK-06, RISK-08, RISK-09 and RISK-10 require particular attention during the next review.
