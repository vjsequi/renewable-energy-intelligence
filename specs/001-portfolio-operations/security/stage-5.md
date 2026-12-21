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

## Receipt monitor and site coverage

**21 December 2026 · [Implementation b11ddbc](https://github.com/vjsequi/renewable-energy-intelligence/commit/b11ddbca0a9976c6b452c810cdba23ffb526563c)** · Parent `412a107` · T006, T007, T010, T016, T018 and T023 in progress. Codex ran these development checks. The project owner (vjsequi) and an independent reviewer still need to review the evidence.

### What the operator sees

At 10:07 Madrid, three verified 6 MW readings cover three of six sites for the interval ending 10:05. S01 is **Processing** after intake at 10:06:45. S02 is **Unavailable** after verified silence. W01 is **Delayed** because its intake instance has yet to confirm closure. The total is **Partial, 18 MW**. W01's closure confirms absence at 10:07:01. The 4 MW S01 reading becomes visible at 10:07:46, bringing the total to **22 MW, four of six**. That is one second past its original R7 deadline. The deliberately delayed W01 confirmation also misses the R9 boundary. The original checks remain available after recovery.

[Coverage tests](../../../tests/integration/test_overview.py) use disposable DuckDB and dbt views for C76 and controlled slot rows for boundary cases. The direct read, typed chat and MCP adapters agreed at each compared revision. The HTML renderer showed the three different states. Restricting the operator to S01 removed the other five sites and their values. An earlier 4.2 MW reading was labelled outdated and excluded from the current total. Six zeros yielded 0 MW with complete coverage. Verified silence at all sites yielded null MW and No data.

### Failure and retest record

| Input | Initial result | Retest at b11ddbc |
| --- | --- | --- |
| C03, ST-06D · Retry observed before the original change notification | The monitor assigned 10:07:55 to a submission originally due by 10:07:45. | Include the confirmed submission in the closing record. Use the earliest confirmed receipt across both inputs. Visibility exactly at the deadline passes. A missing channel one microsecond later records a miss. |
| C03 · Timeout followed by an acknowledged attempt in the same instance | An unresolved sequence hid the later receipt from the monitor. | Keep individual confirmed attempts while withholding complete closure. The later report stays Processing and retains its own original deadline. |
| C02, C76 · Missing data on the dashboard | The prior HTML rendered the aggregate alone. | [Site coverage](../../../clients/dashboard/render.py) labels each site, pending corrections and outdated prior readings. The grace boundary invalidates the cached answer even with unchanged warehouse data. |
| ST-01C, ST-06D · Suspend after dispatch, stop an instance before close and restart the monitor | Fault injection with separate accepted, refused and unconfirmed attempts. An early test used the wrong record-copy helper for the immutable closure. | [Contract tests](../../../tests/contract/test_monitor.py) preserve the dispatched attempt and deny the subsequent request. A replacement cannot claim the old instance or certify its silence. The harness now uses the tuple copy operation. |

The full run passed 77 Python tests in 52.06 seconds, Ruff checks, the offline dependency and environment checks and eight existing mock Terraform runs. The Python lock and Terraform configuration were unchanged. The inventory still contained 119 externally sourced entries. The operator demonstration retained S01, 2.4 MWh and both warnings. Local headless Chromium checks of a partial example and the operator snapshot at 360, 390 and 1,280 CSS pixels found no horizontal overflow with the coverage rows open. These scripted browser checks ran separately from the pytest suite.

### Operational limits

[The local monitor](../../../services/intake/monitor.py) uses a private SQLite file per due interval, with the complete site and instance roster supplied by the trusted fixture before intake. An instance closes admission to its assigned interval and can finish work already dispatched. The monitor stores metadata separately from raw reports. Its first grace check is an intake observation. The [overview](../../../services/read/overview.py) combines it with current warehouse evidence. A trusted local probe records visibility only after checking a channel. A read of timing evidence cannot acknowledge delivery.

Before operational use, verify distributed registration, late-report routing, authenticated progress messages, continuously observed deadlines, clock skew, immutable evidence, retention and recovery under sustained load. The local adapter and static HTML snapshot do not exercise live Pub/Sub, BigQuery, browser polling or deployed Firestore. The ordinary pilot must still meet R7 and R9. Revisit ADR-0004 if reliable receipt order or absence cannot be shown. No cloud changes, risk acceptance or stage progression occurred.

## Solar refresh and replay

**21 December 2026 · [Implementation 2af36e5](https://github.com/vjsequi/renewable-energy-intelligence/commit/2af36e5abaed898518b870b34c787a287cc0a0dd)** · Parent `f3c2265`. T016–T023 remain in progress. Codex performed the development checks. Owner review by vjsequi and independent retests remain open.

### Operator exercise

The [portable dashboard](../../../examples/solar-replay.html) and [local service](../../../simulator/live.py) use the same bounded S01 exercise. The worker runs synthetic submissions and station readings in time order against disposable dbt and DuckDB views. It calculates revisions in advance, including interruptions without new submissions. The service exposes the revision selected by its accelerated clock. The portable copy contains the synthetic timeline and permits seeking. Neither mode performs upstream work on a page refresh.

- At 09:50 Madrid three low readings open an investigation. Six identical 3.2 MW readings with a radiation range of 200 W/m² add a suspected frozen sensor at 10:05. The changed reading at 10:10 resolves only the meter warning.
- C49 and C63 use 6.2 MW against 6.8 MW at 10:15. Weather measured at 10:02 is valid through 10:17:00. One microsecond later the same warning is pending with zero recovery credit. Current generation remains visible. Weather received at 10:21 allows the 10:20 reading to count once. The 6.2 MW reading at 10:25 clears the warning.
- C50 runs 30 minutes later so both interruptions fit one timeline. At 10:52 the 10:50 report is missing. At 10:58 two attempts for that interval produce one validated slot and add 0.525 MWh. Revised history resolves the second case effective at 10:50. The 10:52 view still shows the original pending state. The 10:55 reading stays at 6.46 MW. A separate [unit check](../../../tests/unit/test_solar.py) substitutes 5.44 MW for the late report and confirms the warning stays open with one recovery credit.

### Failure and retest record

| Check | Initial observation | Retest at 2af36e5 |
| --- | --- | --- |
| C22 and C83 · Two sessions with different expiry times | An unchanged response offered 15 seconds when one session had only three seconds left. | Cap each response by that caller's expiry. Recheck grants and revision before disclosure. Deny expired sessions and return only the newly authorized sites after a scope change. |
| C03 and ST-06D · Receipt exactly two minutes late | The timer incorrectly labelled a received report missing. | Register the intake window before admission. Include receipts at the deadline before proving absence. The resulting slot is complete and absence remains false. |
| C21 and ST-06A/B · Rebuild and revision integrity | Direct access to the exercise returned a mutable frame. Changing the response could affect a later view. | Copy the result on selection. Direct and cached responses agree at each simulated revision. A stale timer cannot remove a new correction. During 500 same-key requests on 12 threads, one build served all callers. A separate key failed closed at the configured one-build limit. |
| C22 and C80 · Display lifecycle | A missing previous timestamp caused a rendering error. A separate injected rendering failure skipped the clearing step. | Handle absent timestamps. Clear a failed render or refused view. A disconnected browser marks its last verified view historical and requests a fresh response on return. |
| C49 · Fixture alignment | The first replay used 6.46 MW at 10:25. Both values meet the strict recovery rule. | Use the specified 6.2 MW and assert it separately from resolution. |

### Reproduction and limits

Follow the [setup and replay instructions](../../../README.md#watch-the-solar-replay). The [integration tests](../../../tests/integration/test_refresh.py) regenerate the example and compare SHA-256 `c7e3e6329ce68a5d3581d247932eb35d630f4bd851a6cd33b91fc977177d8c67`. The [browser timer tests](../../../tests/dashboard/refresh.test.mjs) use built-in Node.js facilities.

```bash
uv run --offline --frozen --group analytics pytest -q
node --test tests/dashboard/refresh.test.mjs
```

The final run passed 85 Python tests and five JavaScript tests with Python 3.12.14 and Node.js 24.22.3. Ruff, the offline lock, environment compatibility and the 119-entry dependency inventory passed. Terraform formatting, validation, TFLint and eight mock tests passed. No dependencies or infrastructure changed.

Separate headless Chromium checks loaded the portable HTML into an offline page at 360, 390 and 1,280 CSS pixels. Controls, automatic progression, recovery, disconnect, keyboard focus and horizontal fit passed with zero network requests. Loopback HTTP checks observed repeated requests, a pause on disconnect and immediate resumption. Responses disabled storage. The service rejected a different host, foreign origin and site query.

The [scheduler](../../../services/summary/deadlines.py) groups events within five seconds or by an earlier deadline. Its test covers both Madrid daylight-saving transitions. The [browser](../../../clients/dashboard/refresh.js) staggers active checks within 15 seconds and shortens the interval at earlier deadlines. Hidden tabs pause polling. The service uses one synthetic operator with an in-process cache for comparison. The six-site pilot retains direct reads. Shared storage, authenticated delegation, protected evidence, distributed retries, maintenance and assignment changes, all-channel comparisons and a 500-user load test remain open. No live credentials, cloud services, deployment, independent assurance or new risk acceptance were involved.
