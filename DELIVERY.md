# Renewable Energy Intelligence delivery

**Stage 5 · Implementation and tests · 43 of 45 selected tasks have local deliverables.** The simulated pilot remains on hold for release. [T045](specs/001-portfolio-operations/tasks.md#shared-security-work-for-the-foundation) is the priority. Its evidence is a prerequisite for the final [T039 handoff](ops/validation.md#separate-review-records).

**21 December 2026 · Coordination started at 21:54 UTC.** The delivery manager owns integration, technical decisions, the regression record and this dashboard on `codex/001-portfolio-lld`. The project owner, vjsequi, retains stage decisions and risk acceptance. The main conversation is scheduled to check progress every 15 minutes. Only meaningful milestones and new decisions warrant a notification.

## Work in progress

All four workers recovered their assignments from the corresponding REI kickoff briefs and confirmed separate worktrees at [3c185a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/3c185a920873b1d203d08df3018f22a26e420e86). Their branch prefixes are `codex/rei-stage5-`. Each owner is responsible for preserving failures and submitting the tested revision and reproduction steps.

| Owner and branch suffix | Progress | Dependency and next evidence |
| --- | --- | --- |
| Security evidence · `security` | [4f64605](https://github.com/vjsequi/renewable-energy-intelligence/blob/4f646055b4c0014cd28fe1204f48555815861bdf/ops/security-review/README.md) reconciled 37 cases and five repeated scans. 41 targeted checks passed, including suspension of one sender while five still report. | Compare extracted files to the archive. A generated scanner cache changed the working directory. Retain the finding and retest a clean extraction. |
| Reproducible builds · `build` | Two local builds and detached checks matched the source, normalized Python SBOM and review record. The release comparator denied the unsigned record. | Review the new helper and finish regression checks. Independent authentication and a separate verifier remain essential. |
| Terraform and costs · `infrastructure` | Eight mock plans passed. Six Checkov failures reproduced. The illustrative model shows that low read reuse can make caching more expensive. | Finish regression checks. Keep direct reads for the pilot. Confirm effective permissions, retention, recovery and unit costs before reliance. |
| Forecast quality · `data` | First pass accounted for all 312,696 expected five-minute readings across 181 dates. | Compare a fresh replay, inspect the four dates excluded from the three-way comparison and retest the historical 16:00 Madrid score. |
| Detector specialist within forecast quality · `anomalies` | Preparing an independent set of labelled synthetic inputs across the same months. | The original series lacks fault labels. Test the existing detector on a separate fixture and keep those results out of the historical score. |

The delivery lead added a [three-artifact recovery exercise](ops/release.md#advisory-exercise-and-retest) after a separate technical review found the initial drill reused one build. The [supplemental tests](tests/contract/test_release_rehearsal.py) passed in a 29-check targeted run. Combined checks use a disposable detached copy so the worker branches stay separate pending review.

## Release evidence and blockers

The [source archive](ops/evidence/7b20d84/README.md) was measured at [7b20d84](https://github.com/vjsequi/renewable-energy-intelligence/commit/7b20d847eb271fa5419cb16ff5509d2c4a37ee89). Its [manifest](ops/evidence/7b20d84/manifest.json) was added later. Reproducing it exercises a developer check. A new release candidate requires its own measurements.

| Priority | Owner | Required action | Exit evidence |
| --- | --- | --- | --- |
| T045 · Blocked | Release maintainer and independent verifier, names pending | Verify protected source review, actual builder identity, access separation, immutable artifact and target. GitHub reported unprotected branches and an unsigned input. | Complete the [independent verification record](ops/release.md#independent-verification-record-for-t045) for one exact digest. A local checksum alone cannot confer approval. |
| T045 · Open findings | Security reviewer and platform owner | Reconcile source warnings, key custody, archive logging and versioning against CTRL-08 and CTRL-09. | Recorded dispositions, fixes if needed and independent retests in the [risk register](specs/001-portfolio-operations/security/risk-register.md). No waiver inferred. |
| T039 · Waiting on T045 | Delivery manager | Reconcile the [case index](ops/validation.md#security-case-index), exact revisions, failures, retests and open checks. | Separate assurance, QA and operator evidence references with no self-approval. |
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
