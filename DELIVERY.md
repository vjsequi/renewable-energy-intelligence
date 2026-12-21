# Renewable Energy Intelligence delivery

**Stage 5 · Implementation and tests · 43 of 45 selected tasks have local deliverables.** The simulated pilot remains on hold for release. [T045](specs/001-portfolio-operations/tasks.md#shared-security-work-for-the-foundation) is the priority. Its evidence is a prerequisite for the final [T039 handoff](ops/validation.md#separate-review-records).

**21 December 2026 · Coordination started at 21:54 UTC.** The delivery manager owns integration, technical decisions, the regression record and this dashboard on `codex/001-portfolio-lld`. The project owner, vjsequi, retains stage decisions and risk acceptance. The main conversation is scheduled to check progress every 15 minutes. Only meaningful milestones and new decisions warrant a notification.

## Workstream results and next actions

The four workstream leads used the original REI kickoff briefs. Each began in a separate worktree at [3c185a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/3c185a920873b1d203d08df3018f22a26e420e86). Their branch prefixes are `codex/rei-stage5-`. Each owner is responsible for preserving failures and submitting the tested revision and reproduction steps.

| Owner and branch suffix | Progress | Dependency and next evidence |
| --- | --- | --- |
| Security evidence · `security` | [042ffd1](https://github.com/vjsequi/renewable-energy-intelligence/blob/042ffd15e53dfffc1d66f6bd986a23bc180afe0d/ops/security-review/README.md) reconciled 37 cases. The earlier helper accepted a scanner cache alongside the extracted files. The fix rejects that tree. All 21 scoped checks passed and the clean 140-file comparison matched. | Reconcile source and infrastructure findings independently. Matching bytes at comparison time cannot establish earlier scanner execution. |
| Reproducible builds · `build` | [64fcd78](https://github.com/vjsequi/renewable-energy-intelligence/blob/64fcd7808bafbaf324bcf876cd3082bddeb20fe8/ci/README.md) matched two local builds and detached checks for the source, normalized Python SBOM and review record. The release comparator denied the unsigned record. | Review the added process launches and authenticate the builder, reviewed inputs, reports and intended artifact. Keep publishing disabled. |
| Terraform and costs · `infrastructure` | [a4a137c](https://github.com/vjsequi/renewable-energy-intelligence/blob/a4a137c5f1f6a2816f68f1d6d3ce4900602c12e1/ops/infrastructure-review/README.md) passed eight mock plans and 15 model tests. The six-site model gives €5.66 direct vs €0.88 cached with assumed rates and 32 active hours. Weather pricing and other costs remain unknown. | Keep direct reads for the pilot. At 500 sites and 500 viewers only 2.88% of reads reused work and cache cost more under those assumptions. Confirm permissions, retention, recovery and unit costs before reliance. |
| Forecast quality · `data` | [1adb82d](https://github.com/vjsequi/renewable-energy-intelligence/blob/1adb82d65e0bc2fff02f12f31b3d5e268fde5052/simulator/assessment/README.md) reproduced all 312,696 expected readings and 26,058 weather inputs per vintage. On 177 common dates, daily portfolio mean absolute errors were 28.86 MWh frozen, 19.57 MWh in the 18:00 replay and 195.90 MWh for persistence. | Keep the 16:00 Madrid score. The later vintage has less noise by construction. Daily weather resets weaken persistence. Real-site accuracy is unknown. |
| Detector specialist within forecast quality · `anomalies` | [8074270](https://github.com/vjsequi/renewable-energy-intelligence/blob/8074270d8e7b10c80ef87b88bce49bdfd7dff8f0/simulator/detector_review/README.md) matched 12 shortfall and 18 frozen openings, 18 pending transitions and 30 resolutions with no missed or extra warnings across 52,116 S01 slots. | This is a separate labelled fixture. The bulk forecast replay has no anomaly labels. Keep transport and dbt verification separate. |

**Integration review.** The delivery lead verified the branch contents together in a detached copy. The [full regression at ad6a3e8](ops/validation.md#full-regression-across-all-workstreams) passed all 342 Python checks and 26 dashboard tests without skips across the five revisions above. The [three-artifact recovery exercise](ops/release.md#advisory-exercise-and-retest) follows a technical review which found that the earlier drill reused one build. No branch was merged. A change to the tested inputs requires new evidence.

## Release evidence and blockers

The [separate technical rebuild](ops/release.md#separate-technical-rebuild-of-the-historical-candidate) reproduced the tar and SBOM and resolved an inventory sorting discrepancy. The [toolchain review](ops/toolchain-checks.md) reconciled the 12 provider hashes to 11 ZIPs and a manifest. The 14 missing embedded digests include 11 unknown versions. The release maintainer must verify the publisher key and modified provider source, resolve the inventory gaps and fix the installation order before relying on a packaged runtime. Two dbt packages can write different initializer bytes at the same path. The tested executable statements match. The shared platform limits reviewer independence. The owner requested a separate review thread. Its report remains unavailable to the delivery lead. No release decision has been recorded.

The [source archive](ops/evidence/7b20d84/README.md) was measured at [7b20d84](https://github.com/vjsequi/renewable-energy-intelligence/commit/7b20d847eb271fa5419cb16ff5509d2c4a37ee89). Its [manifest](ops/evidence/7b20d84/manifest.json) was added later. Reproducing it exercises a developer check. A new release candidate requires its own measurements.

| Priority | Owner | Required action | Exit evidence |
| --- | --- | --- | --- |
| T045 · Blocked | Release maintainer and independent verifier, names pending | Verify protected source review, actual builder identity, access separation, immutable artifact and target. GitHub reported unprotected branches and an unsigned input. | Complete the [independent verification record](ops/release.md#independent-verification-record-for-t045) for one exact digest. A local checksum alone cannot confer approval. |
| T045 · Open findings | Security reviewer and platform owner | Reconcile source warnings, key custody, archive logging and versioning against CTRL-08 and CTRL-09. | Recorded dispositions, fixes if needed and independent retests in the [risk register](specs/001-portfolio-operations/security/risk-register.md). No waiver inferred. |
| T039 · Waiting on T045 | Delivery manager | The [271-test candidate rerun](specs/001-portfolio-operations/security/stage-5-retest.md) maps 68 executions to 37 cases. Refresh the handoff against the final verified candidate. | Separate assurance, QA and operator evidence references with no self-approval. |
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
