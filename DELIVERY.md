# Renewable Energy Intelligence delivery evidence and decisions

[GitHub Project 3](https://github.com/users/vjsequi/projects/3) is the primary delivery dashboard. Track owners, next actions, blockers and pending decisions there. Use this file to trace a decision to the exact revision, test results and outstanding risks.

**Stage 5 · Implementation and tests · 44 of 45 local deliverables recorded.** The [T039 developer handoff](specs/001-portfolio-operations/security/stage-5-handoff.md) includes the [T045 hold](ops/evidence/a55de2c/README.md) for [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e). Independent verification, human acceptance and release remain pending.

**21 December 2026 · Coordination started at 21:54 UTC.** The delivery manager owns integration, technical decisions, the regression record and this evidence log on `codex/001-portfolio-lld`. The project owner, vjsequi, retains stage decisions and risk acceptance. The main conversation is scheduled to check progress every 15 minutes. Only meaningful milestones and new decisions warrant a notification.

## Project coordination

On 22 December 2026 the owner selected Project 3 for day-to-day planning. At each heartbeat, compare the four workstreams with Project 3 and update existing items when verified results change. Link the relevant issue and evidence revision so reviewers can reproduce a result. Keep stage approvals, risk decisions and release authorization in their separate human review records.

**First reconciliation pending.** Start with [T045 and its blockers](DELIVERY.md#release-evidence-and-blockers), then [T039 and its separate reviews](ops/validation.md#separate-review-records). Match existing project items and views before adding work. The initial project read was denied, so the results below have not yet been checked against the board.

### T045 and T039 · Protected build evidence · 27 December 2026

At [554a9d0](https://github.com/vjsequi/renewable-energy-intelligence/commit/554a9d02ad4d1740d2d4c3f9775c8e9bce84f917) the [offline checker](ci/README.md#compare-the-logged-build-with-a-source-archive)
reproduced the PR 9 comparison with a fresh source export. The build lead
checked the recorded runner permissions, echoed commands, fetched revision
and fingerprints against the reviewed workflow and archive. Both branches remain
protected without bypass actors. Only delivery requires `pr-build`. Project 3 access was
denied. Queue this evidence for the existing items.

All [669 distinct developer checks](specs/001-portfolio-operations/security/stage-5-handoff.md#protected-build-regression)
passed. T045 remains on HOLD. The release maintainer still needs authenticated
builder and tool origins, current advisories and independent finding review.
Keep the T039 retest separate from stage acceptance.

### T045 · Protected report comparison · 26 December 2026

The project owner authorized the automated review, delivery merge and
read-only source build of [PR 9](https://github.com/vjsequi/renewable-energy-intelligence/pull/9) at 19:42 UTC.
The [review](https://github.com/vjsequi/renewable-energy-intelligence/pull/9#pullrequestreview-6516705572) covered `3a134d994f735b10c154a75be910569e6b140b44`.
The [merge](https://github.com/vjsequi/renewable-energy-intelligence/commit/d0ec5c49a293c3bcd0ff15b0ffd96f666cdd792b) matched preview tree `cf3dbe1f478e51c1439ce2d398048db760aa45ea`.
All four steps of [attempt 1](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51999221449/job/160775238729)
succeeded and the offline metadata check matched. The hosted and local
portable reports both measured `c5838134ae85508baaefc17c1d808a53764c744de6b932bea9b23d6057c572f3` excluding tools.
The full and tool hashes differed. This isolates the recorded difference
to tool measurements for this run only. The older discrepancy remains open.
The local portable repeat was byte-identical. Both local profiles passed
26 dashboard and four synthetic release checks each.

The build lead retains T045 on HOLD pending independent verification of
builder and tool origins, current advisories and findings. Refresh T039
for the selected candidate. Queue the evidence for Project 3.

### T045 · Compare portable reports · 24 December 2026

The [build change](https://github.com/vjsequi/renewable-energy-intelligence/commit/c50d12e277ba95146c4111de989936a67e6f5e40) keeps the original SHA-256 and separates
tool measurements so the build lead can narrow a discrepancy without
publishing report contents. All 471 build and security tests passed on
tree `3dc3c81ada5979deb85d16953fc5b3d3554ab543`. Both local profiles
passed 26 dashboard and four release checks each. In file-only trials of
that commit, switching Git from 2.56.1 to 2.47.3 changed only `tools.git`.
Both runs gave `92dacc426c0e8816660a7d3a1a0151d6b51894ad715d8bfe03d6c4e3d21f5b31` for the
[report excluding tools](ci/README.md#compare-portable-reports). A repeat
with 2.47.3 reproduced all three hashes.

After technical review and owner authorization, compare the next protected
push with a local build of its exact merge commit. Keep T045 on HOLD and
refresh T039 for the selected candidate. Queue the result for Project 3.

### Protected source build · 24 December 2026

The owner authorized automated review of [PR 8](https://github.com/vjsequi/renewable-energy-intelligence/pull/8), delivery merge
and read-only build at 11:20 UTC. The [automated review](https://github.com/vjsequi/renewable-energy-intelligence/pull/8#pullrequestreview-6495436037)
covered `0584fcbc21244236aab36d89222a1c39021c1cbb`. The [merge](https://github.com/vjsequi/renewable-energy-intelligence/commit/b2f6a38b53c3e95ce3a06694ef6b87c8a34cbf65)
matched the reviewed preview tree. All four steps of [attempt 1](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51574551252/job/159401208897)
succeeded. The offline checker matched the attempt metadata and retained HOLD.

Hosted report SHA-256 `2e00be4f04901b50d1c043ca28f8dd617777bb63e87e3e91fa8d5f124a273a4d` differs from the local portable report
`624ed49f6eaf4e430899847431bf3c74a49078c6724366a0ae4377e4175dbcf0`. Both local profiles agreed on the source
archive and passed 26 dashboard and four release checks each. The hosted
log cannot establish which report fields differ. The build lead retains
T045 pending independent verification. Refresh T039 for the selected
candidate and reconcile Project 3 when accessible.

### Solo maintainer development checks · 24 December 2026

The owner requested agent-run verification and one scoped decision in chat
for Stage 5 delivery builds. The [procedure](ci/README.md#solo-maintainer-development-builds)
assigns the platform checks to a separate agent so the owner can assess
the evidence without repeating the work. It replaces the earlier request
for a second human before development CI on the delivery branch only.
GitHub still enforces a separate review and `pr-build`. Keep automated
reviews distinct from independent assurance and release authority.

[PR 7](https://github.com/vjsequi/renewable-energy-intelligence/pull/7)
merged at [4b8f75d](https://github.com/vjsequi/renewable-energy-intelligence/commit/4b8f75df6e1223acf58a8a808ea370e24558a0e2).
Both local profiles passed 26 dashboard tests and four release comparisons.
The [hosted job](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51450100789/job/158989112257)
was skipped. Both active rulesets matched their targets, review requirements
and empty bypass lists on recheck. The owner reported adding the variable.
The build lead must verify the first eligible push against the approved
tree and actual run, then refresh T039. T045 remains on hold. Project 3
reconciliation is pending.

### Delivery branch build requirement · 23 December 2026

[PR 6](https://github.com/vjsequi/renewable-energy-intelligence/pull/6) landed at [242e5ec](https://github.com/vjsequi/renewable-energy-intelligence/commit/242e5ec6a25e6068bfef38becd8664026f6ef954) under the owner's one-time review exception. Its tree matched the tested preview `0d6aedeb`. The full rerun passed 840 Python tests and the separate technical rerun passed all 312 build-review cases. Both local build profiles on the merge passed 26 dashboard and four release smoke checks. The [protected source job](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51398006279/job/158809623097) skipped every step. The evidence checker retained HOLD.

After the initial write was denied, the owner imported [REI delivery PR build](https://github.com/vjsequi/renewable-energy-intelligence/rules/30367116). The build lead compared both effective rule lists before and after activation. Only `codex/001-portfolio-lld` gained `pr-build` from GitHub Actions (app 15368). Both branches retained [source review](https://github.com/vjsequi/renewable-energy-intelligence/rules/30267085) with no bypass actors. GitHub listed the [first PR 7 build](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51421542119/job/158891148957) as required and passing after activation. The job ran before import. Its archive matched a local export of preview `8ba915aaf11a63fa1470fed250f83bd579f3a030` for head `212ac81`.

**T045.** At `242e5ec` the build lead rehearsed both workflow steps offline with file-only Git. The portable report matched the direct build and the pinned report matched the retained bytes. The hosted attempt had zero steps and the comparator rejected it. The platform reviewer must verify the [integrated workflow and activation controls](ci/README.md#first-build) before owner opt-in. Authenticated build evidence, current advisories and independent findings review remain open. Refresh T039 for the selected revision. Queue this evidence for Project 3.

### PR 6 review fixes · 23 December 2026

The [review fixes](https://github.com/vjsequi/renewable-energy-intelligence/commit/8cb1f241f1f4a96f88232c58721665a0fd7520f5) check Python's declared encoding against the source bytes, suppress Git checkout diagnostics and correct the history of the fetch fix. Six new regression cases failed before the fixes. All 69 workflow and candidate tests passed on the corrected tree `4cccf5c5848084acd6019daea2b2584f3943c49a`. The candidate check rejected an earlier working copy whose workflow differed from its commit.

The first technical review of the build suite recorded 211 passes and 95 setup errors when disk space ran out. Use the [bounded scratch settings](ci/README.md#pull-request-build) for the full rerun. The build lead owns the rerun and comparison with GitHub's new preview. The platform reviewer should repeat the three checks against that preview. The active [source review ruleset](https://github.com/vjsequi/renewable-energy-intelligence/rules/30267085) requires one approval on both targets. Keep the protected build disabled pending independent review. T045 and T039 remain on hold. Project 3 reconciliation remains pending.

### First pull request build · 22 December 2026

[PR 6](https://github.com/vjsequi/renewable-energy-intelligence/pull/6) adds the [pre-merge build](ci/README.md#pull-request-build) and includes the 71f867a checkout and public log changes. For head `c0223f494c2171cb4af0a201eccfc9678f56571c` against `cde059d1ecbe7e58be3be5a9f667b9090c622a4b`, [GitHub Actions attempt 1](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51179258222/job/158069144067) built the proposed merge archive twice and checked 157 Python and 13 JavaScript files. The SHA-256 matched a separate local Git export of GitHub's temporary merge commit `a148b8b0c689dba0053a7b41d6e7d88b136f9a1b` (see [ST-10B](specs/001-portfolio-operations/security/security-test-plan.md#st-10b--pull-request-build)). The same tree passed 306 local build-review tests.

Both target branches reported no effective rules at the time of this build. Verify each target before requiring `pr-build` from GitHub Actions. The platform reviewer should check the workflow and settings before enabling the separate protected `source` job. The [earlier skipped job](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51175702643) has no test results. Keep T045 and T039 on hold and queue this evidence for Project 3.

## Workstream results and next actions

The four workstream leads used the original REI kickoff briefs. Each began in a separate worktree at [3c185a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/3c185a920873b1d203d08df3018f22a26e420e86). Their branch prefixes are `codex/rei-stage5-`. Each owner is responsible for preserving failures and submitting the tested revision and reproduction steps.

| Owner and branch suffix | Progress | Dependency and next evidence |
| --- | --- | --- |
| Security evidence · `security` | [042ffd1](https://github.com/vjsequi/renewable-energy-intelligence/blob/042ffd15e53dfffc1d66f6bd986a23bc180afe0d/ops/security-review/README.md) reconciled 37 cases. The earlier helper accepted a scanner cache alongside the extracted files. The fix rejects that tree. All 21 scoped checks passed and the clean 140-file comparison matched. | Reconcile source and infrastructure findings independently. Matching bytes at comparison time cannot establish earlier scanner execution. |
| Reproducible builds · `build` | [0f0da43](https://github.com/vjsequi/renewable-energy-intelligence/blob/0f0da4368bcf5cee1451986ecba7e198fca69593/ci/README.md) compared two complete installations. With a fixed order and path all 13,618 files matched across separate offline caches. | The [strict check](ops/validation.md#installed-package-records) reproduced three mismatches per installation. Both package tools now see 118 pins in the [metadata placement trial](ops/dbt-ownership.md#metadata-placement-trial). Require a protected path file and actual import checks. Rebuild independently before adoption. Authenticate inputs, builder and intended artifact. Keep publishing disabled. |
| Delivery lead within security · `dbt-isolation` | [a44c975](https://github.com/vjsequi/renewable-energy-intelligence/commit/a44c975594fbed4ceaffd124e8e2fc824d829636) restricts the offline dbt environment. A separate Linux fixture confirmed exclusion of synthetic credentials and cleanup on success and failure. | Verify effective host permissions, network denial and credential isolation separately. |
| Terraform and costs · `infrastructure` | [a4a137c](https://github.com/vjsequi/renewable-energy-intelligence/blob/a4a137c5f1f6a2816f68f1d6d3ce4900602c12e1/ops/infrastructure-review/README.md) passed eight mock plans and 15 model tests. The [follow-up](ops/infrastructure-review/README.md#export-and-retention-retest) passes nine runs and rejects eleven incorrect configurations. The six-site model gives €5.66 direct vs €0.88 cached with assumed rates and 32 active hours. Weather pricing and other costs remain unknown. | Keep direct reads for the pilot. At 500 sites and 500 viewers only 2.88% of reads reused work and cache cost more under those assumptions. Confirm permissions, retention, recovery and unit costs before reliance. |
| Forecast quality · `data` | [1adb82d](https://github.com/vjsequi/renewable-energy-intelligence/blob/1adb82d65e0bc2fff02f12f31b3d5e268fde5052/simulator/assessment/README.md) reproduced all 312,696 expected readings and 26,058 weather inputs per vintage. On 177 common dates, daily portfolio mean absolute errors were 28.86 MWh frozen, 19.57 MWh in the 18:00 replay and 195.90 MWh for persistence. | Keep the 16:00 Madrid score. The later vintage has less noise by construction. Daily weather resets weaken persistence. Real-site accuracy is unknown. |
| Build lead · `checkout-status` | [71f867a](https://github.com/vjsequi/renewable-energy-intelligence/commit/71f867a7021f3b3f83b30a543962a1cdfd890b57) retains the checkout checks at 953acea and [limits public output](ops/validation.md#public-workflow-rehearsal) to the digest of a successful report. | Included in delivery at 242e5ec with the 8cb1f24 diagnostic fix. The historical a55de2c lacks both changes. Platform reviewer to verify protection, HTTPS credentials, public logs and isolation. |
| Simulator maintainer and build lead · `sender-deadline` | [d5f50a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/d5f50a955f87d482bae3cb32cb2d337ec68c2930) bounds pipe exchanges and stops unconfirmed frames. [76 tests passed](ops/validation.md#sender-deadline-regression). The [platform trial](ops/validation.md#sender-pipe-ownership) confirmed 12 dedicated pipes and full cleanup on a stall. | Isolated from a55de2c. Review RISK-07 and rerun release checks for any revised selection. |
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

**22 December 2026 · Public repository and source review.** The owner made this repository public after the history review. [187a534](https://github.com/vjsequi/renewable-energy-intelligence/blob/187a534fc30d34216ca9d88fdca8e64b80d33238/THIRD_PARTY_NOTICES.txt) supplies the notices for six upstream projects. The plan restriction recorded below is historical. Both build branches remain unprotected. The platform owner should [apply the reviewed ruleset](ci/README.md#protect-the-two-build-branches) and an independent reviewer should verify it. Keep Actions opted out until the [public log fix and checkout checks](ops/validation.md#public-workflow-rehearsal) reach the target through authorized review. Queue this evidence for Project 3. T045 and T039 remain on hold.

**22 December 2026 · T045 and T039.** [8a02aa3](https://github.com/vjsequi/renewable-energy-intelligence/blob/8a02aa351c1726febf1823158b2ca88b01fd47e5/ci/check_actions.py#L61) rejected both completed but skipped GitHub jobs. All [590 distinct Python tests and 26 dashboard tests](ops/validation.md#actions-attempt-regression) passed, including 94 new comparison cases. The existing CI process findings remain open. Queue this result for Project 3. T045 stays on hold because matching records cannot prove who ran the build or which artifact it produced. T039 retains the a55de2c handoff.

**22 December 2026 · T045 and T039.** The [workflow branch](https://github.com/vjsequi/renewable-energy-intelligence/commit/953acead4f596c4eeef842599b68a81df6734af4) rejected 12 inconsistent or absent workflow inputs. After a test launcher correction, [370 distinct Python and 26 dashboard tests passed](ops/validation.md#workflow-identity-regression). Two portable and two pinned builds agreed on the exported source. Queue this evidence for Project 3. The previous [delivery branch job](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51135140107/job/157916020121) was skipped. T045 remains on hold for protected execution and independent verification. T039 remains the developer handoff for a55de2c.

**22 December 2026 · T045 and T039.** At [87c0468](https://github.com/vjsequi/renewable-energy-intelligence/commit/87c046860e9bacb8fec3fb98d0a16f3a14bc1b45) the platform retest [caught nine previously accepted changes](ops/infrastructure-review/README.md#pilot-identity-retest) with two complementary checks. Three preserved the resource addresses and one declared an extra account outside the existing maps. The [two workflow rehearsals and direct build](ops/validation.md#pilot-plan-and-launch-regression) gave identical reports despite different launch procedures. Keep T045 on hold for protected execution evidence. T039 remains a developer handoff for a55de2c. Queue the mock results, launch limitation and 496 distinct Python and 26 dashboard passes for Project 3.

**22 December 2026 · T045 and T039.** [7cf18ea](https://github.com/vjsequi/renewable-energy-intelligence/commit/7cf18eaedab55b46829f5a3110e0eaaa057f20ce) [rejected 172 altered packets](ops/validation.md#scanner-coverage-regression) and reproduced the frozen build. [Per-file scans](ops/security-review/README.md#checking-scanner-scope) reproduced six Ruff findings and 13 redacted locations. The T039 selection passed 265 cases on the working revision. The overlapping focused suite passed 417 Python and 26 dashboard tests. T045 stays on hold pending independent evidence. T039 remains a developer handoff for a55de2c. Queue these results and the [Terraform coverage gap](ops/infrastructure-review/README.md#what-the-resource-count-covers) for Project 3.

**22 December 2026 · T045 and T039.** [6faeb1f](https://github.com/vjsequi/renewable-energy-intelligence/commit/6faeb1fde2aa95a2358941baae084c0fc77e4a00) [rejected 15 incorrect inputs](ops/validation.md#build-report-regression), including a different report with its own valid hash. The updated handoff reproduced the frozen build. The [265-case retest](ops/validation.md#handoff-checkout-regression) passed on both revisions, but the frozen tests left ignored bytecode. The working branch corrected the child commands and kept all 461 files intact through 367 focused Python and 26 dashboard tests. Queue both results for Project 3. T045 stays on hold. T039 remains a developer handoff for a55de2c.

**22 December 2026 · T045 checkout verification.** The [workflow branch](ops/validation.md#fetch-isolation-regression) passed 299 Python and 26 dashboard tests. On the delivery branch [c9b0102](https://github.com/vjsequi/renewable-energy-intelligence/commit/c9b01022bcc474de7626be6c0e79b5f08f23a50a) passed 335 Python and 26 dashboard tests. A clean Git status missed an ignored cache, so the [review procedure](ops/security-review/README.md#verify-a-clean-reviewer-checkout) now checks all 445 files. The [a55de2c retest](ops/validation.md#full-checkout-regression) reproduced the pinned report and rejected the altered checkout. T045 remains on hold and T039 at developer handoff. Queue both results for Project 3 while access remains unavailable.

**22 December 2026 · T045 build and source review.** [81c9929](https://github.com/vjsequi/renewable-energy-intelligence/commit/81c992981b0945817ef6d5b58d44fd6557891836) verified all 280 scanner dependencies and [89 repeated module and version pairs](ops/evidence/a55de2c/README.md#scanner-and-terraform-comparison). The delivery lead traced [13 redacted alerts](ops/evidence/a55de2c/README.md#reconciliation-of-the-thirteen-redacted-locations) to verification metadata. The [retest](ops/validation.md#scanner-and-handoff-regression) passed 320 Python and 26 dashboard tests plus the separate 265-case T039 selection at a55de2c. The frozen build still lacks protected review, authenticated provenance, current advisory evidence and independent dispositions. Queue the results and the two separate branch reviews for Project 3.

**22 December 2026 · T045 advisory coverage.** The build lead and delivery lead reconciled [977 component uses](ops/evidence/a55de2c/README.md#advisory-inventory-by-parent) at [12aea35](https://github.com/vjsequi/renewable-energy-intelligence/commit/12aea356fa2dd7fc4b7476de7b6e7c1c087d89f7). Only 120 have direct historical observations. No current lookup ran. Three [scanning tools](ops/evidence/a55de2c/README.md#go-dependencies-in-the-scanning-tools) add 280 dependency rows. The Google ruleset reports a modified tree and the Gitleaks module lacks a release version. Keep T045 on hold and T039 at developer handoff. The [regression](ops/validation.md#advisory-inventory-regression) passed 281 Python tests, 26 dashboard tests and 19 input rejection trials. Project 3 reconciliation remains queued.

**22 December 2026 · T045 supplier evidence.** [31063bf](https://github.com/vjsequi/renewable-energy-intelligence/commit/31063bf48f69cd1d2a988fcc337673eeeef4fc7e) traced all 41 required Cargo dependencies without hashes to cryptography or Ruff. The [comparison](ops/evidence/a55de2c/README.md#component-origins-and-remaining-gaps) confirmed 784 file checks and located 14 missing Go digests. All-target declarations cannot prove Linux inclusion. Keep T045 on hold. The [regression](ops/validation.md#component-origin-regression) passed 270 Python and 26 dashboard tests. Queue for Project 3.

**22 December 2026 · RISK-07 developer correction.** The [separate branch](ops/validation.md#sender-deadline-regression) rejected partial replies before the dashboard callback and released all six children in four failure trials. The full simulated day and retry checks passed. Keep the branch separate pending review and queue these results for Project 3. [Run 51105675336](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51105675336) skipped the guarded job for [85d6426](https://github.com/vjsequi/renewable-energy-intelligence/commit/85d6426b87354b342df6fdb8f822ee66845ffa0b).

**22 December 2026 · T045 source review.** The [SQL warning](ops/security-review/README.md#why-the-playback-page-triggered-a-sql-warning) matched the playback menu and footer. Leave the finding open for independent confirmation. The [retest](ops/validation.md#source-review-regression) reproduced the pinned build, rejected a replaced Node binary and passed the original 265 handoff tests. The separate working branch passed 331 focused Python and 26 dashboard tests. [Two stalled replies](ops/security-review/README.md#sender-response-timing) delayed cleanup and one incomplete reply reached the callback. Queue this evidence and the timing issue for Project 3. Keep a55de2c on hold.

**22 December 2026 · T045 developer retest.** The [supplier comparison](ops/evidence/a55de2c/README.md#dependency-coverage-at-the-frozen-revision) matched all 534 locked distribution references to the 21 December metadata. Python and cryptography expose separate OpenSSL versions. The [pilot supplement](ops/infrastructure-review/README.md#pilot-access-and-recovery-supplement) caught all 16 errors missed by the original mock tests and verified recovery with a missing original and a duplicate retry. The [focused regression](ops/validation.md#pilot-and-supplier-regression) passed 237 cases. Queue these results for Project 3. Keep a55de2c fixed and all six infrastructure findings open.

**Next actions.** The build lead completed the [offline cross-check](ops/validation.md#public-workflow-rehearsal). Repeat it on the independently reviewed integration revision, compare the public job digest with the retained record for the same environment, and verify every job step. The security evidence lead should repeat the [scope check](ops/security-review/README.md#checking-scanner-scope) against any replacement before pinning it. The platform owner should verify shutdown and retry behavior on a selected replacement before relying on the sender correction. The security reviewer retains the scanner decisions. The independent verifier needs protected source and material pins and current advisory evidence. The platform owner and security reviewer retain the [archive evidence gaps](ops/infrastructure-review/README.md#outstanding-storage-evidence). No cloud exercise is authorized.

**22 December 2026 · Developer handoff.** A second look at the control outcomes found an unrecorded restore refusal and an advisory that lost quarantine when time parsing failed. The delivery lead and infrastructure worker corrected both and retained the [failures and retests](ops/validation.md#journal-and-advisory-retest). Keep [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e) fixed. The [packet](ops/evidence/a55de2c/README.md) binds the source and scanner evidence to the same revision. The later evidence edit stays outside the build. Project 3 reconciliation is pending access.

**22 December 2026 · T045 candidate automation.** At [fffec0e](https://github.com/vjsequi/renewable-energy-intelligence/commit/fffec0e9eb4872ad2f46016e628a084b82fa4037) the delivery lead added a read-only [workflow](https://github.com/vjsequi/renewable-energy-intelligence/blob/fffec0e9eb4872ad2f46016e628a084b82fa4037/.github/workflows/rei-ci.yml) and [verified the build locally](ops/validation.md#candidate-automation-regression). [GitHub run 51085565320](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51085565320) skipped the job. The working branch was unprotected. GitHub's ruleset API reported a plan restriction for this private repository. Preserve privacy and the spending limit. The platform owner and independent verifier should assess [protected offline review](ci/README.md#hosted-execution-and-independent-review) before any hosted activation. Record these results in Project 3 when accessible.

**Earlier plan.** The [offline packet comparison](ops/evidence/a55de2c/README.md#compare-offline) now rejects changed records without issuing approval. Independent control of the comparison inputs is still required.

**22 December 2026 · T045 supplier inventories.** At [3b5fa5e](https://github.com/vjsequi/renewable-energy-intelligence/commit/3b5fa5e57bddd9e99cda5c6885f81254c7a4062a) the delivery lead [separated supplier declarations](ci/README.md#check-supplier-inventories-in-the-linux-wheels) from the Python lock. Prioritize the 136 distinct required Cargo pairs declared by base or analytics packages and the separate OpenSSL declaration. Keep development tooling in the build review. The release maintainer owns the actual component inventory. The independent verifier owns current advisory coverage and source authentication. Include the [retest](ops/validation.md#supplier-inventory-regression) in the pending Project 3 update. The release hold remains.

**22 December 2026 · T045 build inputs.** At [937b9ff](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a) the delivery lead traced the [halo wheel difference](specs/001-portfolio-operations/security/stage-5-halo.md) to ZIP timestamps. Six builds with the same source time matched byte for byte. The saved advisory results lack separate entries for 11 of the 12 versions bundled in setuptools. Five of those 11 appeared in the measured build. Keep T045 on hold. The release maintainer owns source authentication and the missing launcher review. The independent verifier owns the rebuild and current dependency assessment. Include this finding in the pending Project 3 reconciliation.

**22 December 2026 · T045 warehouse review.** At [937b9ff](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a) the delivery lead fixed a [settings and snapshot discrepancy](ops/validation.md#warehouse-column-regression). Reordering warehouse columns could reverse the approved opening and recovery counts. Named writes and a fixed snapshot schema preserve the decision. All 443 Python tests and 26 dashboard tests passed. Three [source warnings](ops/release.md#warehouse-query-retest) disappeared from each scanner. The data lead, platform owner and independent application reviewer still need to verify the intended schema and findings.

**22 December 2026 · T045 advisory quarantine.** At [b5791fe](https://github.com/vjsequi/renewable-energy-intelligence/commit/b5791fe5b1489d655c844719aeae4627bf9576c6) the delivery lead corrected an advisory lookup that could miss a build after lockfile substitution. The [rollback drill](ops/validation.md#advisory-quarantine-regression) blocks reuse of earlier reports for affected or uncertain builds. All 439 Python tests, 26 dashboard tests and nine mock Terraform plans passed. The release maintainer must preserve holds across restarts and obtain independent evidence for the actual artifact. The existing scanner findings remain open.

**22 December 2026 · T045 dependency review.** At [4c0b14b](https://github.com/vjsequi/renewable-energy-intelligence/commit/4c0b14b26b36df2e43649928739eb6692ca88ad1) both trial installations satisfied the [12 additional requirements selected by extras](ops/dbt-ownership.md#check-the-requested-extras). Checking each declaration caught a missing constraint even when all 267 package pairs matched. The delivery lead repeated 185 checks across the four streams. All passed and matched cases in the [427-test regression](ops/validation.md#recovery-order-and-identity-regression). Keep the original file conflicts open. The independent verifier must repeat the checks against the authenticated build before reliance.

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
| T039 · Developer index prepared | Delivery manager | Reuse the [37-case handoff](specs/001-portfolio-operations/security/stage-5-handoff.md) for [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e). Keep the T045 hold visible. Refresh affected rows when the source changes. | 265 checks including 169 release checks matched 492 regression results by identifier. Independent decisions are pending. |
| Operational readiness · Unverified | Platform and data owners | Retain limits on cloud performance, prices, source rights, physical deletion and recovery times. | Separate authorization and measured evidence before reliance on live services. |

**Sequencing exception.** The [task plan](specs/001-portfolio-operations/tasks.md#dependencies-and-incremental-delivery) places T045 before T007–T018. Downstream simulation work exists with T045 still open. Keep the results provisional and repeat the applicable checks on the final verified candidate. The owner has granted no retrospective waiver.

## Stage decisions

| Stage | Record and next authority |
| --- | --- |
| 1 · Requirements | Preserve the [requirements and owner decisions](specs/001-portfolio-operations/spec.md) and review history. [Issue 1](https://github.com/vjsequi/renewable-energy-intelligence/issues/1) predates the eight-stage process. |
| 2 · High-level design | [H3 owner approval](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523) supersedes the proposed issue heading. |
| 3 · Cybersecurity architecture | [Owner acceptance](specs/001-portfolio-operations/security/decision.md) applies to the simulated pilot and its documented risks. |
| 4 · Detailed design | The [Stage 4 decision](specs/001-portfolio-operations/stage-4.md) and [subsequent scope selections](specs/001-portfolio-operations/tasks.md) establish Stage 5 scope. Older draft headings and historical checklists remain intact. |
| 5 · Implementation and tests | Active. The developer handoff identifies the unresolved T045 evidence. Obtain human acceptance before transition. |
| 6 · Cybersecurity assurance | Pending. A reviewer independent of implementation owns the [assurance report](specs/001-portfolio-operations/security/security-assurance-report.md). Require passing criteria, named risk decisions and human approval before QA. |
| 7 · Independent QA | Pending Stage 6. A separate QA reviewer must reproduce the [test plan](specs/001-portfolio-operations/test-plan.md) and record results and approval. |
| 8 · Business validation | Pending QA. Operators and the owner must validate the three decisions and document limitations and acceptance. Release is a separate decision. |

## Coordination decisions · 21 December 2026

- Use the four existing briefs as the assignment scope. Each brief was a one-time kickoff. Dedicated agents execute the work in this thread. Reconcile any subsequent branch or owner changes before resuming.
- Keep the measured candidate fixed so security and build comparisons use the same bytes. Keep development, independent assurance and independent QA separate to prevent self-review.
- Use isolated branches, verify remote tips and review each diff before integration on a working branch. Do not update main. Preserve unfinished changes. A shared baseline allows a combined regression run without editing the workers’ files.
- Keep the approved anomaly rules, forecast cutoff, six-site roster and simulated weather boundaries. Keep cloud resources, live data collection, access changes, paid services and deployments disabled.
- At each check, inspect the worktrees, remote tips, outstanding dependencies and evidence before assigning work. Reuse active workers, redistribute blocked work, and record only substantive changes here. When only a human decision remains, retain the hold and avoid repeated reminders.
