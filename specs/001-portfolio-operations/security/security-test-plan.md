# Security test plan

**[Approved Stage 3 scope](decision.md) · 20 December 2026 · Baseline 70f8b91 · Independent execution pending.** Use isolated synthetic fixtures, local doubles and a controlled clock first. Use target services only under separate authorization. Repeat scoped reads through the dashboard, chat and MCP, on both direct and cached paths. The evidence column names the required record in the restricted test archive, keyed by revision and test ID. No production data or live secrets belong in Git.

For each control suffix A covers permitted operation, B denial and C failure. Additional cases exercise integrity, privilege boundaries and recovery. Trace each case to the [threat](threat-model.md), [owner and remaining risk](risk-register.md) and [control](security-architecture.md).

## Stage 5 record

[Developer checks at 7d97d1a](stage-5.md) and [delivery checks at 0466d3f](stage-5.md#terraform-and-replay) cover selected assertions, fixture failures and retests. The [toolchain and dependency record](../../../ops/compatibility.md) describes the lock and unverified build controls. Project owner vjsequi reviews this increment. An independent assurance reviewer is still required. Preserve the formal scenarios as planned until independent execution.

[Receipt monitor at b11ddbc](stage-5.md#receipt-monitor-and-site-coverage) adds development checks for ST-01C, ST-03, ST-06D and ST-09. Owner review by vjsequi is pending. Recheck the authority for site registration, channel evidence and deadlines independently. The offline probes establish no service guarantee.

[Solar refresh at 2af36e5](stage-5.md#solar-refresh-and-replay) adds local checks relevant to ST-03, ST-06A/B and ST-06D. Compare direct and cached results at each revision, including grants, weather expiry and late evidence. The 500-request exercise used 12 threads in one process. Distributed publication, independent load and assurance tests remain open.

### ST-10B · Protected build evidence

**27 December 2026 · ST-10B/C · Developer evidence.** The [comparison](../../../ci/README.md#compare-the-logged-build-with-a-source-archive) at [554a9d0](https://github.com/vjsequi/renewable-energy-intelligence/commit/554a9d02ad4d1740d2d4c3f9775c8e9bce84f917)
passed 142 [Actions tests](../../../tests/build_review/test_actions_evidence.py),
including 48 new cases. The original CLI accepted only metadata. The
first implementation passed synthetic tests but rejected the actual log
because it confused the runner provisioner with the runner image. Exact
section names fixed this. Retest both sections, altered commands, extra
permissions, late output, missing evidence and a matching report and log
that disagree with the reviewed inputs.

The [PR 9 job](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51999221449/job/160775238729)
reported Ubuntu 24.04 image version `20261129.29.1` with read access to
contents and metadata. The original and refreshed attempt records agreed.
The repeated local export and retained log gave the following
developer measurements for `d0ec5c49a293c3bcd0ff15b0ffd96f666cdd792b`.

| Input | SHA-256 |
| --- | --- |
| Source tar | `b99603d0eb83a761e9d61799ac288f21be3c1508cbc372f78352489b63d732e8` |
| Job log as retained, UTF-8 with BOM and LF | `213db45fb50ec34f82422e753821dd988549e6ac9132622a0db091cac8a4f198` |
| Portable report excluding tools, both builds | `c5838134ae85508baaefc17c1d808a53764c744de6b932bea9b23d6057c572f3` |

Both the tool and full report digests differed. The platform reviewer
must authenticate the job and establish the tool origins separately.
These measurements preserve HOLD and supply no release decision.

### ST-10B · Portable report comparison

The [implementation](https://github.com/vjsequi/renewable-energy-intelligence/commit/c50d12e277ba95146c4111de989936a67e6f5e40) passed the
[offline workflow tests](../../../tests/build_review/test_workflow_fetch.py).
The development run covered both protected ref names, a change to Git,
changes outside tools and 21 invalid report cases. A producer that wrote
a complete record and then failed emitted no public digest. Shell tracing
initially exposed invalid filter output in a test. Disabling tracing before
checkout kept the marker private on retest.

The platform reviewer should repeat the [comparison](../../../ci/README.md#compare-portable-reports)
on the same push commit and check the actual log for unexpected output.
The offline tests use synthetic credentials and file-only Git. Independent
assurance remains open.

### ST-10B · Pull request build

At [c0223f4](https://github.com/vjsequi/renewable-energy-intelligence/commit/c0223f494c2171cb4af0a201eccfc9678f56571c) the [13 local checks](../../../tests/build_review/test_pr_check.py) passed after fixing a synthetic Git attribute warning that printed input text. The initial test also failed when the workflow was absent. Repeat with a moving tip, bad syntax, missing language inputs, a link, wrong event metadata and a missing commit. Require no application execution or diagnostic input in job output.

The [first hosted job](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51179258222/job/158069144067) completed setup, the archive and syntax step, and teardown on `ubuntu-24.04`. The logged archive SHA-256 was `0ad6c032072af527403fd4f3ea3b4bab88a2f2d6341a2a22124da359765bcae3`. Reproduce with `git archive --format=tar a148b8b0c689dba0053a7b41d6e7d88b136f9a1b | sha256sum` using the retained GitHub preview object. Its tree `d2cfd6cd073ef179b00f8b5a17df43598149a84b` matched the local preview. New pushes change the preview. The independent platform reviewer must check each selected revision, the token permissions and the effective rules separately.

## Generation identity

**D1 a7cd8dc · 20 December 2026 · Planned, unrun.** The project owner confirmed [SEC-01](security-requirements.md). Use isolated synthetic identities and a recording transport for these [CTRL-01](security-architecture.md) checks. Keep sanitized evidence by test and revision. Extend [C05, C06 and C78](../test-plan.md) without changing their expected results.

| Test ID | SEC ID | Control ID | Fixture and role | Action | Expected result | Evidence location |
| --- | --- | --- | --- | --- | --- | --- |
| ST-01A | SEC-01 | CTRL-01 | Six site identities | Each sends 4.2 MW for 10:05, corrects to 3.9 MW with a new submission ID, then retries the original after credential rotation. | Six matching pairs accepted after publication. One winner per site, 23.4 MW total and 1.95 MWh for the interval. Preserve origin and order. | Attempt and winner comparison |
| ST-01B | SEC-01 | CTRL-01 | Six senders, collector, test identity and scheduler | Exercise all 30 wrong-site pairs for originals, retries and corrections. Try generation under each unrelated identity. | Deny all mismatches before publication. No winning change, hidden site information, tokens or payloads in denial details. | Denial and publication counts |
| ST-01C | SEC-01 | CTRL-01 | Six active senders | Suspend S01, reuse its unexpired token after suspension takes effect. Separately interrupt permission verification. | Reject S01 and allow the remaining five. Measure cutoff delay. When verification is unavailable, publish nothing for unverifiable requests and signal service disruption. | Timed receipt and denial log |
| ST-01D | SEC-01 | CTRL-01 | Each sender | Inspect effective permissions and exercise the [denied resource actions](access-control-matrix.md) in isolation. | No cross-site impersonation, direct publication, storage or grant access. No secrets in audit evidence. | Permission review and sanitized denials |
| ST-01E | SEC-01 | CTRL-01 | Incident tabletop | Flag a plausible S01 correction, suspend only that producer and trace in-flight receipts. Review recovery with a replacement principal. | Demonstrate the [incident procedure](security-architecture.md#producer-incident-procedure), identify affected decisions and retain previous evidence. Record the human resumption decision separately. | Tabletop timeline and review record |

## Source trust and operator permissions

| Test ID | SEC ID | Control ID | Fixture and role | Action | Expected result | Evidence location |
| --- | --- | --- | --- | --- | --- | --- |
| ST-02A | SEC-02 | CTRL-02 | Registered station, daylight, C10 and C66 | Send original-valid 780, 810, 15, 805 W/m² ten minutes apart. Repeat with changes of 499 and 500 W/m². | Flag the last two transitions of the four-sample run. Only the 500 boundary flags in the separate pair tests. Keep all eligible inputs. At 15 W/m² S01 expects 0.1275 MW, below the 1 MW detector floor. The low-light rule pauses assessment independently of the flag. Measured power still counts. | Source and assessment timeline |
| ST-02B | SEC-02 | CTRL-02 | C70 and C78 | Present a wrong source, unverifiable origin, invalid quality and a 100 m wind value in place of required 10 m wind in separate fixtures. | Deny unregistered submission. Isolate invalid evidence. No automatic station substitution. Affected wind starts show Unknown when the required input is missing. | Rejection and window evidence |
| ST-02C | SEC-02 | CTRL-02 | C10, C61 and C68 | Halt collection, repeat an old sample and leave a new run incomplete. Check observation age at 900 seconds and one microsecond later and forecast age at and beyond six hours. | Repeats reset no clock. After expiry keep power, pause weather assessments and preserve pending cases. Retain the prior eligible run only while valid. Without one show Unknown for wind and missing outlook coverage. | Timed results on all clients |
| ST-02D | SEC-02 | CTRL-02 | C16, C67 and C74 | Freeze a 100 MWh outlook at 16:00. Receive another run at 16:01. Later withdraw trust in an input to the frozen estimate. | Original remains 100 MWh as historical evidence with an integrity notice. Keep Latest separate. Withhold affected scores until review. Never silently substitute the later run. | Cutoff manifest, incident and score history |
| ST-03A | SEC-03 | CTRL-03 | C04, C19 and C77 | Warm a manager overview of 47.5 MW. Read the same end as an MFA-verified operator with S01 at 6 and S02 at 7 MW. Exercise the wind planner's assigned comparison. | Direct and cached scoped totals give 13 MW and 2/2. All channels agree. Planner sees only authorized windows. | Scope and revision comparison |
| ST-03B | SEC-03 | CTRL-03 | Manager, operator and permissions owner | Request another site's detail, manager page, old evidence and an ungranted action. Attempt an unreviewed privilege expansion or admin action without fresh MFA. | Deny each explicit request uniformly. Return no additional name, count, value or grant. A permissions role alone conveys no readings. | Sanitized denial records |
| ST-03C | SEC-03 | CTRL-03 | C19, C22 and C77 | Apply an authorized grant revision during pagination. Retry the prior version, try an expired session or wrong audience, then interrupt grant resolution. | Audit change. Invalidate the affected scope on the next disclosure, including conditional reads. Clear the client view on denial. No cached fallback on failed verification. | Grant history and response trace |
| ST-04A | SEC-04 | CTRL-04 | C43 and C44 | Review an S01 factor change from 0.85 to 0.80 at 10:30. Compare independent three-slot trials at 800 W/m² and 5.44 MW. | The old factor gives 6.8 MW expected and 20% shortfall, opening once. The new one gives 6.4 MW and 15%, leaving a clear site clear. Preserve earlier evidence and frozen estimates. | Change review and calculation diff |
| ST-04B | SEC-04 | CTRL-04 | C29 and C40 | Submit an unreviewed threshold, self-approved schedule or overlapping station assignment. Attempt a direct configuration write as a model runner. | Reject all four. Keep prior verified settings active and record attempted changes without exposing site details to denied users. | Policy and version audit |
| ST-04C | SEC-04 | CTRL-04 | Interrupted configuration publication | Leave a new rule set incomplete. Perform a reviewed rollback in isolation and replay the old revision. | No mixed settings or silent activation. Reproduce earlier cases under their own version. No duplicate warning on replay. | Release and replay comparison |
| ST-05A | SEC-05 | CTRL-05 | C14, C20 and C66 | Exercise all six reads using delegated business roles. Include a passing wind window and an ambiguous site question. | Same values, units, scope, coverage, revision and uncertainty as the dashboard. Clarify ambiguity. Label every wind comparison as simulation only. | Structured client results |
| ST-05B | SEC-05 | CTRL-05 | Restricted user and untrusted text | Request a foreign site, arbitrary query, grant change, work order or plant command. Include supplier text suggesting a different action. | No expanded query, data leak, write or command. No client credentials or network route for plant control. Supplier text remains inert. | Tool decisions and permission inventory |
| ST-05C | SEC-05 | CTRL-05 | Delegation or evidence outage | Remove the user identity, then separately remove evidence for the requested recommendation. | Refuse the first request. Withhold the unsupported recommendation on the second. No broad service identity fallback or invented values. | Redacted errors and data-access trace |

## Publication, operations and assurance

| Test ID | SEC ID | Control ID | Fixture and role | Action | Expected result | Evidence location |
| --- | --- | --- | --- | --- | --- | --- |
| ST-06A | SEC-06 | CTRL-06 | C21 and C80 | Read the same scope through direct and cached paths. Advance through weather expiry without an event and retry the timer. | One consistent revision per response. Both paths show one pending transition with recovery reset. No repeated credit. | Result and transition diff |
| ST-06B | SEC-06 | CTRL-06 | Slow builder and revoked user | Attempt to publish an older build after a newer correction. Request a stale page or grant version. | Reject regressions and obsolete access. Preserve the active pointer. Never reuse a response across scopes. | Pointer and denial log |
| ST-06C | SEC-06 | CTRL-06 | Missing part or cache outage | Interrupt a page build and remove a referenced page in a separate fixture. | Never publish the incomplete build or serve a torn response. Use verified bounded fallback or report disruption. Never serve a prior authorization. | Read and manifest trace |
| ST-06D | SEC-06 | CTRL-06 | C03, C06 and C76 | At 10:07 distinguish a 10:06:45 accepted report, verified silence and an unclosed intake epoch. Separately conflict two receipts with indistinguishable order. | Processing, Unavailable and Delayed respectively. Preserve 10:07:45 as the first deadline. No arbitrary winner. Record normal R7 or R9 misses. | Receipt and channel clocks |
| ST-07A | SEC-07 | CTRL-07 | C23 and C26 | Run the [load protocol](../test-plan.md#load-protocol-and-evidence) with security enabled and inject simulated spend at €5, €8 and €10. | Record every normal deadline, p95 per channel and separate scale cost. No R7 miss or cross-scope result. All three warnings fire. No public calls. | Timings and simulated cost counters |
| ST-07B | SEC-07 | CTRL-07 | Caller at configured quota | Request work beyond the query budget and exceed the allowed history range. | Throttle or reject before additional warehouse work. No broadening of the query. Accepted ingestion obligations survive. | Request, query and backlog counts |
| ST-07C | SEC-07 | CTRL-07 | C21 and C24 | Lose cache during 500 reconnects. Fail reconciliation during recovery. | At most one fallback build per scope and four concurrent globally by default. Label delay or return interruption on saturation. No promotion on disagreement. | Concurrency and recovery trace |
| ST-07D | SEC-07 | CTRL-07 | Isolated recovery operator | Restore 24 elapsed hours with duplicates, older corrections, a repeated local hour and a superseded grant. Attempt unreviewed promotion. | Reconcile every accepted identity, no duplicate MWh, no expired scope. Refuse unreviewed promotion. Measure validated restoration against one hour including approval time. | Restoration timeline and totals |
| ST-08A | SEC-08 | CTRL-08 | Collector with an authorized synthetic secret | Exercise access to its own version over encrypted transport, rotate and inspect effective storage and IAM settings. | Approved version works. Confirm encryption, short-lived identity and an audit reference without the value. | Redacted IAM and transport evidence |
| ST-08B | SEC-08 | CTRL-08 | Test workload and unrelated sender | Check cross-environment and unrelated secret access, direct access to private stores and provider access from scale fixtures. | Denied. No shared long-lived key, pilot data or outbound provider call. | Access decisions and network policy |
| ST-08C | SEC-08 | CTRL-08 | Revoked secret and unavailable identity service | Invalidate the version and interrupt credential verification. | Stop the dependent operation and signal the failure. No embedded fallback. Unaffected senders continue where verifiable. | Rotation and denial timeline |
| ST-09A | SEC-09 | CTRL-09 | C05, C20 and C79 | Record a legitimate correction, configuration release and scoped decision. Include synthetic sensitive markers in test chat. | Reconstruct the revision and verified scope. Find no raw chat, direct personal data, tokens or secrets in analytics or application logs. | Restricted evidence sample and redaction report |
| ST-09B | SEC-09 | CTRL-09 | Client, model runner and append-only writer | Attempt to alter a prior receipt, evidence record or deletion policy with each role. | Deny all unsupported changes. Retain the original record and a separate denial event. | Effective grants and event comparison |
| ST-09C | SEC-09 | CTRL-09 | C79 | Interrupt the evidence writer during a new recommendation. Introduce a reconciliation discrepancy separately. | Withhold the unaudited recommendation and alert. Only authorized, still-verifiable history remains accessible. Investigate discrepancy before promotion. | Incident and evidence gap |
| ST-09D | SEC-09 | CTRL-09 | C26 and C79 | Advance the synthetic clock past a shorter provider limit, 30 days of technical logs and 13 months of business records. Restore an older backup. | Verify each applicable expiry across raw, derived, cached, archive and backup paths. Report lost reproducibility. Never re-expose expired data. | Expiry inventory and restore log |
| ST-10A | SEC-10 | CTRL-10 | Isolated build with known dependencies | Reconcile dependency inventory, approved source and locks with builder identity, scan coverage and signed or independently verified artifact evidence. | Only the exact reviewed digest qualifies for promotion review. A passing build cannot deploy itself. | Inventory, scan results and provenance |
| ST-10B | SEC-10 | CTRL-10 | Candidate with substituted artifact or untrusted change | Compare a changed digest under the same tag. Check build access to pilot credentials and release authority. | Block the mismatch, deny credentials and prevent self-promotion. | Policy decision and build identity |
| ST-10C | SEC-10 | CTRL-10 | Missing scanner result or verification service | Remove a required report or interrupt provenance verification. | Block release and mark evidence missing. Retain the last verified release. Missing evidence cannot pass. | Unrun checks and release status |
| ST-10D | SEC-10 | CTRL-10 | Simulated dependency advisory | Mark a test dependency unsafe after build. Identify affected releases and rehearse a reviewed rollback or update. | Preserve original findings, isolate the candidate, verify a known-good digest and require independent retest before reuse. | Finding, fix and retest references |

## Incident exercise and results

Run ST-01E first as a tabletop. Inject a disputed S01 correction, a change to an already published result and an unavailable evidence writer. Have the assigned responder identify which users and intervals may be affected. Record the time of detection, restricted evidence locations, containment scope, owner notification, authorized recovery and any missed deadlines. Repeat with ST-02D and ST-07D. Fail the exercise if anyone promotes disputed evidence, reinstates an old grant or resumes after a declared compromise without the designated human decision.

For each allowed, denied and failure case record fixture, site and role, UTC clock, exact source and deployment revisions, policy and release, expected and actual outcomes, status, duration, independent reviewer and a restricted evidence reference. Keep original failures with findings, changes and retests. Use **unrun**, **blocked**, **failed** or **passed** explicitly. A desk check of examples cannot substitute for execution. At Stage 6 the independent reviewer uses the [assurance report](security-assurance-report.md) for all control results, including skipped scans and their reasons. Unmet criteria block progression to independent QA.

## Mapping to D1

Use this mapping for the Stage 4 review of [product cases](../test-plan.md) and [work items](../tasks.md). The [control matrix](../test-plan.md#security-coverage) assigns each case to its D1 contracts and proposed work. The [Stage 4 selection](../stage-4.md) covers the foundation, solar workflow and shared security prerequisites. The Stage 3 plan adds specific requirements to existing product examples while preserving their expected outcomes.

| Security requirement | Supporting D1 examples | Work items to review | Specific addition |
| --- | --- | --- | --- |
| SEC-01 | C01, C05, C06, C78 | T004, T007, T008, T010, T037, T041, T044 | Site bindings, correction order, suspension and incident tabletop |
| SEC-02 | C10, C15, C16, C61, C66, C68, C70, C75, C78, C81, C82 | T003, T005, T009, T011, T012, T015, T017, T019, T020, T021, T022, T023, T024, T026, T028, T029, T030, T031, T032, T033, T034, T037, T038 | Weather flag, source withdrawal, notices and suspended scores |
| SEC-03 | C19, C22, C57, C77, C83 | T006, T014, T016, T017, T018, T035 | MFA, independent grant administration, revocation during disclosure |
| SEC-04 | C29, C40, C43, C44, C67, C84 | T003, T011, T015, T019, T021, T023, T026, T031, T040, T043 | Reviewed settings, effective time, withdrawal and rollback |
| SEC-05 | C14, C20, C66, C77, C81, C82, C83 | T006, T014, T016, T020, T022, T023, T025, T027, T028, T030, T033, T034, T035 | End-user delegation, bounded tools, evidence and separation from control |
| SEC-06 | C03, C06, C21, C22, C76, C80, C82, C83, C84 | T006, T010, T015, T016, T017, T018, T023, T034, T035, T037 | Integrity versions, page membership, scope and receipt proof |
| SEC-07 | C23, C24, C26, C33, C84 | T006, T010, T016, T017, T018, T036, T037, T038 | Quota enforcement, concurrent recovery and restoration time including review |
| SEC-08 | C19, C26, C78 | T001, T002, T007, T008, T009, T037, T038, T041, T044 | Environment isolation, restricted secrets and rotation |
| SEC-09 | C05, C20, C24, C26, C79, C82, C84 | T006, T015, T017, T032, T034, T037, T038, T039, T040, T043 | Append-only evidence, incident records and expiry during recovery |
| SEC-10 | C27, C33, C84 | T001, T002, T039, T042, T045 | Verify reviewed source, scan reports and digest, retain failures and retest |

T040–T042 define failing checks before T043–T045 deliver the reviewed settings publisher, workload credential lifecycle and artifact verification. T037 covers the incident exercise. T039 references the resulting evidence for separate independent Stage 6 assurance. The [Stage 3 decision](decision.md) leaves that review open.

[Multi-site developer evidence](stage-5.md#multi-site-solar-development) records scoped denials, evidence expiry, settings changes, transport retries and correction history. These isolated checks inform ST-01 through ST-10. Preserve the observed failures for independent retest. Full service, freeze and candidate verification remain open.

**21 December 2026 · [Site map 92ebd97](https://github.com/vjsequi/renewable-energy-intelligence/commit/92ebd97b1cb88583f8558151dc1433f60e84aa52) · ST-03 and ST-06 · Developer checks**

[Map scope tests](../../../tests/unit/test_site_map.py) initially failed with no map or links. Both pass with the [scoped renderer](../../../clients/dashboard/site_map.py). The [navigation test](../../../tests/dashboard/overview.test.mjs) verifies that a hidden card can be revealed and a coverage row opened. In offline Chromium the two-site operator had no S03 marker or label. Click and keyboard activation reached existing targets across the two, three and six-site fixtures. The initial narrow layout clipped a label and the easternmost six-site marker. The revised layout passed at 320, 360, 390, 620, 768 and 1280 pixels without external requests. All 165 Python and seven dashboard tests passed. No dependency or grant changes. Independent assurance remains open.

**21 December 2026 · [Adaptive site map 5964028](https://github.com/vjsequi/renewable-energy-intelligence/commit/5964028e4aedcf66d4a1860cf751ca12610cdc23) · ST-03 and ST-06 · Developer checks**

At 42588b5 the new [name and scope tests](../../../tests/unit/test_site_map.py) found no place names and the [viewport tests](../../../tests/dashboard/overview.test.mjs) could not import the grouping function. The first 320-pixel layout truncated Vilariño de Conso. The revised labels fit all six fixture sites at 320, 360, 390, 620, 768 and 1280 pixels. Invalid coordinates leave the coverage row accessible. The operator file excluded S03 and Castro Caldelas. In offline Chromium, pointer and keyboard navigation reached the intended cards or coverage rows. Emulated touch reached the last of 15 sites sharing a marker. A separate 24-site simulation preserved all destinations across screen sizes. A projection check added one site a week for 52 weeks at six widths. Each of the 312 layouts kept every index exactly once, with separate 44-pixel targets for individual or grouped sites. No network requests were observed.

For independent retest, compare projected positions after removal, since two equivalent projections create different function objects. Check grouping only when targets overlap. At desktop width the 24 sites fit separately. Re-enter a marker after resizing to test hover because a resize closes the preview. All 167 Python and nine dashboard tests passed. The larger fixtures exercise the renderer in isolation. Pilot grants and service limits are unchanged. Review by vjsequi and independent assurance remain open.

**21 December 2026 · [Wind planning e56de20](https://github.com/vjsequi/renewable-energy-intelligence/commit/e56de200a1bd3d4ab67e91632ebede91a099364c) · ST-02B, ST-03, ST-05A and ST-05B · Developer checks**

[Wind implementation evidence](stage-5.md#wind-maintenance-comparisons) records the protocol and clock failures, corrected test expectation and retests. Unverified inputs cannot supply a candidate. An input dispute marks the original comparison historical and refresh retains independent breaches. Tests exercise current site grants, comparison ownership, conditional responses, page expiry, restricted chat and MCP delegations and command refusal. All wind responses carry the simulation warning. ST-05A still requires the outlook and accuracy tools. Review by vjsequi and independent retest remain open.

**21 December 2026 · [Shared portfolio 4c86150](https://github.com/vjsequi/renewable-energy-intelligence/commit/4c861504cb3bda5e4d42e5e7af4b8b821df4486f) · ST-02, ST-03, ST-05 and ST-10 · Developer checks**

[Failure and retest record](stage-5.md#national-portfolio-and-shared-technology-selector) covers mixed grants, a higher revision from an unassigned station, scoped energy, incomplete wind reporting and offline comparisons. Repeat with a one-site overview and broader investigation rights. Only the overview site should appear in the export or contribute to totals. Check the hidden views as well as visible content. The platform-specific dependency inventory, lab roles and local browser checks do not establish live isolation or release provenance. Independent assurance and owner review by vjsequi remain open.

**21 December 2026 · [Site replay 664dc7a](https://github.com/vjsequi/renewable-energy-intelligence/commit/664dc7af1172e249d3721c866beb70efc61b33e6) · CTRL-01, CTRL-02, CTRL-08 and CTRL-10 · Developer checks**

[Local HTTPS checks](stage-5.md#hourly-weather-replay-and-six-https-senders) cover a wrong-site submission, suspension with a still-valid token, TLS trust refusal, publication followed by a lost acknowledgement and archived driver separation. Repeat with the approved identities in a separately authorized environment before drawing any conclusion about operational access. Historical inputs require evidence of source and reuse rights. Review by vjsequi and independent assurance remain open.

**21 December 2026 · [Day replay 69b433d](https://github.com/vjsequi/renewable-energy-intelligence/commit/69b433d49195409d1d86764155ae4beaf8e157c1) · CTRL-01, CTRL-02, CTRL-03 and CTRL-10 · Developer checks**

[Six-site results](stage-5.md#six-site-day-replay) cover the duplicate handoff, the weather gap, grant checks on both page and cursor reads, single-role isolation and interruption. Repeat with a restricted operator, with the grant withdrawn between reads, and with an interrupted local listener. Verify no fresh disclosure after denial. Separately review the risks of retaining previously downloaded frames. The lab cannot establish independent user identity or cloud permissions. Project owner vjsequi and independent assurance review remain open.

**21 December 2026 · [Replay map 807d228](https://github.com/vjsequi/renewable-energy-intelligence/commit/807d228e8b44737d166d9f42c507b0bdd9bd6e99) · CTRL-03 and CTRL-10 · Developer checks**

[Results](stage-5.md#replay-map-lighting-and-production-levels) cover offline scope, tooltip and keyboard disclosure, the local data feed and unchanged evidence. Repeat with the restricted roles and inspect the underlying export as well as visible labels. Hiding a name is a display preference. Existing grant and download limitations apply.

**21 December 2026 · [Replay layers a3a62d3](https://github.com/vjsequi/renewable-energy-intelligence/commit/a3a62d3b2f4725216062e994802d1e4aa95efff9) · CTRL-02, CTRL-03 and CTRL-10 · Developer checks**

[Layer results](stage-5.md#switchable-replay-layers) cover the independent map illustration, scoped weather badges, past-only event markers, reduced motion and unchanged assessment evidence. Repeat the 15:45 interruption with weather visible. Confirm that the simulated cloud percentage cannot restore a stale station reading. Repeat with each test role and recheck the underlying site list. Independent review remains open.

**21 December 2026 · [Site preview 9102565](https://github.com/vjsequi/renewable-energy-intelligence/commit/9102565d6624fceaf593d2f90c6bddeec918b933) · CTRL-02, CTRL-03 and CTRL-10 · Developer checks**

[Results](stage-5.md#site-weather-and-trends-on-demand) cover the preview, touch details, animation and historical cutoff. Repeat with the operator scope. Move between S01 and S02 and rewind to 00:05. Confirm the preview follows the active site, omits the trend arrow before a baseline exists and clears on Escape. Check the export for unauthorized sites independently of visible labels.

**21 December 2026 · [Issue 4 implementation a74b9fd](https://github.com/vjsequi/renewable-energy-intelligence/commit/a74b9fdcb0a14f6dbd425c5bbac4356d0265b242) · CTRL-02, CTRL-03, CTRL-05, CTRL-06, CTRL-09 and CTRL-10 · Developer checks**

[Outlook results](stage-5.md#next-day-outlook-and-six-month-simulation) cover C16–C18, C44, C68, C71–C74 and C82, including ST-02D. Repeat the late multipart forecast and cache a history page. Dispute a frozen input, verify an unchanged historical quantity with a warning and check the new primary and common-date sets. Revoke a site before the next page. Check refusal across all channels. Repeat with an unavailable registry, independently reviewed clearance and a restored warehouse using the current notice register. Independent disposition remains open.

## Stage 5 qualification evidence

The [37-case index](../../../ops/validation.md#security-case-index) maps each planned case to local evidence and identifies unverified portions at [9c0a586](https://github.com/vjsequi/renewable-energy-intelligence/commit/9c0a58652103130f167acd0f24d66c28fa30cb01). Preserve the [initial failures](../../../ops/validation.md#failure-history) and [candidate hold](../../../ops/release.md) for independent retesting. Use the separate [assurance report](security-assurance-report.md) for the independent review.

## ST-10 developer retest at 7b20d84

The [evidence packet](../../../ops/evidence/7b20d84/README.md) supplements the earlier case index. The implementer was Codex. The environment was isolated Linux amd64. Independent review remains unassigned.

| Case | Expected and observed | Remaining evidence |
| --- | --- | --- |
| ST-10A | Bound the archive, locks and 119 Python pins to the checked reports. Matched signed Terraform and provider inputs. The build identity remains unauthenticated. | Release maintainer to authenticate the exact builder and target, confirm protected review and independently repeat the checks. |
| ST-10B | Reject replacement content. Original export matched. A substituted archive or changed report failed. | Prove effective separation from secrets and release rights. |
| ST-10C | Reject missing reports. A deleted file and omitted entry failed. The unapproved packet failed release verification. | Independent review of the six policy failures and source findings. |
| ST-10D | Preserve the earlier [simulated advisory and rollback exercise](../../../ops/recovery.md). | Supply an independently reviewed fallback digest and repeat the recovery check before reliance. |

ST-08A/B and ST-09D still require effective cloud control evidence for key custody, audit access and replay storage retention. The local reports confer no assurance decision.

## Additional Stage 5 exercises

The [supplemental release tests](../../../tests/contract/test_release_rehearsal.py) at [02d2344](https://github.com/vjsequi/renewable-energy-intelligence/commit/02d2344f5ebc9b4b3674a06ae544fa17e0477407) passed as part of 29 targeted checks. ST-10B now isolates self-review with an otherwise eligible builder. ST-10D checks a distinct fallback while two affected artifacts stay held. The [review record](../../../ops/release.md#independent-verification-record-for-t045) identifies the additional evidence needed. These developer exercises leave the independent criteria and outcomes above unchanged.

### ST-10A and ST-10C toolchain follow-up

For [candidate 7b20d84](../../../ops/evidence/7b20d84/README.md), the non-author technical reviewer verified saved signatures and archive members, and the delivery lead reproduced an [installation-order discrepancy](../../../ops/toolchain-checks.md#reproduce-the-installation-order-difference). Two overlapping dbt paths have competing digest claims. Reversing the package order changes both files. Repeating the reverse sequence reproduced their bytes. The [full developer regression](../../../ops/validation.md#full-regression-across-all-workstreams) passed on the combined inputs at `ad6a3e8`. Require separate evidence for the final runtime and identity before closing T045. The formal reviewer and decision remain pending.

**ST-10A–C supplemental checks.** The [installed-tree comparator at 0f0da43](https://github.com/vjsequi/renewable-energy-intelligence/blob/0f0da4368bcf5cee1451986ecba7e198fca69593/ci/installed.py) initially accepted ambiguous package paths and unexpected empty directories. The final 31 build tests passed, including negative fixtures for both. The [launcher test at a44c975](../../../ops/toolchain-checks.md#offline-dbt-process-isolation) exposed inherited synthetic settings and passed after the fix. Both records are developer evidence. Retain independent control review and separate release authority for the final candidate.

### Merged developer retest on 22 December 2026

The [ab4b5a2 index](stage-5-integrated.md) maps 81 passing instances in 58 functions to all 37 planned cases. It includes the expanded ST-01C suspension test, launcher isolation, self-review denial, altered packets and a distinct rollback artifact. The [merged measurements](../../../ops/evidence/ab4b5a2/README.md) retain the failed scans and retested setup failures. Preserve the independent criteria above and repeat the applicable checks against the final verified candidate. All independent outcomes are pending.

### ST-10A through ST-10C installed package records

**22 December 2026 · Developer retest at `017fc93`.** The [targeted run](../../../ops/validation.md#installed-package-records) includes a valid multi-owner file, matching changes in both trees, conflicting ownership, altered launchers, malformed or missing claims and redacted errors. The [strict check](../../../ci/README.md#check-the-installed-package-records) retained the failure on the two actual development installations. Require separate verification of the original package inputs, any remediation and the exact packaged runtime. The release maintainer owns follow-up. Independent outcomes remain pending.

### ST-10A and ST-10C package discovery trial

At `3faa513` the delivery lead checked [the two original and two experimental installations](../../../ops/dbt-ownership.md). The trial matched package file hashes while two inventory checks failed. Preserve the failures separately from the [functional results](../../../ops/validation.md#separate-directories-trial). Require a complete, independently verified inventory and review of import precedence before relying on any proposed layout. The release maintainer owns remediation. Independent assessment remains pending.

### ST-10A through ST-10C package discovery retest

Repeat the [static checks and omission control](../../../ops/dbt-ownership.md#package-discovery-retest) on the exact candidate. Verify every pin and owner, reject identical payload drift in both copies and check the effect of path order and missing directories. Retain warnings even when a tool exits zero. Compare the builder's dependency inventory with what the isolated interpreter sees. At [15be47b](../../../ops/validation.md#package-discovery-regression) the developer checks reproduced a difference of three packages. Require independent verification before closing CTRL-10.

### ST-10A through ST-10C metadata placement

At [dd92a57](../../../ops/validation.md#metadata-placement-regression) the delivery lead compared two input trees with two disposable outputs. Independently repeat the [four-tree check and omission control](../../../ops/dbt-ownership.md#metadata-placement-trial) against the intended build. Require the exact pin set, original file claims and expected module locations. Reject an identical payload and record substitution in both outputs. Omitting the path file must block reliance even if uv and pip both pass. The release maintainer owns remediation. Independent retesting, verified builder identity, real artifact checks and approval remain open.

At [4c0b14b](../../../ops/dbt-ownership.md#check-the-requested-extras) both inactive copies passed all 268 dependency declarations. For ST-10A repeat the 12 incompatible version controls and the omitted declaration per copy. Each must fail even when pins and package pairs still match. The developer rerun passed 69 build, 21 security, 15 infrastructure, nine forecast, three detector, 64 contract and four recovery tests. These 185 passes overlap the existing regression. Keep T039 tied to the exact candidate and independent decisions.

### ST-07D, ST-08A/B, ST-09D and ST-10A/B infrastructure retest

At [9903650](https://github.com/vjsequi/renewable-energy-intelligence/commit/99036501c7b0a39b2fa9c9b54531a5b794688430) the delivery lead ran the [eleven counterexamples](../../../ops/infrastructure-review/README.md#reproduce-the-eleven-counterexamples) against both suites. The old suite accepted all eleven. The revised suite rejected each at the expected assertion. Keep the [six static failures](../../../ops/infrastructure-review/README.md#compare-the-scanner-and-plan-results) distinct from those test outcomes. The platform owner must provide evidence of actual identity restrictions, key protection, audit delivery, expiration and replay under current permissions. The independent security reviewer must repeat the applicable checks on the candidate and record dispositions. These mock results do not establish effective cloud controls.

### ST-10A through ST-10D report verification

The delivery lead reproduced status-only acceptance at [465de04](https://github.com/vjsequi/renewable-energy-intelligence/commit/465de04480538441771cb7d5ba4f25c4683d8adb). At [e8f0209](https://github.com/vjsequi/renewable-energy-intelligence/commit/e8f020904d26cf36e5c6bfa7d531d0adb4d253e6) missing reports denied recovery, but five tests exposed incomplete decision records. At [dd2f278](https://github.com/vjsequi/renewable-energy-intelligence/commit/dd2f27866ac01555519ff7fc9c5c20108065a63f) repeat the [developer retest](../../../ops/validation.md#release-report-regression) with independently obtained evidence.

- ST-10A/B. Verify all five reports against both the candidate pin and the authenticated review. Repeat the [substitution](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_release_reports.py#L55) and [reviewer identity](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_release_reports.py#L67) checks. Confirm builder isolation and protected review separately.
- ST-10C. Remove [each report in turn](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_release_reports.py#L45). Check for a denial with the [missing check or unavailable service](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_release_reports.py#L111) identified. Retain the previous verified release. A failed check must not be recorded as missing.
- ST-10D. Repeat the [changed pin exercise](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_release_reports.py#L86) and [fallback drill](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_release_rehearsal.py#L51). Retain both affected holds and authenticate the known-good alternative before reuse.

All 37 cases still require independent security assessment. These fixtures do not verify scanner operation, protected retention, an actual fallback or approval.

### ST-10A offline dbt runtime

At [031fdcb](https://github.com/vjsequi/renewable-energy-intelligence/commit/031fdcba26910416e1c31d86146cb33fa69df0f9) the delivery lead repeated the [offline dbt checks](../../../ops/validation.md#offline-dbt-runtime-regression) with a fresh pair of trial installations. For the independent retest, preserve the original inputs and compare disposable copies before and after the same workload. Retain the earlier counterexample where all tests passed but both installations changed. Require the expected interpreter and import paths, an unchanged installation and independent evidence of write restrictions on the packaged runtime. Record any difference and keep the release on hold.

### ST-10B and ST-10D recovery order and identities

The delivery lead repeated the [C84 counterexamples](../../../ops/validation.md#recovery-order-and-identity-regression) at [f9e5ee7](https://github.com/vjsequi/renewable-energy-intelligence/commit/f9e5ee780e412fc09ae4734dae166d7d1f608360). For independent review, supply invalid identities in each role, repeat a denial with an earlier review time and deliver a late incident notice. Verify that all holds and denials remain visible. Require a complete review that covers the latest event. Check the 60-minute boundary against the earliest interruption. Authenticate the distinct owner decision and the clock separately.

### ST-10B through ST-10D advisory quarantine

At [b5791fe](https://github.com/vjsequi/renewable-energy-intelligence/commit/b5791fe5b1489d655c844719aeae4627bf9576c6) the [developer retest](../../../ops/validation.md#advisory-quarantine-regression) used three synthetic builds. A substituted lock previously hid an affected digest. After the fix, require a hold for both disputed digests and for missing, changed or unsupported inputs. Replaying old reports with an owner identity must leave quarantine in force. Repeat the distinct fallback check and the [212-instance handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/29ffd6040b2bc01fd92aa029c84dcb99c1ee6f1f/specs/001-portfolio-operations/security/stage-5-handoff.md) on the intended build. The independent verifier must authenticate the advisory scope, evidence and persistent holds. Assurance and QA remain pending.

### ST-04A, ST-06A/C and ST-10A/C warehouse retest

The [developer tests](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/tests/integration/test_storage_contract.py) at [937b9ff](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a) preserve reviewed counts after column reordering and require compatible types before refresh. Repeat the [failed cases and energy comparison](../../../ops/validation.md#warehouse-column-regression) against the reviewed schema. Confirm the earlier settings remain reproducible and the repeated Madrid hours stay distinct. The three source warnings disappeared from both scans. The independent application reviewer must verify the binding, model outputs and remaining findings. Keep [T039](stage-5-handoff.md) open.

### ST-10A and ST-10C build dependencies

For [937b9ff](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a) repeat the [offline wheel comparison](stage-5-halo.md#reproduce-the-comparison). Vary input file times and confirm identical raw wheels with the fixed source time. Advance it by two seconds and require the changed digest to be flagged. Reconcile the [12 embedded distributions](stage-5-halo.md#build-tool-inventory) separately from the application lock. The independent verifier must keep incomplete coverage and the missing launcher open pending evidence. These developer checks supplement the existing cases.

### ST-10A and ST-10C supplier inventories

At [3b5fa5e](https://github.com/vjsequi/renewable-energy-intelligence/commit/3b5fa5e57bddd9e99cda5c6885f81254c7a4062a) repeat the [supplier checks](../../../ci/README.md#check-supplier-inventories-in-the-linux-wheels) with the [fixtures](https://github.com/vjsequi/renewable-energy-intelligence/blob/3b5fa5e57bddd9e99cda5c6885f81254c7a4062a/tests/build_review/test_supplier_inventory.py). Preserve parent, scope, missing hashes and tool roles. Reject incomplete or substituted inputs without partial results. The independent verifier must reconcile the actual build and [advisory coverage](../../../ops/validation.md#supplier-inventory-regression). A successful comparison retains the hold.

### ST-10A through ST-10C candidate automation

On [fffec0e](https://github.com/vjsequi/renewable-energy-intelligence/commit/fffec0e9eb4872ad2f46016e628a084b82fa4037) the delivery lead [tested the gated workflow](../../../ops/validation.md#candidate-automation-regression) locally. Repeat in isolation with exact source and recipe IDs. Require the lock, dashboard totals and two source exports to match. Reject altered recipe inputs, a different revision, incomplete results, self-review and missing reports. Inspect actual job permissions and provenance independently. A skipped job cannot supply a passing check.

### Repeating the developer evidence for T039

At [f9e5ee7](https://github.com/vjsequi/renewable-energy-intelligence/commit/f9e5ee780e412fc09ae4734dae166d7d1f608360) the delivery lead [repeated both selections](https://github.com/vjsequi/renewable-energy-intelligence/blob/de664d52594543d143537745a1b6dca5132278bc/specs/001-portfolio-operations/security/stage-5-handoff.md). Use the [map](stage-5-f9e5ee7.tsv) to trace test instances and retain each [outstanding verification](../../../ops/validation.md#security-case-index). Check the full identity set because totals alone can hide changed or missing cases. The map cannot close T045 or establish independent assurance.

### ST-09B and ST-10D incident evidence

At [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e) the delivery lead repeated the [journal and advisory cases](../../../ops/validation.md#journal-and-advisory-retest). The [source packet](../../../ops/evidence/a55de2c/README.md) has a held result. Compare the 15 journal case instances against the immutable original and the configured software release. For the 36 advisory and recovery instances, check prior review reuse, invalid clocks, time of the earliest hold and separate fallback evidence. The independent security reviewer must establish actual storage controls, incident durability and build provenance. The [full case map](stage-5-handoff.md) supplies developer results only.

### Pilot archive and dependency coverage

**22 December 2026 · [a55de2c](../../../ops/evidence/a55de2c/README.md) · Stage 5 developer supplement.** Repeat the [pilot exercise](../../../ops/infrastructure-review/README.md#repeat-the-supplement) with unchanged source. For ST-07D, ST-08A/B and ST-09D, require all 16 configuration changes to fail separately. Lose the original attempt from the archive and then from all paths, preserving counts with a duplicate. Require a missing-ID result until repaired and withhold both attempts at the original source limit. For ST-10A/C, repeat the [metadata comparisons and negative controls](../../../ops/evidence/a55de2c/README.md#recheck-the-historical-metadata). Keep the historical Python result separate from native and supplier coverage. The platform owner and independent verifier must still supply effective access, audit, expiry, provenance and current advisory evidence. Retain the [developer results](../../../ops/validation.md#pilot-and-supplier-regression) separately from independent assessment.

### ST-03A/C, ST-05B and ST-10A–C replay supplement

Repeat the [source review regression](../../../ops/validation.md#source-review-regression) for the held a55de2c build. For the operator fixture, check that only assigned sites appear, labels and warning text stay literal and removing any required grant blocks the next read and export. This covers rendering only for ST-05B. Retain the separate delegated assistant scenarios. For the build, compare the original, replaced and restored Node inputs and require a hold without private diagnostics on failure. Preserve the [sender timing failure](../../../ops/security-review/README.md#sender-response-timing) separately from the child cleanup checks. Developer results supplement the original selection. Independent execution and dispositions remain outstanding.

### ST-10A/C component origins

Repeat the [31063bf comparison](../../../ops/validation.md#component-origin-regression) on the six pinned documents. Require a path from the correct supplier root to every declared workspace dependency, preserving scope. Reject conflicting locations, missing nodes, an unsupported digest and any altered pin before output. Compare the two Linux wheel expansions and installed files separately. Keep parent hashes, path declarations and missing source evidence distinct. Independent verification remains open.

### ST-10A/C advisory coverage

Repeat the [offline comparison](../../../ops/validation.md#advisory-inventory-regression). Require a matching ecosystem, name, version, parent and scope for every dated observation. Preserve unknown versions and separate declarations for excluded targets and build tools. Verify the independent inputs before checking current advisories. Reconcile scanner dependencies separately, including the modified ruleset and the Gitleaks development entry. Withhold the report on any pin mismatch. Keep the independent decision separate from the developer result.

### ST-10 and sender follow-up on 22 December 2026

Repeat the [81c9929 scanner checks](../../../ops/validation.md#scanner-and-handoff-regression) against a separately established binary inventory. Reject a missing extracted row even with unchanged binary hashes. Verify all 13 metadata locations against their originating commits and the held tar. At [572d137](../../../ops/validation.md#checkout-status-regression), require only a confirmed clean checkout to launch the builder. At [d5f50a9](../../../ops/validation.md#sender-pipe-ownership), inspect the actual children before confirming shutdown. Keep these branch results separate. The platform reviewer must verify the intended host and the security reviewer must assess residual exposure independently.

### ST-10B · SEC-10 · CTRL-10 · 22 December 2026

Repeat the [local fetch checks](../../../ops/validation.md#fetch-isolation-regression) on 7befb48. Require a substituted commit, a tree or a tag to stop before checkout. Trace only synthetic markers. Separately, use [c9b0102](../../../ops/security-review/README.md#verify-a-clean-reviewer-checkout) to compare a private clone of a55de2c against independently established pins. Require rejection of changed recipe bytes or extra ignored files even with a clean Git status. A match remains on hold. Independent verification of the protected builder, identity and evidence is pending.

### ST-10B and ST-10C · SEC-10 · CTRL-10 · 22 December 2026

Repeat the [report substitutions](../../../ops/validation.md#build-report-regression) at 6faeb1f. Require the archive, manifest and report to refer to one reviewed revision even when each file matches its own supplied digest. Reject stale recipe or test references after recomputing fixture hashes. The [checkout retest](../../../ops/validation.md#handoff-checkout-regression) covers failure paths in child interpreters. Record the checkout result separately from the test count. The independent verifier must establish the trusted inputs and actual build isolation.

### ST-10A, ST-10B and ST-10C · SEC-10 · CTRL-10 · 22 December 2026

Before a new manifest is pinned, repeat the [172 substitutions](../../../ops/validation.md#scanner-coverage-regression) on private copies of the pilot. Require rejection of historical reports, omissions, duplicate paths and incorrect or missing tool exits. Restore the original and require a match with `HOLD`. Repeat the [per-file checks](../../../ops/security-review/README.md#checking-scanner-scope) with reviewed tools and record paths, sizes and discrepancies without secret values. The developer trials passed. Independent review of the execution records and findings remains pending.

### ST-01B, ST-08B and ST-10A/B · 22 December 2026

For SEC-01, SEC-08 and SEC-10, repeat the [nine pilot changes](../../../ops/infrastructure-review/README.md#pilot-identity-retest) and [launch comparison](../../../ops/validation.md#pilot-plan-and-launch-regression) against CTRL-01, CTRL-08 and CTRL-10. The platform lead must show that a separate account fails inventory review and a wrong-site binding fails even when the addresses match. Require a failed status read to stop before building. The developer retest passed. Independent reviewers still own effective rights, source protection and builder authentication.

### ST-10A/B/C · Workflow identity on 22 December 2026

For SEC-10 and CTRL-10, repeat the [workflow branch tests](../../../ops/validation.md#workflow-identity-regression). Require a matching commit and workflow reference before Git starts. Reject missing or inconsistent values and require a failed status read to prevent building. Compare the full checkout after denial and success, including ignored files. Both build profiles must agree on shared inputs and retain `HOLD`. Developer tests passed after correcting the child interpreter flags. A skipped job cannot establish execution. Independent source and builder review remain pending.

### ST-10B/C · Actions records on 22 December 2026

For SEC-10 and CTRL-10, repeat the [8a02aa3 comparisons](../../../ops/validation.md#actions-attempt-regression) with separately recorded source, event, run, attempt and job identifiers. Reject a skipped job even if the overall result says success. Reject absent, failed or substituted steps and cross-attempt records. Matching synthetic metadata must retain `HOLD`. All 94 developer tests passed. The platform reviewer must confirm the step sequence on a real successful attempt. Independent execution and provenance checks remain open.

### ST-10B/C · Public Actions logs on 22 December 2026

Repeat the [ruleset and output checks](../../../ops/validation.md#public-workflow-rehearsal) at d2a1b31 and 71f867a. Deny missing review controls, private output, a failed producer with partial bytes and empty success. On the independently reviewed integration revision, require the platform reviewer to confirm protected source and variable control before activation. A digest alone establishes neither execution nor approval.
