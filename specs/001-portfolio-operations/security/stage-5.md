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

## Multi-site solar development

**21 December 2026 · [First Stage 5 scope](../stage-4.md)** · Implementation by Codex. Project owner vjsequi reviews this work. The independent assurance reviewer remains unassigned.

[Scoped investigations 40f6ede](https://github.com/vjsequi/renewable-energy-intelligence/commit/40f6ede4fe4e6ac759b1b39f7734b65a992d84e7) · [Control releases ae05c1c](https://github.com/vjsequi/renewable-energy-intelligence/commit/ae05c1ceea4ea188680b751ac57e4e6fd1d2ad6f) · [Source and rejection handling e11a2af](https://github.com/vjsequi/renewable-energy-intelligence/commit/e11a2afa2306214245049041938ef51463a3e3cc) · [History and deadlines 42b9e1c](https://github.com/vjsequi/renewable-energy-intelligence/commit/42b9e1c3b885e99f403b73f467a3286a3d2d0383) · [Regression fixtures 086d16f](https://github.com/vjsequi/renewable-energy-intelligence/commit/086d16ffedb6de35c5aa1ff015dfbc5e6592263c)

### Reproduction

Follow the [local setup and two dashboard examples](../../../README.md#compare-the-three-solar-sites). At the final test revision, 163 Python tests, six JavaScript tests and eight mock Terraform runs passed. The frozen lock, offline package checks, Ruff lint and formatting, JavaScript syntax, Terraform formatting, validation and TFLint passed. The inventory command enumerated 119 locked dependencies. See [the two scoped SQL branches](../../../ops/compatibility.md#coverage-and-scoped-energy).

```bash
uv run --offline --frozen --group analytics pytest -q
node --test tests/dashboard/*.mjs
uv run --offline --frozen --group analytics python -m ops.verify_release
```

Use the [Terraform test procedure](../../../terraform/README.md) with the locked provider and no backend. Offline Chromium tests exercised both HTML examples at 360, 390 and 1280 pixels without network requests. Checks included keyboard disclosure, all three investigation filters, a disconnect and a reconnect. A separate loopback exercise denied the third site to the operator and rejected a foreign origin and host.

### Results from isolated fixtures

| Scenarios | What changed and how it was checked |
| --- | --- |
| C01–C09, C27, C31–C35, C68 | [Simulated transport](../../../tests/contract/test_simulation.py) applies delay, loss and retries after generation. Overlapping outages covering 120 seconds remove exactly two minutes. [Warehouse tests](../../../tests/integration/test_source_parts.py) restore 42.5 MW to 47.5 MW without replacing the newer reading. A missing slot at 12 MW yields 11 MWh with 91.67% coverage. In the [spring clock change trial](../../../tests/integration/test_metrics.py), a late 12 MW closing slot changes 420 to 421 MWh and restores 1,656 of 1,656 readings on the original date. An empty hour has no numeric energy. Incomplete or conflicting forecast parts stay ineligible. |
| C36–C42, C49–C56, C63–C67 | [Detector comparisons](../../../tests/integration/test_anomalies.py) use direct and cached reads, chat and MCP. Only 0 and 10 MW lower confidence on a 10 MW site. A dip to 0.99992 MW expected, night or one second of maintenance interrupts both recoveries. A strict 8% threshold excludes equality. [Corrected history](../../../tests/integration/test_history.py) retains the original warning and links withdrawal and restoration. |
| C57–C62, C81 | [Three-site tests](../../../tests/integration/test_investigations.py) check order before rounding and paging, visible sites, diagnostic flags, historical values and controls. The manager sees three groups. In the C58 recovery trial at 10:40 S01 moves to the meter group when its shortfall clears. At 10:45 it disappears from the investigation list and both resolutions remain in history. An S01/S02 operator cannot request S03 or reuse its evidence. |
| C79–C80, C83 and ST-03, ST-05, ST-06, ST-07, ST-09 | [Scoped reads](../../../tests/contract/test_scoped_reads.py) check page integrity, delegation and admission. The [clock test](../../../tests/integration/test_overview.py) crosses grace without a warehouse update. The 13 MW two-site result drops to 6 MW after revocation. Failed authorization, revoked pages and expired source history do not produce unchanged responses. |
| C84 and ST-01, ST-02, ST-04, ST-08, ST-10 | [Control checks](../../../tests/contract/test_controls.py) use test principals, protected journal roles, simulated rotation and a synthetic advisory. [Reviewed settings](../../../tests/integration/test_control_release.py) change the S01 factor from 0.85 to 0.80 at 10:30. The 10:35 benchmark changes from 6.8 to 6.4 MW. S02 stays at 8.16 MW. Rollback creates a new revision. [Source checks](../../../tests/contract/test_source_inputs.py) use registered fictional endpoints and fixture evidence only. |

### Failures and retests

- The initial factor override generated an ambiguous SQL column. Qualifying the effective factor restored the intended site calculation. Equal integral radiation limits now serialize consistently across seed and override types.
- A meter-only change reset shortfall progress. A late assessment could also lose the first valid reading after weather expired. [Independent rule tests](../../../tests/unit/test_rule_versions.py) reproduce both cases and pass with selective resets and assessment-time expiry.
- The history projection omitted confidence. The corrected writer records the sensor confidence, opening instant and rule version. The first test counted eight changes where it expected four. The extra four were genuine resolutions on a later 6 MW sample. The confidence test now ends with the sixth sample. Separate trials retain and verify recovery.
- With no warehouse update, grace expiry left the display waiting. The trusted clock now changes the status to delayed at two minutes. Only proof of absence or settled rejection permits unavailable status.
- A second grant changed the policy revision embedded in a dashboard fixture. The comparison now uses the same policy as the exported file. Separate tests exercise changed permissions and stale tokens.

### Limits and review

All inputs, identities and approvals used in tests are synthetic. The six-site pilot uses scoped direct reads. The in-process cache exercises the optional publication contract. No live Firestore, BigQuery, external weather or identity service was used. The clock-driven replay is finite. The three-site file is a static manager view and cannot enforce revocation after download.

The bounded tests do not establish distributed consistency, complete delivery, production isolation, source rights, availability, scale or cost. Review original intake ordering, source qualification, key and identity rotation, retention, incident recovery and artifact provenance independently. Missing scan results and trusted candidate evidence still block promotion. The [task record](../tasks.md) distinguishes remaining work from completed local checks. This evidence grants no stage acceptance, access or release authority.

## Wind maintenance comparisons

**21 December 2026 · [Wind implementation e56de20](https://github.com/vjsequi/renewable-energy-intelligence/commit/e56de200a1bd3d4ab67e91632ebede91a099364c)** · The owner requested [issue 3](https://github.com/vjsequi/renewable-energy-intelligence/issues/3) after the [first selection](../stage-4.md). T024–T028 use the reviewed R30–R34 demonstration settings. This extends Stage 5 within the isolated pilot. Codex ran these developer checks. Project owner vjsequi reviews the revision. Independent assurance remains open.

### Reproduce the comparison

Follow the [dashboard instructions](../../../README.md#compare-wind-maintenance-windows). Select Escairón on the combined map. At the fixed 11:00 clock, each site has 46 possible starts. Select **Refresh forecast** to retain the selected start while comparing two stored revisions. For W01, the revised 14:00 gust disqualifies three starts. A previously missing wind value becomes available in three other windows.

| Wind farm | Original candidates / failed / unknown | Refreshed candidates / failed / unknown |
| --- | --- | --- |
| Escairón · W01 | 25 / 12 / 9 | 22 / 18 / 6 |
| Monterroso · W02 | 27 / 10 / 9 | 24 / 16 / 6 |
| Sobrado dos Monxes · W03 | 27 / 10 / 9 | 24 / 16 / 6 |

The [dbt view](../../../analytics/models/marts/fct_windows.sql) reads a cursor-local DuckDB input and calculates all nine checks, margins, breaches and ranks before paging. The [wind reader](../../../services/read/windows.py) selects a single verified assembly, stores the original comparison in memory and rechecks access through the shared read service. An incomplete update leaves the earlier eligible run in use. A complete replacement never borrows a missing value from another run. Old rankings remain historical when a newer forecast supersedes them. A passed start cannot remain a current candidate.

### Test history and limits

- At parent dbc8127 the [new tests](../../../tests/unit/test_windows.py) could not import the comparison service. An explicitly instantaneous wind measurement was accepted as an hourly mean. The collector now isolates invalid support, quality and units per variable. A test fixture initially omitted a file-copy import when sharing the warehouse setup. Correcting it exposed the expected missing service.
- [C14, C15 and C68–C70](../../../tests/integration/test_windows.py) cover clocks, missing evidence, late parts, equality, ordering, margins and revisions. The C69 case goes from three candidates to none, with 45 unknown and one failed. A first-breach assertion initially expected the 14:00 gust. The 13:00 wind of 8.00001 m/s was already over the limit. The corrected test checks both breaches in sequence. Recheck this expectation independently.
- [Access and delegation](../../../tests/contract/test_windows.py) cover restricted roles, stale tokens, site changes, expiry and command refusal. An ambiguous multi-site chat request initially returned a denial. It now asks for a site ID without listing sites. The dashboard, chat and MCP comparisons agree on direct and cached paths. The combined fixture preserves the solar review count. The planner file contains W01 alone.
- Browser checks caught a Madrid label with a UTC offset and a broken scroll target. The [time regression](../../../tests/dashboard/windows.test.mjs) and repeat offline Chromium checks passed. The original CLI accepted only solar roles. The shared role list now produces the same files as the tested renderer. The six-site dashboard passed keyboard and emulated touch checks across 320, 360, 390, 620, 768 and 1280 pixels. The single-site file passed at both extremes. No page requests left the browser. A separate calculation checked the status and candidate order of 276 displayed windows.
- The full local run passed 185 Python tests and 12 dashboard tests. The CLI roles were rechecked with fresh dbt builds and the wind and solar investigation tests after consolidating their registration. Formatting, lint and offline dependency checks passed. No infrastructure or lockfile change.

Forecasts, source proofs, identities, notices, cache entries and the evaluation clock are simulated. The export only switches between bundled runs. A downloaded result cannot reflect later revocations. In-memory history is limited to the exercise. Values outside the supported decimal precision are gaps. Live source qualification, durable history, BigQuery execution, distributed refresh, scanner coverage and signed release verification remain outstanding. No equipment control, work authorization, deployment or stage acceptance follows.

## National portfolio and shared technology selector

**21 December 2026 · Option C · [Implementation 4c86150](https://github.com/vjsequi/renewable-energy-intelligence/commit/4c861504cb3bda5e4d42e5e7af4b8b821df4486f)** · The owner chose a combined portfolio with synchronized technology selectors and requested a location study. The [screening note](../site-screen.md) gives the candidate areas and the limits of the scenario. Current Stage 5 work concerns R1, R22, R26, R30–R34 and R51. The original Galicia study remains available. No live source has been adopted.

### Failure and retest record

- On parent `60a19ef`, the selector test lacked a shared filter function, the combined page had zero technology selectors and the primary station for S01 still named a Galician source. New tests also exposed identical shifted wind patterns and the lack of a reproducible daylight screen.
- With overview access to S01 and wider investigation and energy permissions, the first export also included S02. Scope all reads to the overview population and recheck permissions at the service. The regression requires one site, 4.2 MWh and no S02 content. Existing public-source parser checks remain in place. A higher-revision Xinzo reading cannot supply the simulated Mérida station.
- An early rerender copied a DuckDB file to a different catalogue name. Using an isolated copy with its original basename preserved dbt view bindings. An overlapping test run saw the old renderer and a regenerated portfolio export, giving 188 passes and a whitespace mismatch. Rebuilding the exports and restarting the focused run gave 28 passes.
- A separate calculation initially prioritized known breaches over gaps. The approved D1 rule makes incomplete windows unknown while retaining known breaches. After correcting that assumption, all 276 stored window statuses and candidate ranks matched a separate calculation from the hourly inputs. Thirty-three windows had both missing data and known breaches.
- Offline Chromium checked 320, 360, 390, 620, 768 and 1280 pixel viewports using the HTML contents. Chromium blocked direct file navigation, so the checks loaded the generated markup into a blank page. Coverage included both selectors, constant map extent, role-specific pages, warning filters, marker and summary navigation, forecast selection, back navigation and no remote requests. Extra checks covered keyboard activation, preview dismissal and overlapping mixed-technology markers. An actual downloaded file on a physical phone remains unverified.
- The final offline run passed 191 Python tests and 13 dashboard tests. The missing W02 test kept solar at 17.6 MW and 17.8 MWh with all three plants reporting. The wind subtotal fell to 12 MW from two reports and 17.5 MWh for the incomplete hour. Lint, lock consistency and package compatibility passed. The repository-wide formatter also identified five unchanged files in the bundled skills and Spec Kit tooling. Application and test formatting passed. No edits to those tools were made.

The files are offline snapshots. A filter cannot grant access or revoke an earlier download. No live weather requests, paid resources, new dependencies or infrastructure changes. The owner vjsequi reviews this implementation. Stage 6 assurance and approval remain open.

## Hourly weather replay and six HTTPS senders

**21 December 2026 · [Implementation 664dc7a](https://github.com/vjsequi/renewable-energy-intelligence/commit/664dc7af1172e249d3721c866beb70efc61b33e6) · R39, C27 and SEC-01** · Stage 5 developer exercise. The owner suggested replaying historical inputs and sending reports as a remote site would. [Run instructions](../../../simulator/README.md) cover the included synthetic hours, the local CSV interface and deployment limits. The selected branch already records eight delivery stages and the approved site binding. The older process wording on issue 1 does not change the branch decision.

- Against parent `3ce06bf`, the new [contract tests](../../../tests/contract/test_site_replay.py) first failed on absent replay, sender and receiver modules. A second check found that receipts appeared only at the end. The runner now flushes them after each completed interval. A test replaced the global sleep function and inadvertently counted subprocess shutdown waits. The retest substitutes only the replay scheduler's wait.
- A normal two-hour run yielded 144 attempts. Simulating an unconfirmed first handoff at 300× yielded 145 attempts. A separate check decoded the receipts, verified site and interval membership and matched all 144 unique submission bodies byte for byte. Both sums were 87.87027075 MWh and the private manifests matched. The broker and its three delivery paths are local doubles.
- A separate 24-hour synthetic CSV initially failed because midnight did not match the example's 10:00 UTC start. With the matching midnight start on 18 June 2026, 1,729 attempts including one retry yielded 288 reports per site and 1,728 unique values. A separate check verified every five-minute boundary and rating, recomputed each energy total and found zero night production in 336 solar intervals. At source hour h on 18 June 2024, index the three sites of each technology by i = 0, 1, 2. Solar input was (780 + 50i) × max(0, sin(π(h + 0.5 − 5)/15)), halved for S01 at hours 11 and 12. Wind input was 6.5 + 2i + 3sin(π(h + 2i)/12). Both inputs were rounded to three decimals.
- An untrusted TLS certificate failed verification. A malformed identity returned 401, a wrong site returned 403, the correct site received 202 and its suspended identity returned 403 on retry. Only the allowed attempt reached the broker. The tests cover temporary failures, permanent errors, retry guidance and mismatched acknowledgements.
- The full run passed 208 Python tests and 13 dashboard tests. Application formatting, lint, dependency resolution and compatibility checks passed. The 119-entry offline lock export and 118-package installed inventory matched the prior developer checks. The local certificate and token tools use the existing PyJWT crypto dependency. No new package, provider, Terraform, deployment or IAM change.

The credentials are temporary test identities. One machine owns the harness, senders and loopback receiver. The lab tests message handling without establishing remote identity, host isolation, live provider rights, persisted recovery or production performance. No independent Stage 6 assurance or change to accepted risks. Project owner vjsequi reviews this revision.

## Six-site day replay

**21 December 2026 · [Implementation 69b433d](https://github.com/vjsequi/renewable-energy-intelligence/commit/69b433d49195409d1d86764155ae4beaf8e157c1) · R20–R22, R24–R27, R39 and R52** · Stage 5 developer exercise. [Reproduction steps](../../../simulator/README.md#follow-the-portfolio-through-one-day) describe the fixed June clock, the private export and the single-role listener.

- The first [integration checks](../../../tests/integration/test_portfolio_replay.py) and [dashboard checks](../../../tests/dashboard/day.test.mjs) against parent ba3257e failed because the day runner and display module were absent. Additional tests exposed missing day coverage and pending assessment evidence. The revised display shows partial coverage, historical shortfall and the applied recovery settings. An initial browser check attempted to evaluate a string under a restrictive content policy. Replacing the test's wait with a text locator preserved that policy. Lint caught an unused import, which was removed.
- The six HTTPS processes used a temporary test issuer and a lost first acknowledgement. A separate calculation summed power by site, divided by 12 and matched every one of 1,728 cumulative energy values to less than 10⁻¹² MWh in the serialized export. All 336 night readings were zero. Energy at midnight was 784.23163008 MWh across the six sites. Incremental reads of the local endpoint matched all 288 portable frames including the warning evidence.
- The 10:10 shortfall resolved at 10:50 and the 12:10 frozen meter at 12:25. The 15:20 shortfall went pending at 15:45 after the 15:25 station sample expired. Its last valid shortfall was 52.7% at 15:40. The warning cleared at 16:05. Rewinding hid later changes. These are five-minute snapshots of this scenario. Exact expiry and late data cases remain separate exercises.
- Chromium checks at 320, 390, 768 and 1280 pixels covered selection from both controls, marker destinations, charts, playback, rewind, day completion and restricted operator and planner examples. Offline pages made no network requests. Separate checks matched the script and style hashes. While following the local endpoint, pause and catch-up worked and a simulated 403 hid readings. Host, origin, cross-site, cursor, unauthorized role and interrupted-feed checks cover the read boundary.
- The full Python suite passed 214 tests. The six integration checks were also rerun against the final warning fields and byte-for-byte export. All 17 dashboard tests passed. Lint, formatting, offline resolution and installed package checks passed. The 119-entry lock export and 118-package installed inventory matched the previous revision.

The synthetic station and generation processes share one host and scenario. Local HTTPS covers sender traffic. The browser listener uses loopback HTTP and one synthetic role. Any local client able to reach it can exercise that role. A download keeps the entire selected history. No durable anomaly store, production identity, live weather, WAN isolation, cloud resource, Terraform change or deployment is included. The separate December wind comparison remains unchanged. Project owner vjsequi reviews this increment. Independent assurance and all stage decisions remain separate.

## Replay map lighting and production levels

**21 December 2026 · [Implementation 807d228](https://github.com/vjsequi/renewable-energy-intelligence/commit/807d228e8b44737d166d9f42c507b0bdd9bd6e99) · R20, R39 and R52** · Stage 5 developer exercise. The [comparison](../../../examples/portfolio-map.png) captures the full synthetic portfolio at 12:05, 21:40 and 23:20. The 30% and 70% display thresholds and Madrid reference are implementation choices for owner review. The presentation has no authority over eligibility, recovery or energy.

- Against 8c3616b, [JavaScript tests](../../../tests/dashboard/day.test.mjs) and the [time boundary check](../../../tests/integration/test_portfolio_replay.py) first failed on absent functions. An initial visual check found that the outer water changed while the referenced SVG kept its daylight colours. Selectors applied inside the referenced SVG fixed this. Retests showed all four phases in both the offline and incremental views.
- In Chromium, each of 288 frames matched the six source readings and their independent warning flags. There were 336 zero, 553 low, 535 medium and 304 high outputs. The embedded frames matched the previous exercise. The script and style hashes matched their local assets. No browser requests were observed in the offline interaction checks.
- Checks at 320, 390, 768 and 1280 pixels covered hidden labels, marker navigation, playback, rewind, filtering and coverage. Desktop hover, keyboard focus, Escape and the operator and planner scopes were also checked. The comparison initially inherited the export's content policy and blocked the test images. Capturing the three map panels in a separate offline test document allowed the comparison without relaxing the dashboard policy.
- 215 Python and 19 dashboard tests passed. Formatting, lint and offline dependency checks passed. The previous 119 locked entries and 118 installed packages were unchanged. No new resource, provider or access change. Project owner vjsequi reviews this increment. Independent assurance remains open.

## Switchable replay layers

**21 December 2026 · [Implementation a3a62d3](https://github.com/vjsequi/renewable-energy-intelligence/commit/a3a62d3b2f4725216062e994802d1e4aa95efff9) · R20, R22, R24, R25, R39 and R52** · Stage 5 developer exercise. The [nine-second demonstration](../../../examples/portfolio-layers.gif) shows the synthetic 11:55–12:35 interval. The [four controls](../../../simulator/README.md#map-exercise) change presentation. Weather illustrations never feed the detector or provide inspection authority.

- At parent ab4e06b, the new [layer tests](../../../tests/dashboard/layers.test.mjs) and [weather check](../../../tests/integration/test_portfolio_replay.py) failed on the missing module and weather routine. Initial Chromium renders substituted missing glyphs for trend arrows and a weather percentage for a site name. Inline SVG arrows and a dedicated weather text element restored the intended display and hover names.
- A first rotor check assumed three distinct wind speeds at 10:10. Two sites both read 8.2 m/s. A test seek during the switch check also paused playback. At 12:05 the uninterrupted retest verified the three different animation rates at 6.2, 7.1 and 8.1 m/s. The four switches, pause, reduced motion, chronological cutoff and all seven event jumps passed. Incremental loopback reads also showed the expected active and stopped rotation states.
- The initial suite passed 215 tests and failed the exact HTML comparison. Preparing the file from cached frames had appended the weather field after the other evidence. The day runner emits it after power and energy. Decoded values were identical. A fresh six-sender export matched the corrected file byte for byte. All 1,728 original generation and assessment records matched ab4e06b after removing the new weather field.
- Chromium checks across all 288 frames matched every production band, alert, weather badge, wind direction, trend and event count. There were 322 rising, 345 falling and 1,043 steady comparisons. The 18 site readings in the opening three intervals had no 15-minute baseline. Replays made no external requests. The operator, manager and planner fixtures retain their grant limits. Visual switches cannot change them.
- The full retest passed 216 Python tests and 23 dashboard tests. Formatting, lint and offline dependency checks passed. All 119 pinned entries and 118 installed packages matched the prior verification. The local script and style hashes matched all four role exports and the listener page.

The wind vector and cloud percentages are synthetic. The 15-minute comparison, one-percent threshold and illustrative rotor rates are presentation choices for project owner vjsequi to review. A downloaded replay retains all selected history. No new provider, persistent permission, cloud resource, stage acceptance or change to accepted risks. Independent assurance remains pending.

## Site weather and trends on demand

**21 December 2026 · [Implementation 9102565](https://github.com/vjsequi/renewable-energy-intelligence/commit/9102565d6624fceaf593d2f90c6bddeec918b933) · R20, R22, R24, R25, R39 and R52** · Stage 5 developer exercise. The [updated replay](../../../examples/portfolio-replay.html) shows weather and the 15-minute change in a single site preview. Touch users can open the same readings in site details. Turbine animation and timeline markers retain their own controls.

- At edbf4c6 the new [dashboard test](../../../tests/dashboard/layers.test.mjs) failed on the missing preview function. The [export test](../../../tests/integration/test_portfolio_replay.py) found the badges inside the permanent pins. Both passed after moving those elements into a shared preview template.
- A wrapped warning initially covered the Alcázar marker. The revised card uses the outer edge of the group on wide maps and the larger vertical gap on compact maps. Chromium checks exercised all four role scopes at 11 widths from 320 to 1,280 pixels, including the 12:10 frozen meter warning. All selected markers stayed clear of the card. Hover, keyboard focus, Escape and touch checks passed.
- The serialized 288 frames match edbf4c6 byte for byte. Across 1,728 site readings the browser matched the weather, warning state, output band, elapsed event count and trend. The 18 readings without a baseline showed no arrow. Checks also covered reduced motion, both switches, all seven event jumps and five loopback updates. Offline playback made no network requests.
- The full run passed 217 Python tests and 24 dashboard tests. After the placement changes, the nine replay integration tests and 24 dashboard tests passed again. Script and style hashes matched all four exports and the listener page. Lint, formatting and offline dependency checks passed with the previous lock and installed inventory.

The weather is synthetic. Authorization still applies to the complete export, including accessible names and closed panels. Project owner vjsequi reviews this increment. Independent assurance remains open.

## Next-day outlook and six-month simulation

**21 December 2026 · [Implementation a74b9fd](https://github.com/vjsequi/renewable-energy-intelligence/commit/a74b9fdcb0a14f6dbd425c5bbac4356d0265b242) · [Issue 4](https://github.com/vjsequi/renewable-energy-intelligence/issues/4) · R6, R20, R34–R38, R40 and R52** · Stage 5 developer exercise. The owner selected T029–T034 and a multi-month generator. The D1 defaults apply to synthetic inputs at the existing Spanish pilot locations. The older Galicia proposal and live source qualification remain separate. The [exercise](../../../simulator/README.md#generate-several-months-and-a-next-day-outlook) gives the command, assumptions and limits.

- For seed 42 the archive contained 1,086 site-days and 312,696 five-minute reports from February through July 2026. A second CLI build reproduced the [HTML](../../../examples/portfolio-outlook.html) byte for byte. The offline checks matched the script and style hashes. All 181 daily energy pairs matched the warehouse. Scores for the nine selectable scopes, the spring clock change, scenario totals and the reopened 16:00 evidence also matched.
- At 14:00 UTC on 1 August, 144 of 144 site-hours for 2 August contributed 391.90 MWh. The final part of the revision arrived at 14:01 UTC. At 16:00 UTC Latest showed 361.42 MWh. The frozen value stayed unchanged. For 2–31 July the complete portfolio MAE was 24.47 MWh and bias was +15.60 MWh. These are fixture results. Both weather streams share a synthetic signal. The bulk exercise bypasses the transport layer.
- Initial [unit](../../../tests/unit/test_outlook.py), [contract](../../../tests/contract/test_outlook.py) and [integration](../../../tests/integration/test_outlook.py) checks failed on missing modules. The new browser helper test also failed before implementation. The first Python run then passed 229 cases and failed one check that expected literal accented characters in serialized JSON. The new assertion checks the authorized name in the structured data, its serialization and the absence of other sites. Chromium displayed Mérida correctly.
- Restart checks first lost a delayed freeze and an earlier score. Rehydrating the original manifests and slot revisions restored both. A separate CLI reopen check found that dbt qualified its views with the temporary catalog name. Building with the final file name restored the exported queries. Retain the filename when moving a copy. Real recovery still needs independent verification.
- A cached Latest response initially survived a source registry outage. The retest checked provenance on every live read and refused the stale response. The historical estimate remained available with the applicable warning. Disputed inputs, baseline-only suspension, clearance, revised actuals, page invalidation and denial after revocation passed in local tests. The six-action delegation check used synthetic sessions. No real grant changed.
- Chromium exercised all nine scopes and both forecast versions across three cases at desktop width. Checks at 320, 390, 768 and 1,280 pixels covered layout, keyboard hour selection, scenario switching, month changes and expandable evidence. There were no browser errors or network requests. Lint, formatting, lock and installed compatibility checks passed. The previous 119 locked entries and 118 installed packages were unchanged.

The full Python retest passed 234 cases. Three further regression cases brought the collected total to 237. All 20 outlook tests passed in the final targeted run, including those three cases. All 26 JavaScript tests passed. These checks are developer evidence and carry no stage acceptance.

The project owner vjsequi reviews this increment. The evidence covers local simulation only. The integrity register and current source permissions must come from trusted adapters after restart. An offline HTML copy retains its original scope. Independent scans, signed release evidence, cross-cutting qualification and Stage 6 assurance remain open.

## Cross-cutting qualification

**21 December 2026 · [Implementation 9c0a586](https://github.com/vjsequi/renewable-energy-intelligence/commit/9c0a58652103130f167acd0f24d66c28fa30cb01) · T035–T039 and T045** · Developer evidence for the simulated pilot. See the [validation record](../../../ops/validation.md) for reproduction, limitations and the 37-case index. The earlier evidence remains tied to its original revisions.

- The final run passed 271 Python checks, 26 dashboard tests, offline keyboard checks and eight Terraform mock plans. Revocation between selection and disclosure denied the old view on both routes in all three interfaces.
- [Capacity](../../../ops/capacity.md) preserves the initial quota failure and the corrected trace. The six completed local traces exercised 24,258 submissions. A separate [day replay](../../../examples/portfolio-replay.html) check measured interaction across 288 frames. Real receipt-to-render time, sustained concurrency and billed usage need a separately authorized environment.
- [Recovery](../../../ops/recovery.md) preserved 432.25 MWh across the repeated Madrid hour and refused incomplete archive membership and a missing decoder. The [source checks](../../../ops/qualification.md) used synthetic inputs, missed checks, shorter retention and a journal restore. No real data was collected or deleted.
- [Release evidence](../../../ops/release.md) records the false inventory counterexample, stricter comparison, fixed offline launcher, retained warnings and measured hashes. T045 and final T039 handoff remain open pending independent evidence. The owner has made no new acceptance decision in this exercise.

## Security evidence for the isolated source archive

**21 December 2026 · [Measured revision 7b20d84](https://github.com/vjsequi/renewable-energy-intelligence/commit/7b20d847eb271fa5419cb16ff5509d2c4a37ee89) · T045 and T039** · The owner requested completion of the remaining security evidence before Stage 6. The [packet](../../../ops/evidence/7b20d84/README.md) provides the exact source digest, dependency origins, SBOM, scanner findings and reproduction steps. The build contained no release job. The clean candidate passed 271 Python, 26 dashboard and eight mocked Terraform checks. The unapproved packet was refused as release authorization.

The [review checker](../../../ops/evidence/recheck.py) and [contract tests](../../../tests/contract/test_evidence_packet.py) were added separately after the measured export. The first local packet test failed because the evidence did not exist. Rechecking the original archive then succeeded. Corrupting the manifest, changing the archive, editing or removing a report and omitting a required report from the index all failed. The checker itself passed Ruff and Bandit checks. The 24 targeted tests include nine new packet tests. The evidence change does not alter application behavior or the reviewed infrastructure.

The release maintainer must address build provenance and protected review, and the platform owner must resolve the [infrastructure findings](../../../ops/evidence/7b20d84/terraform.json). Retain owner decisions separately. No independent reviewer was assigned and no stage transition or release was authorized.

## Delivery coordination and security retest

**21 December 2026 · Stage 5 remains active.** The delivery lead reran [the full 7b20d84 candidate](stage-5-retest.md) in isolation. All 271 checks passed. The security case ledger links 68 distinct test executions to the 37 planned cases and retains outstanding evidence separately. The security worker repeated the scan comparisons and extended ST-01C to the five other senders. The delivery lead added separate ST-10B and ST-10D checks after a technical review found that the earlier drill reused one build. See [the advisory exercise](../../../ops/release.md#advisory-exercise-and-retest) for limits.

The owner requested another verification thread. A separate technical reviewer was assigned an isolated checkout to reproduce the source and inventory. The [T045 verification record](../../../ops/release.md#independent-verification-record-for-t045) still requires protected source review, authenticated build evidence, independent finding dispositions and a separate release authority. T039 follows that verification. Keep the [sequencing exception](risk-register.md#risk-10-follow-up-on-21-december-2026) visible. No new stage approval, risk acceptance or release decision is recorded.
