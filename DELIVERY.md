# Renewable Energy Intelligence delivery evidence and decisions

[GitHub Project 3](https://github.com/users/vjsequi/projects/3) is the primary delivery dashboard. Track owners, next actions, blockers and pending decisions there. Use this file to trace a decision to the exact revision, test results and outstanding risks.

**Stage 5 · Implementation and tests · 43 of 45 selected tasks have local deliverables.** The simulated pilot remains on hold for release. [T045](specs/001-portfolio-operations/tasks.md#shared-security-work-for-the-foundation) is the priority. Its evidence is a prerequisite for the final [T039 handoff](ops/validation.md#separate-review-records).

**21 December 2026 · Coordination started at 21:54 UTC.** The delivery manager owns integration, technical decisions, the regression record and this evidence log on `codex/001-portfolio-lld`. The project owner, vjsequi, retains stage decisions and risk acceptance. The main conversation is scheduled to check progress every 15 minutes. Only meaningful milestones and new decisions warrant a notification.

## Project coordination

On 22 December 2026 the owner selected Project 3 for day-to-day planning. At each heartbeat, compare the four workstreams with Project 3 and update existing items when verified results change. Link the relevant issue and evidence revision so reviewers can reproduce a result. Keep stage approvals, risk decisions and release authorization in their separate human review records.

**First reconciliation pending.** Start with [T045 and its blockers](DELIVERY.md#release-evidence-and-blockers), then [T039 and its separate reviews](ops/validation.md#separate-review-records). Match existing project items and views before adding work. The initial project read was denied, so the results below have not yet been checked against the board.

## Workstream results and next actions

The four workstream leads used the original REI kickoff briefs. Each began in a separate worktree at [3c185a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/3c185a920873b1d203d08df3018f22a26e420e86). Their branch prefixes are `codex/rei-stage5-`. Each owner is responsible for preserving failures and submitting the tested revision and reproduction steps.

| Owner and branch suffix | Progress | Dependency and next evidence |
| --- | --- | --- |
| Security evidence · `security` | [042ffd1](https://github.com/vjsequi/renewable-energy-intelligence/blob/042ffd15e53dfffc1d66f6bd986a23bc180afe0d/ops/security-review/README.md) reconciled 37 cases. The earlier helper accepted a scanner cache alongside the extracted files. The fix rejects that tree. All 21 scoped checks passed and the clean 140-file comparison matched. | Reconcile source and infrastructure findings independently. Matching bytes at comparison time cannot establish earlier scanner execution. |
| Reproducible builds · `build` | [0f0da43](https://github.com/vjsequi/renewable-energy-intelligence/blob/0f0da4368bcf5cee1451986ecba7e198fca69593/ci/README.md) compared two complete installations. With a fixed order and path all 13,618 files matched across separate offline caches. | The [strict check](ops/validation.md#installed-package-records) reproduced three mismatches per installation. Both package tools now see 118 pins in the [metadata placement trial](ops/dbt-ownership.md#metadata-placement-trial). Require a protected path file and actual import checks. Rebuild independently before adoption. Authenticate inputs, builder and intended artifact. Keep publishing disabled. |
| Delivery lead within security · `dbt-isolation` | [a44c975](https://github.com/vjsequi/renewable-energy-intelligence/commit/a44c975594fbed4ceaffd124e8e2fc824d829636) restricts the offline dbt environment. A separate Linux fixture confirmed exclusion of synthetic credentials and cleanup on success and failure. | Verify effective host permissions, network denial and credential isolation separately. |
| Terraform and costs · `infrastructure` | [a4a137c](https://github.com/vjsequi/renewable-energy-intelligence/blob/a4a137c5f1f6a2816f68f1d6d3ce4900602c12e1/ops/infrastructure-review/README.md) passed eight mock plans and 15 model tests. The [follow-up](ops/infrastructure-review/README.md#export-and-retention-retest) passes nine runs and rejects eleven incorrect configurations. The six-site model gives €5.66 direct vs €0.88 cached with assumed rates and 32 active hours. Weather pricing and other costs remain unknown. | Keep direct reads for the pilot. At 500 sites and 500 viewers only 2.88% of reads reused work and cache cost more under those assumptions. Confirm permissions, retention, recovery and unit costs before reliance. |
| Forecast quality · `data` | [1adb82d](https://github.com/vjsequi/renewable-energy-intelligence/blob/1adb82d65e0bc2fff02f12f31b3d5e268fde5052/simulator/assessment/README.md) reproduced all 312,696 expected readings and 26,058 weather inputs per vintage. On 177 common dates, daily portfolio mean absolute errors were 28.86 MWh frozen, 19.57 MWh in the 18:00 replay and 195.90 MWh for persistence. | Keep the 16:00 Madrid score. The later vintage has less noise by construction. Daily weather resets weaken persistence. Real-site accuracy is unknown. |
| Detector specialist within forecast quality · `anomalies` | [8074270](https://github.com/vjsequi/renewable-energy-intelligence/blob/8074270d8e7b10c80ef87b88bce49bdfd7dff8f0/simulator/detector_review/README.md) matched 12 shortfall and 18 frozen openings, 18 pending transitions and 30 resolutions with no missed or extra warnings across 52,116 S01 slots. | This is a separate labelled fixture. The bulk forecast replay has no anomaly labels. Keep transport and dbt verification separate. |

## Approved integration on 22 December 2026

**Decision.** Project owner vjsequi approved merging all six tested revisions above into `codex/001-portfolio-lld`. One combined source lets the delivery lead repeat the T045 measurements without assembling temporary overlays. This approval covers those working-branch merges only. Main, access, risks, stage approvals and release authority remain unchanged.

Starting at `bb37d3b`, the delivery lead checked the six remote tips, then preserved each as the second parent of a separate merge in this order.

| Branch suffix | Reviewed tip | Merge |
| --- | --- | --- |
| security | `042ffd1` | `21df1af` |
| build | `0f0da43` | `ec493b5` |
| dbt-isolation | `a44c975` | `1fe8a3b` |
| infrastructure | `a4a137c` | `4ba04d9` |
| data | `1adb82d` | `ea19f4e` |
| anomalies | `8074270` | [ab4b5a2](https://github.com/vjsequi/renewable-energy-intelligence/commit/ab4b5a2bcf64a5410db54641eb6cb2fea7193e61) |

The 21 additions and two modified files matched the reviewed Git blobs and modes. The [merged regression](ops/validation.md#integrated-source-regression) passed 362 Python tests, 26 dashboard tests and eight mock plans. The [fresh T045 measurements](ops/evidence/ab4b5a2/README.md) matched both source exports and both offline installations. GitHub returned no commit statuses or push workflow runs for the merge at inspection. The earlier [detached regression](ops/validation.md#regression-with-the-isolated-launcher-and-installed-tree-check) and [three-artifact recovery exercise](ops/release.md#advisory-exercise-and-retest) remain separate records.

## Release evidence and blockers

**22 December 2026 · T045 incident review.** At [f9e5ee7](https://github.com/vjsequi/renewable-energy-intelligence/commit/f9e5ee780e412fc09ae4734dae166d7d1f608360) the delivery lead corrected two checks. A minute 55 review could clear a minute 61 hold, and malformed identities could appear to represent separate people. The [retest](ops/validation.md#recovery-order-and-identity-regression) rejected all 11 counterexamples. Keep the release on hold. The release maintainer and independent verifier must confirm identities, event order and access separation against the exact build. GitHub reported both `main` and the working branch unprotected at `48ef4f0` and `174c919` respectively.

**22 December 2026 · T045 offline dbt.** Both trial installations passed 84 checks each but gained 1,248 bytecode files apiece. At [031fdcb](https://github.com/vjsequi/renewable-energy-intelligence/commit/031fdcba26910416e1c31d86146cb33fa69df0f9) the delivery lead disabled automatic bytecode writes in the isolated dbt child. Both [retests](ops/validation.md#offline-dbt-runtime-regression) passed with unchanged installations. Keep the default layout and the release hold. The release maintainer and independent verifier still need to verify protected paths and repeat the comparison on the exact packaged runtime.

**22 December 2026 · T045 report verification.** At [dd2f278](https://github.com/vjsequi/renewable-energy-intelligence/commit/dd2f27866ac01555519ff7fc9c5c20108065a63f) the delivery lead closed a local gap that let five passing labels stand in for missing reports. The [comparator](ops/release.md#comparing-reports-offline) now requires the exact bytes at initial review and recovery. The [regression](ops/validation.md#release-report-regression) passed 416 Python and 26 dashboard tests. Release remains on hold. The independent verifier must authenticate the reports, their scope and findings for the actual build.

**22 December 2026 · T045 infrastructure retest.** [9903650](https://github.com/vjsequi/renewable-energy-intelligence/commit/99036501c7b0a39b2fa9c9b54531a5b794688430) adds tests for retention, key selection and export routes. The previous tests would allow progress messages in the receipt archive. The [scanner comparison](ops/infrastructure-review/README.md#compare-the-scanner-and-plan-results) shows that the same six findings can coexist with a broken route. Require both checks. The platform owner and independent reviewer still owe evidence for all six findings. No resources, permissions or approved settings changed.

**22 December 2026 · T045 packaging recommendation.** The delivery lead recommends evaluating the [new trial](ops/dbt-ownership.md#metadata-placement-trial) for an independent rebuild. At [dd92a57](https://github.com/vjsequi/renewable-energy-intelligence/commit/dd92a57f8074439588721ea8a07800b77764af0f), keeping metadata together and code separate preserved all 13,491 file claims per copy and resolved the local uv discrepancy. Removing one path file broke imports while uv and pip both passed. The [regression record](ops/validation.md#metadata-placement-regression) retains that failure alongside 400 passing Python tests and 26 passing dashboard tests. The release maintainer must verify the actual runtime, access controls and rebuild before adoption. The default installation and release hold remain unchanged.

**22 December 2026 · Package discovery retest.** At [15be47b](https://github.com/vjsequi/renewable-energy-intelligence/commit/15be47bbc261f25e9f711f98e07043d0ace1bffb) the delivery lead verified 13,491 file claims per trial installation. Pip saw all 118 packages in both copies and lost the three dbt packages when the path file was omitted. The [regression](ops/validation.md#package-discovery-regression) passed 389 Python and 26 dashboard tests. Keep the default installation unchanged. The release maintainer must resolve the [uv discrepancy](ops/dbt-ownership.md#package-discovery-retest) and obtain an independent retest. T045 and T039 remain open.

**22 December 2026 · Initial packaging decision.** Keep the current installation unchanged and on hold. All 24 install orders left conflicting dbt files. Separate directories prevented overwrites, but uv saw only 115 of the 118 packages and the existing strict checker rejected that layout. The [trial](ops/dbt-ownership.md) passed [374 Python and 26 dashboard tests](ops/validation.md#separate-directories-trial) at `3faa513`. The release maintainer must resolve discovery, confirm the exact package inputs and obtain a separate retest before adopting any change.

**22 December 2026 · T045 follow-up.** [017fc93](https://github.com/vjsequi/renewable-energy-intelligence/commit/017fc93387de530d04e16a22f1b898ded3f22902) adds an explicit [package record check](ci/README.md#check-the-installed-package-records) because identical installations can reproduce the same disputed files. It returned HOLD on both merged-source environments. The [118 targeted checks](ops/validation.md#installed-package-records) passed, including the failure cases. The delivery lead changed the comparator, its tests and instructions after integration. The source packet and workstream tips remain fixed. The release maintainer must reconcile the dbt file owners and obtain an independent retest. No package or acceptance criterion was changed.

The [separate technical rebuild](ops/release.md#separate-technical-rebuild-of-the-historical-candidate) reproduced the tar and SBOM and resolved an inventory sorting discrepancy. The [toolchain review](ops/toolchain-checks.md) reconciled the 12 provider hashes to 11 ZIPs and a manifest. The 14 missing embedded digests include 11 unknown versions. The release maintainer must verify the publisher key and modified provider source, resolve the inventory gaps and independently verify a packaged runtime. The [fixed installation order](ops/toolchain-checks.md#reproduce-both-full-installations) reproduced the installed bytes on this host. The shared platform limits reviewer independence. The owner requested a separate review thread. Its report remains unavailable to the delivery lead. No release decision has been recorded.

The [historical source archive](ops/evidence/7b20d84/README.md) was measured at [7b20d84](https://github.com/vjsequi/renewable-energy-intelligence/commit/7b20d847eb271fa5419cb16ff5509d2c4a37ee89). Its [manifest](ops/evidence/7b20d84/manifest.json) was added later. Reproducing it exercises a developer check. A new release candidate requires its own measurements.

| Priority | Owner | Required action | Exit evidence |
| --- | --- | --- | --- |
| T045 · Blocked | Release maintainer and independent verifier, names pending | Verify protected source review, actual builder identity, access separation, immutable artifact and target. The merged input is unsigned. Earlier GitHub checks reported unprotected branches. Recheck effective settings independently. | Complete the [independent verification record](ops/release.md#independent-verification-record-for-t045) for one exact digest. A local checksum alone cannot confer approval. |
| T045 · Open findings | Security reviewer and platform owner | Review the 12 source metadata matches, the separate report checksum alert and source warnings. Resolve the six policy failures for key custody, archive logging and versioning against CTRL-08 and CTRL-09. | Recorded dispositions, fixes if needed and independent retests in the [risk register](specs/001-portfolio-operations/security/risk-register.md). No waiver inferred. |
| T039 · Waiting on T045 | Delivery manager | The [recovery regression](ops/validation.md#recovery-order-and-identity-regression) passed 427 Python and 26 dashboard tests, including all 81 executions mapped to the 37 cases in the [merged index](specs/001-portfolio-operations/security/stage-5-integrated.md). Preserve the [older record](specs/001-portfolio-operations/security/stage-5-retest.md) and refresh against the final verified candidate. | Separate assurance, QA and operator evidence references with no self-approval. |
| Operational readiness · Unverified | Platform and data owners | Retain limits on cloud performance, prices, source rights, physical deletion and recovery times. | Separate authorization and measured evidence before reliance on live services. |

**Sequencing exception.** The [task plan](specs/001-portfolio-operations/tasks.md#dependencies-and-incremental-delivery) places T045 before T007–T018. Downstream simulation work exists with T045 still open. Keep the results provisional and repeat the applicable checks on the final verified candidate. The owner has granted no retrospective waiver.

## Stage decisions

| Stage | Record and next authority |
| --- | --- |
| 1 · Requirements | Preserve the [requirements and owner decisions](specs/001-portfolio-operations/spec.md) and review history. [Issue 1](https://github.com/vjsequi/renewable-energy-intelligence/issues/1) predates the eight-stage process. |
| 2 · High-level design | [H3 owner approval](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523) supersedes the proposed issue heading. |
| 3 · Cybersecurity architecture | [Owner acceptance](specs/001-portfolio-operations/security/decision.md) applies to the simulated pilot and its documented risks. |
| 4 · Detailed design | The [Stage 4 decision](specs/001-portfolio-operations/stage-4.md) and [subsequent scope selections](specs/001-portfolio-operations/tasks.md) establish Stage 5 scope. Older draft headings and historical checklists remain intact. |
| 5 · Implementation and tests | Active. Complete T045 and T039, report remaining risks and obtain human acceptance before moving on. |
| 6 · Cybersecurity assurance | Pending. A reviewer independent of implementation owns the [assurance report](specs/001-portfolio-operations/security/security-assurance-report.md). Require passing criteria, named risk decisions and human approval before QA. |
| 7 · Independent QA | Pending Stage 6. A separate QA reviewer must reproduce the [test plan](specs/001-portfolio-operations/test-plan.md) and record results and approval. |
| 8 · Business validation | Pending QA. Operators and the owner must validate the three decisions and document limitations and acceptance. Release is a separate decision. |

## Coordination decisions · 21 December 2026

- Use the four existing briefs as the assignment scope. Each brief was a one-time kickoff. Dedicated agents execute the work in this thread. Reconcile any subsequent branch or owner changes before resuming.
- Keep the measured candidate fixed so security and build comparisons use the same bytes. Keep development, independent assurance and independent QA separate to prevent self-review.
- Use isolated branches, verify remote tips and review each diff before integration on a working branch. Do not update main. Preserve unfinished changes. A shared baseline allows a combined regression run without editing the workers’ files.
- Keep the approved anomaly rules, forecast cutoff, six-site roster and simulated weather boundaries. Keep cloud resources, live data collection, access changes, paid services and deployments disabled.
- At each check, inspect the worktrees, remote tips, outstanding dependencies and evidence before assigning work. Reuse active workers, redistribute blocked work, and record only substantive changes here. When only a human decision remains, retain the hold and avoid repeated reminders.
