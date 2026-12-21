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
