# Pilot validation record

## Public workflow rehearsal

**22 December 2026 · T045 and T039 · Developer tests only.** GitHub reported no rulesets and no effective rules on either build branch. The workflow at [d2a1b31](https://github.com/vjsequi/renewable-energy-intelligence/tree/d2a1b313c5e68437375891eb5df10a46e102321c) would still print the private build record. Keep it disabled pending review of the separate [71f867a workflow](https://github.com/vjsequi/renewable-energy-intelligence/blob/71f867a7021f3b3f83b30a543962a1cdfd890b57/.github/workflows/rei-ci.yml). No hosted success or policy change is claimed.

- The [ruleset test](https://github.com/vjsequi/renewable-energy-intelligence/blob/d2a1b313c5e68437375891eb5df10a46e102321c/tests/build_review/test_source_review.py) failed before the file existed. The [JSON](https://github.com/vjsequi/renewable-energy-intelligence/blob/d2a1b313c5e68437375891eb5df10a46e102321c/ci/source-review.json) matched GitHub's repository ruleset creation schema (OpenAPI blob `b6236f4abf9c9a858789b355753aa42cb022bae9`). The test rejected 12 temporary changes to scope, enforcement, bypass, deletion, force pushes or review. This checks the proposed file only.
- On 953acea five new or extended tests exposed public output, diagnostics, partial results or empty success. The builder rejected the modified workflow in a checkout still pinned to 953acea. In fresh file-only trials of 71f867a, both simulated ref names produced the same digest as the locally repeated portable build. The marker stayed out of the build. No HTTPS credential or GitHub runner was tested.
- With IP sockets denied, run `python -B -m pytest -p no:cacheprovider -o tmp_path_retention_policy=failed -q tests/build_review` in the locked environment. The delivery branch passed 259 cases and the workflow branch passed 159. The suites overlap.
- Repeat the [two local profiles](../ci/README.md#build-and-test-a-candidate) on each exact commit. Both passed 26 dashboard tests and four synthetic release checks. Compare each report to fresh Git exports of the listed source paths and test inputs, hashes of all three recipe files and material files, the expected counts and the hold flags. Match the shared tool hashes on this host. Only the pinned profile includes the SBOM and Python inventory. Across both revisions, four whole-report swaps and 30 changes to one or both profiles failed comparison. The changes substituted the other workflow digest, zeroed the test input digest, lowered either check count or asserted approval.

| Input or output · SHA-256 | Delivery · d2a1b31 | Workflow · 71f867a |
| --- | --- | --- |
| Workflow | `55c7816724ed3b2eeabf4f22c58e5c88835fadda32b2a2d487f857f6f1130d4d` | `38cb8eebd53ad73e3863e6ef2c70c14a02a273517d9b2324728271a3951f5156` |
| Portable report | `c6c9425c60466512f962aac4a17092234f6cf7d83d4bc592903db20fcfc9e088` | `26eae3e7af4e5fa434716326faa4fcdeddc6a3fe29d1dcb65cd7e1454e0f8c8f` |
| Pinned report | `9aea9d3d95f19168a5c23153ca0be26bf9cda1f6779ee5992f696120d3252703` | `960a345e0e451bf4fb069410c4c88a6293942c50bbfcde290e3ce2be2cb23d48` |

Keep private reports separate. A hosted toolchain can produce a different report digest. The platform reviewer must verify the actual controls and an independent verifier must authenticate source, builder and outputs. The a55de2c hold remains in force.

## Actions attempt regression

**22 December 2026 · T045 and T039 · [8a02aa3](https://github.com/vjsequi/renewable-energy-intelligence/commit/8a02aa351c1726febf1823158b2ca88b01fd47e5) · Developer evidence.** GitHub reported both source jobs below as completed with a skipped conclusion and no steps. Apply the [offline comparison](https://github.com/vjsequi/renewable-energy-intelligence/blob/8a02aa351c1726febf1823158b2ca88b01fd47e5/ci/README.md#compare-one-actions-attempt-offline) to each original attempt and jobs response with the listed IDs, `push`, `codex/001-portfolio-lld` and the full linked commit. Both exited 1 with empty stdout and a hold message.

| Event commit | Run and attempt | Source job |
| --- | --- | --- |
| [25b946f](https://github.com/vjsequi/renewable-energy-intelligence/commit/25b946f0841abff94dddeff62129e7060dda006f) | [51135140107 · 1](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51135140107/attempts/1) | [157916020121](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51135140107/job/157916020121) |
| [2039b1a](https://github.com/vjsequi/renewable-energy-intelligence/commit/2039b1a5191f0d519180e22344a4ddaac3073110) | [51137909319 · 1](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51137909319/attempts/1) | [157925653167](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51137909319/job/157925653167) |

**Controls.** In private copies of each pair, simulate a successful run. A skipped job, empty steps, a failed build, a different attempt, a boolean attempt and the other commit each blocked comparison. Both simulated complete sequences matched with `HOLD`. The first 83 [tests](https://github.com/vjsequi/renewable-energy-intelligence/blob/8a02aa351c1726febf1823158b2ca88b01fd47e5/tests/build_review/test_actions_evidence.py) failed before the checker existed. Eleven more exposed contradictory URLs, mixed response shapes, an unexpected workflow dependency and a different runner label. All 94 passed after correction. The expected setup and completion step names remain unconfirmed on a successful hosted run.

**Builds.** In each of two fresh private clones at 8a02aa3, deny IP sockets and repeat the [portable and pinned builds](https://github.com/vjsequi/renewable-energy-intelligence/blob/8a02aa351c1726febf1823158b2ca88b01fd47e5/ci/README.md#build-and-test-a-candidate). Each passed 26 dashboard and four synthetic release checks. Reports matched within each profile. The profiles agreed on all shared inputs and checks. All 466 files matched before and after each build.

| SHA-256 | Digest |
| --- | --- |
| Full checkout archive | `e950cad19406e9c1e26bf2aa8b5460b1ddcf6c56e0abc39a817dd8b139abe95f` |
| Selected source export at 8a02aa3 | `fdebc86c5d0d01d16d1d0948e62bd6d2ee5b897c1130e6d2acdc12b3c851e902` |
| Portable report | `d9ba3d55b911f80380944ed5e33acf1365340a37006132a325d61a6f058b4c75` |
| Pinned report | `38ec4a870b6b96fffd98e074de2e598dfffcc4b8c40f04082ccae69b03d1670f` |

**Regression.** The first [handoff run](../specs/001-portfolio-operations/security/stage-5-handoff.md#repeat-either-selection) exhausted temporary storage after 244 passes with 21 setup errors. Repeat with `-o tmp_path_retention_policy=failed` to discard passing test directories. All 265 original identifiers passed. Split the [focused selection](#component-origin-regression) into four runs covering build, security, contracts and the remaining three directories. All 438 previous Python tests and the 94 new ones passed. The two selections shared 207 cases, giving 590 distinct Python passes. All 26 dashboard tests passed. No skips. The checkout matched after the initial failure and every retest.

**Security.** Repeat the [CI scans](security-review/README.md#checking-scanner-scope) on separate Git exports of `ci` at a55de2c, 2039b1a and 8a02aa3. Bandit 1.9.4 and Ruff 0.17.8 covered four, six and seven Python files respectively. Both exited 1 on all three revisions. The [process warnings](security-review/README.md#other-source-findings) matched the held packet by file, line and rule. Bandit reported B404 twice and B603 once. Ruff reported S603 once. Neither reported a finding in the new checker. The [delivery workflow](https://github.com/vjsequi/renewable-energy-intelligence/blob/8a02aa351c1726febf1823158b2ca88b01fd47e5/.github/workflows/rei-ci.yml) still differs from the [workflow branch](#workflow-identity-regression) despite identical step names. REST metadata cannot prove protected execution, authenticate a builder or bind the artifact. The [held candidate](evidence/a55de2c/README.md) and independent review requirements are unchanged.

## Workflow identity regression

**22 December 2026 · T045 and T039 · Developer tests on `codex/rei-stage5-checkout-status`.** The [launch comparison](#pilot-plan-and-launch-regression) showed why checking the tracked recipe alone was insufficient. At [7befb48](https://github.com/vjsequi/renewable-energy-intelligence/commit/7befb488ad3cc0b28161441520f27b6d5c593ccc), the new [fetch tests](https://github.com/vjsequi/renewable-energy-intelligence/blob/953acead4f596c4eeef842599b68a81df6734af4/tests/build_review/test_workflow_fetch.py#L128) recorded 12 failures and 16 passes. A later workflow revision reached checkout preparation and 11 invalid contexts reached the Git probe. [efa9438](https://github.com/vjsequi/renewable-energy-intelligence/commit/efa9438d940ce978ec2bfb24f8924e6bdb710a61) added [three checks](https://github.com/vjsequi/renewable-energy-intelligence/blob/953acead4f596c4eeef842599b68a81df6734af4/.github/workflows/rei-ci.yml#L27) before Git starts. The workflow commit must equal the event commit. The workflow reference must name the expected repository and file at the nonempty event ref. All 28 fetch tests and four job and status checks passed. Matching contexts covered both allowed branch names.

**Checkout integrity.** At efa9438 all 312 focused Python and 26 dashboard checks passed, but the [full checkout comparison](security-review/README.md#verify-a-clean-reviewer-checkout) failed. Git status missed ignored replay bytecode. The [two denial tests](#handoff-checkout-regression) each reproduced the change in a fresh checkout. At [953acea](https://github.com/vjsequi/renewable-energy-intelligence/blob/953acead4f596c4eeef842599b68a81df6734af4/tests/build_review/test_candidate.py#L16) the child interpreters also use `-B`. All five denial cases passed with both checkouts intact. Repeat the [handoff selection](../specs/001-portfolio-operations/security/stage-5-handoff.md#repeat-either-selection) and [focused commands](#component-origin-regression) in a fresh 953acea checkout. The 265 handoff and 312 focused Python tests shared 207 identifiers. All 370 distinct Python and 26 dashboard tests passed without skips. All 459 files matched before, between and after the suites.

**Build comparison.** Repeat the [offline rehearsal](#fetch-isolation-regression) twice at 953acea. Use the same commit for the event and workflow, the delivery branch ref and the exact workflow path. In each run ten missing, empty or inconsistent context cases and two token denials stopped before Git. A failed status read exited 128 before the builder. The fetch shell receives the synthetic marker before these checks. Among the Git commands only fetch inherited it. Neither the sampled builder nor the saved files contained it. The probe added a private TMPDIR after checking the four launch variables. Two earlier harness attempts stopped on an absent snapshot helper and a failed process observation. Both were excluded from the successful pair.

In a clean checkout repeat `python -I -S -B ci/candidate.py 953acead4f596c4eeef842599b68a81df6734af4 --pinned` twice with the [reviewed tools](https://github.com/vjsequi/renewable-energy-intelligence/blob/953acead4f596c4eeef842599b68a81df6734af4/ci/README.md) and IP sockets denied. Reports matched byte for byte within each pair. Both profiles agreed on the source, material, recipe, inventory and test input digests. Each build passed 26 dashboard and four synthetic release checks. The pinned reports also checked 11 direct and 108 transitive Python pins. The full checkout matched before and after every successful build.

| SHA-256 at [953acea](https://github.com/vjsequi/renewable-energy-intelligence/commit/953acead4f596c4eeef842599b68a81df6734af4) | Digest |
| --- | --- |
| Workflow before local URL substitution | `7d9c0d9d2c609bf93c137d3b14ae6b052a11b44fedbc789c859240f518e0668c` |
| Full checkout archive | `9158d4cb83fe89d4d0c555009047d5ab93e210abe0509357e327d504b0f561bb` |
| Exported source | `fd01e45b8592e6c8bf22140a1d35e1a118ea8fac357a5c52b7f564511d0155b3` |
| Portable report | `d5cef6d717eb2aa14e498e35a65ffacfa142fa722a35b9a297332d83fac17256` |
| Pinned report | `8519630057f05503bf9c35e739111a9e150c0f33bbd83f1deba31751bcc1fc04` |

**Limit.** These checks establish consistency among runner-supplied values. The [source job on the delivery branch](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51135140107/job/157916020121) at 25b946f was skipped. Its result supplies no execution evidence for this branch. Actual workflow identity, branch protection, HTTPS credential handling and builder isolation require separate verification. All four reports retain `HOLD`. The [selected source](evidence/a55de2c/README.md) remains unchanged.

## Pilot plan and launch regression

**22 December 2026 · [87c0468](https://github.com/vjsequi/renewable-energy-intelligence/commit/87c046860e9bacb8fec3fb98d0a16f3a14bc1b45) · Developer evidence.** The [pilot retest](infrastructure-review/README.md#pilot-identity-retest) rejected all nine changes. The [21 inventory tests](../tests/infrastructure_review/test_pilot_plan.py) failed before the comparator existed and passed with it, including omitted, duplicated and replaced resources and incomplete or malformed evidence. Ruff S and Bandit found no issues in the new comparator. The affected selection passed 57 tests across infrastructure review, workload, evidence packet, replay and recovery. The unchanged cost model returned €5.664877 direct and €0.876036 cached for the pilot. Both totals remain incomplete because weather pricing is unknown.

The [T039 selection](../specs/001-portfolio-operations/security/stage-5-handoff.md#repeat-either-selection) passed all 265 expected cases in 143.08 seconds on 87c0468. The [focused selection](#component-origin-regression) passed 438 Python cases in 114.91 seconds and 26 dashboard tests. The two Python selections share 207 identifiers, giving 496 distinct passes. The 21 new checks account for the entire increase over 7cf18ea. The full export SHA-256 `2b0deaf207282f1d4ee4947a4aae6670651b26071ab80d7ef605ce4cbdd5f9dc` matched the 464-file checkout before, between and after testing. The [frozen candidate](evidence/a55de2c/README.md) is unchanged.

**Two workflow files.** Repeat the [local fetch rehearsal](#fetch-isolation-regression) twice using the shell steps from [7befb48](https://github.com/vjsequi/renewable-energy-intelligence/blob/7befb488ad3cc0b28161441520f27b6d5c593ccc/.github/workflows/rei-ci.yml) with 87c0468 as the event commit. Keep the workflow outside the source. Replace only the repository URL with a private local bare copy, allow only Git file transport, deny network sockets and use a synthetic token marker. After a depth-one fetch, check out the exact event commit for the [full comparison](security-review/README.md#verify-a-clean-reviewer-checkout), then run the build step and repeat the comparison. The launcher probe recorded only PATH, HOME, LC_ALL and TZ before setting TMPDIR to the private runner directory.

Both trials rejected seven invalid or absent revisions before building. A failed status read exited 128 without starting the builder. All 464 files matched before and after each successful build. Neither sampled builder environments nor saved files contained the synthetic marker. Each portable run passed 26 dashboard and four release smoke checks. For the direct control, an initial wrapper replaced the tool path with the Terraform tools directory and the build stopped on hold. Restoring the same tool path reproduced the portable report byte for byte.

| SHA-256 input or output | Digest |
| --- | --- |
| [Workflow stored with the source](https://github.com/vjsequi/renewable-energy-intelligence/blob/87c046860e9bacb8fec3fb98d0a16f3a14bc1b45/.github/workflows/rei-ci.yml) | `55c7816724ed3b2eeabf4f22c58e5c88835fadda32b2a2d487f857f6f1130d4d` |
| Prepared workflow before the local URL substitution | `6567536aad93bfe760a1d4e558e63e7d0d425ec5940dfe4fb3c86f977358f5f8` |
| Portable report in all three successful runs | `a329325e9be52ce62dbd45ac2899e69b263404db1f0e2dacdc7d54a8281d539c` |

The [recipe check](../ci/candidate.py) reads the tracked files. Its report identifies the first workflow in both rehearsals and the direct control. It cannot identify the launcher independently. Keep the prepared workflow separate and obtain protected execution evidence before relying on provenance. All reports retain `HOLD`.

## Scanner coverage regression

**22 December 2026 · [7cf18ea](https://github.com/vjsequi/renewable-energy-intelligence/commit/7cf18eaedab55b46829f5a3110e0eaaa057f20ce) · Developer retest.** The [pilot handoff](evidence/a55de2c/README.md#compare-offline) now compares file lists and nine tool exits with the retained results. The first 45 [new tests](../tests/security_review/test_scan_coverage.py) failed without the new mode. Five more caught an empty or unverified inventory and malformed skip, parse or pass counts that the first implementation accepted. All 50 passed after correction. Ruff S and Bandit reported no findings in the comparator.

Using private copies of the frozen packet, change `source.json` one field at a time and recompute its digest and the fixture manifest digest. Keep the original source archive, full export, commit and full export pin unchanged. Each of these 172 trials exited 1 with empty stdout and a hold message.

| Trial | Rejections |
| --- | ---: |
| Replace the whole report with either [earlier report](#earlier-scanner-reports) | 2 |
| Omit each of 65 Python, four CI and seven dashboard entries | 76 |
| Duplicate each entry, including repeated dashboard JSON keys | 76 |
| Remove each exit record and separately flip its value | 18 |

The original packet matched before and after these trials. The [scanner evidence](security-review/README.md#checking-scanner-scope) retained seven exit codes of 1. Only ESLint and inventory generation returned 0. Replaying the updated procedure in a fresh a55de2c clone matched the frozen build report and all 445 files before and after. This is a developer comparison. The hold remains.

On 7cf18ea the [T039 selection](../specs/001-portfolio-operations/security/stage-5-handoff.md#repeat-either-selection) passed all 265 cases in 123.78 seconds. The first launcher stopped before testing because it looked for a temporary list in the wrong directory. Regenerating the list from the verified map reproduced the previous list byte for byte. The [focused selection](#component-origin-regression) with the new tests passed 417 Python cases in 146.51 seconds and 26 dashboard tests. The Python selections overlap by 207 cases. All 462 checkout files matched before, between and after runs. These results leave the [frozen checkout failure](#handoff-checkout-regression) on record.

## Build report regression

**22 December 2026 · ST-10B/C · [6faeb1f](https://github.com/vjsequi/renewable-energy-intelligence/commit/6faeb1fde2aa95a2358941baae084c0fc77e4a00) · Developer evidence.** The [previous procedure](https://github.com/vjsequi/renewable-energy-intelligence/blob/de4c665ca05ee10bb5a5a90d26692a6c9d58073f/ops/evidence/a55de2c/README.md#compare-offline) correctly rejected the [7befb48 report](#fetch-isolation-regression) with the frozen build pin. When the build lead checked that report against its **own** pin alongside the frozen archive and manifest, both separate comparisons passed. This reproduced a selection error using saved files. The documented clean rebuild did not generate a mixed pair.

The [updated handoff](evidence/a55de2c/README.md#compare-offline) also checks that the report belongs to the manifest. With the frozen manifest and its pin fixed, vary the report, report pin and expected revision independently between a55de2c and 7befb48. Only the all-frozen combination matched. All seven other combinations, two portable reports and two missing files failed. In four more scratch copies substitute the later `source`, `digest`, `recipe` or `testInputs` value one at a time. Recompute the report hash, the manifest's `pinnedRecord` and both comparison pins for these fixtures only. All four failed. All 15 denials returned exit 1 and empty stdout. The clean run matched again and retained `HOLD`.

The build lead compared both [Git exports](../ci/README.md#build-and-test-a-candidate). Only the workflow changed in the recipe. The source tar grew from 166 to 170 files with four added evidence files and four changed documents. All seven test files had identical Git blobs and modes. Of the 105 changed test archive bytes, 37 were in the commit comment, 44 in timestamps and 24 in header checksums. Archiving each tree with `--mtime=2000-01-01T00:00:00Z` removed the difference. Keep the original commit-specific test archive digests for review.

### Earlier scanner reports

In separate copies of the six-report packet, substitute `source.json` or `secrets.json` from [7b20d84](evidence/7b20d84/manifest.json) or [ab4b5a2](evidence/ab4b5a2/manifest.json). The frozen manifest rejected each file substitution. Replacing the recorded file hash also failed against the original manifest pin. Only in a scratch fixture with a newly computed manifest pin did both older source reports match the byte checks despite missing `ci` and `exits`. The secret reports still failed the history check. The other four files matched across revisions as recorded in the [manifest](evidence/a55de2c/manifest.json). A reviewer must check what the scans cover before retaining a new manifest pin.

For [a55de2c](evidence/a55de2c/source.json) compare the unique `bandit.files` to all `.py` entries in the selected tar, `eslint.files` keys to dashboard JavaScript paths, and `ci.files` to the Python paths in `git ls-tree -r --name-only a55de2c -- ci`. All 65, seven and four paths respectively matched, with nine exit records. Against these same inputs, ab4b5a2 covered 65 and seven, while 7b20d84 covered 59 and seven. Neither older report listed CI files or exit codes. A file list cannot establish actual execution or resolve reported findings.

## Handoff checkout regression

**22 December 2026 · T039 and T045 · Developer retest.** Repeat the [265-case selection](../specs/001-portfolio-operations/security/stage-5-handoff.md#repeat-either-selection) in a fresh [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e) clone with the [checkout comparison](security-review/README.md#verify-a-clean-reviewer-checkout) before and after. All identifiers matched and all 265 passed in 99.61 seconds. Git status was clean. The second comparison **failed** on ignored `ci/__pycache__/replay.cpython-312.pyc`. A separate fresh clone kept all 445 files intact across the updated pinned build procedure.

At de4c665, run `test_st10b_no_floating_or_different_commit` and `test_st10c_missing_node_tool_never_reports_success` from [test_candidate.py](https://github.com/vjsequi/renewable-energy-intelligence/blob/de4c665ca05ee10bb5a5a90d26692a6c9d58073f/tests/build_review/test_candidate.py#L70) in separate clean clones using `python -I -B -m pytest -p no:cacheprovider`. Each child imported the replay module before reporting the expected denial. The parent interpreter's `-B` did not apply to the children. Both clones failed the comparison. At [6faeb1f](https://github.com/vjsequi/renewable-energy-intelligence/blob/6faeb1fde2aa95a2358941baae084c0fc77e4a00/tests/build_review/test_candidate.py#L15) the three invocations share the same interpreter flags. All five denial instances passed again and both clones matched.

On a fresh 6faeb1f checkout repeat the same `cases.txt` selection as a developer regression, keeping the [original handoff](../specs/001-portfolio-operations/security/stage-5-handoff.md) at a55de2c. The 265 identifiers matched in 138.16 seconds. The [focused selection](#component-origin-regression) passed all 335 previous Python tests and the 32 [new comparisons](../tests/security_review/test_build_pair.py) in 121.87 seconds. All 26 dashboard tests passed. No skips. The suites overlap. The full 461-file comparison matched before, between and after the two selections against `cf221b1901f6575b50ef2cac542a25eed6bdc90f9952ea7c34592f2d8064bdaf`. These local checks leave the selected build and all review gates unchanged.

## Fetch isolation regression

**22 December 2026 · ST-10B · [7befb48](https://github.com/vjsequi/renewable-energy-intelligence/commit/7befb488ad3cc0b28161441520f27b6d5c593ccc) on `codex/rei-stage5-checkout-status`.** At 572d137 the [local fixture](https://github.com/vjsequi/renewable-energy-intelligence/blob/7befb488ad3cc0b28161441520f27b6d5c593ccc/tests/build_review/test_workflow_fetch.py) let a readable repository finish the fetch step with no token, an empty token, a tag object or a tree. Git initialisation inherited the synthetic marker. An interim fix exposed the marker in a shell trace. The [revised step](https://github.com/vjsequi/renewable-energy-intelligence/blob/7befb488ad3cc0b28161441520f27b6d5c593ccc/.github/workflows/rei-ci.yml#L21) checks token presence and length, exports it only for fetch and compares the resolved commit with the event ID before checkout. The activation guard and read permission are unchanged.

Repeat the [focused selection](#component-origin-regression) at 7befb48. All 299 Python tests including 15 new fetch cases passed in 85.34 seconds. All 26 dashboard tests passed. No skips. In two further local rehearsals the build worker ran the workflow shell against a disposable Git repository with file transport only. Of the observed Git invocations only fetch inherited the marker. It was absent from the builder, saved files and logs. The launcher added `TMPDIR` under the temporary home. Eleven failure trials stopped before the builder. File transport cannot test GitHub HTTPS authentication, the credential helper or hosted runner isolation.

Both rehearsals reproduced the delivery lead's portable report SHA-256 `28240c32a53a062c3186cb706e844f4b9bd2184e6d31cb4991abcd0366e0f6fb`. The pinned report SHA-256 was `c1bf5ccdba178877e240cd47e6017a1c7b9ca7ebc3860934ab95e51a1c2be98e`. Both profiles reported 26 dashboard and four synthetic release checks, the same source tar `b59fff6998dd9eebd97d906581a371e68f973e639dbccf3e09c713d370aa8d36` and workflow `6567536aad93bfe760a1d4e558e63e7d0d425ec5940dfe4fb3c86f977358f5f8`. Both retained the hold.

## Full checkout regression

**22 December 2026 · ST-10B · [c9b0102](https://github.com/vjsequi/renewable-energy-intelligence/commit/c9b01022bcc474de7626be6c0e79b5f08f23a50a) on `codex/001-portfolio-lld`.** Repeat the [focused selection](#component-origin-regression) here separately. All 320 earlier Python cases and 15 new [checkout cases](../tests/security_review/test_reconcile.py) passed in 90.64 seconds. All 26 dashboard tests passed. No skips. Bandit and Ruff S reported no findings in the comparator. The two branch selections overlap.

The [review procedure](security-review/README.md#verify-a-clean-reviewer-checkout) matched all 445 files in a disposable local clone of a55de2c. The source and test exports matched the [manifest](evidence/a55de2c/manifest.json). Flip the first bit of each of the six recipe and material files, then `tests/dashboard/day.test.mjs`, `tests/fixtures/release.py`, `services/calendar.py` and `config/sites.yaml`, restoring after each trial. Add a synthetic ignored `ci/__pycache__/replay.cpython-312.pyc` separately. All eleven comparisons exited 1 with empty stdout and a hold message. The restored checkout matched.

In three more disposable clones at a55de2c, compare before and after each command below. Set `revision` to the full commit and keep outputs outside the clone. The [pinned build](evidence/a55de2c/README.md#compare-offline) reproduced the saved report. Each report matched the recipe, materials and test inputs, with 26 dashboard tests and four synthetic release checks. All three reported a hold and Git reported clean status. Only the control left ignored bytecode, which the external comparison rejected. This reproduces a way the file can arise. Its origin in the earlier checkout is unknown.

| Developer trial | Command | Report SHA-256 | Checkout after build |
| --- | --- | --- | --- |
| Pinned | `python -I -B ci/candidate.py "$revision" --pinned` | `9f8b0ed5fbaf1f0f35d68995780dbc734fa55a293924a947090b308b2f956bb7` | Matched |
| Portable | `python -I -S -B ci/candidate.py "$revision"` | `c35e8fe712a97dfa84fe54eccb595b2004eb1391528936cb71a5d4a28c3eb603` | Matched |
| Disposable control | `python -I -S ci/candidate.py "$revision"` | Same as portable | Rejected |

## Scanner and handoff regression

**22 December 2026 · ST-10A/B/C · Developer checks.** At [81c9929](https://github.com/vjsequi/renewable-energy-intelligence/commit/81c992981b0945817ef6d5b58d44fd6557891836) the [scanner procedure](../ci/README.md#check-the-dependencies-of-the-scanning-tools) produced 36,124 bytes with SHA-256 `29e8efc119a641f2e806bd59878098a178af45d33f8d731d1547526a4643d9b0`. Regular non-executable copies from the saved archives gave identical output before and after the following trials. For each tool and the manifest, change one byte, remove the file and replace it with a symlink to the correct bytes, restoring after each trial. Swap each pair of tools. All 15 trials exited 1 with empty stdout and the same hold message.

The [tests](../tests/build_review/test_scanner_inventory.py) first failed with no reader. A later test showed that a simulated omission after parsing still produced a report. The reader now checks the [extracted rows](evidence/a55de2c/README.md#scanner-and-terraform-comparison) as well as the files. Repeat the [focused selection](#component-origin-regression) at 81c9929. All 281 earlier cases and 39 new ones passed in 79.26 seconds. All 26 dashboard tests passed. Neither suite skipped a case. Bandit and Ruff S reported no findings in the new reader.

In a separate clean checkout at [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e), the [packet and pinned build](evidence/a55de2c/README.md#compare-offline) matched. The portable profile agreed on the source tar, recipe, materials, test inputs and inventory identifier. Each ran 26 dashboard tests and four synthetic release checks. The [T039 selection](../specs/001-portfolio-operations/security/stage-5-handoff.md#repeat-either-selection) matched all 265 expected identifiers with no failures or skips in 96.24 seconds. The selections overlap. Neither branch correction below is in the held build.

## Checkout status regression

**22 December 2026 · ST-10B · [572d137](https://github.com/vjsequi/renewable-energy-intelligence/commit/572d1379101bd517d269cc98e6c666a1f406c680) on `codex/rei-stage5-checkout-status`.** The original shell tested whether the output of `git status` was empty. The [failure fixture](https://github.com/vjsequi/renewable-energy-intelligence/blob/572d1379101bd517d269cc98e6c666a1f406c680/tests/build_review/test_candidate.py#L119) returned exit 128 with no output and the builder still started. The [fix](https://github.com/vjsequi/renewable-energy-intelligence/blob/572d1379101bd517d269cc98e6c666a1f406c680/.github/workflows/rei-ci.yml#L36) captures the output in a separate assignment so the shell checks Git's exit status before testing for changes. Permissions and activation conditions are unchanged.

The three fixtures and the workflow guard passed. Repeat the following selection at 572d137. All 74 cases passed. In a depth-one local fetch with file transport only, no token and a private home, route the status command alone to an absent Git directory. The job step stopped at 128 with no measurement. A dirty tree stopped at 1. Both clean runs reproduced the portable result with 26 dashboard tests and four synthetic release checks. The pinned profile agreed on the source tar digest `7854549894d96a1a71b8b78948333a51ed7b9e282d3423ae8e6fe27c89fae134`. This is a local workflow rehearsal on a separate branch. No hosted build or approval is claimed.

~~~bash
python -I -B -m pytest -q -p no:cacheprovider tests/build_review/test_candidate*.py \
  tests/contract/{test_offline_build,test_provenance,test_release_reports,test_evidence_packet,test_source_inputs}.py
~~~

## Sender pipe ownership

The platform worker used [d5f50a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/d5f50a955f87d482bae3cb32cb2d337ec68c2930) with Linux and CPython 3.12.14. An immediate startup assertion failed. A diagnostic repeat caught an early command-line comparison. Wait for the expected isolated interpreter command and initial pipe read before inspecting the coordinator and six real children. Sixteen startup trials then passed. Across those seven processes each of the twelve data pipes had one reader and one writer in the expected pair.

With fresh children per case, EOF before a header produced six status 1 exits. A blank header caused a connection error. An opening bracket without a newline left six simultaneous reads waiting until the shared 30-second deadline. It fired after 30.0048 seconds and all six children were killed. Cleanup took 0.0058 seconds. Every trial reaped all children, joined all workers and closed the twelve parent endpoints. The 48-second supervisor adopted no children. The [earlier trials](#sender-deadline-regression) cover other failure modes. These startup observations cannot establish ownership outside the inspected processes or service latency.

## Advisory inventory regression

**22 December 2026 · ST-10A and ST-10C · [12aea35](https://github.com/vjsequi/renewable-energy-intelligence/commit/12aea356fa2dd7fc4b7476de7b6e7c1c087d89f7).** Run the [offline procedure](../ci/README.md#prepare-the-offline-advisory-inventory) for the same four installations as the [component origin regression](#component-origin-regression). Each produced 188,072 bytes with SHA-256 `02efdfba67cfcd5da4e22da09d8aa03cf2f568092fa7832025ce4c2e3f82b6e9`. The original a55de2c source export still matched byte for byte and the held packet passed its developer recheck. The reader and tests are outside that selection.

The build worker derived 969 distinct keys directly from the six supplier documents, lock, helper record, Terraform module inventory and interpreter observations. The delivery lead matched all 969, then accounted for Git, Node, uv and five manifest inputs. The local digests for all four builder tools including Python and all five inputs matched. The [977 uses](evidence/a55de2c/README.md#advisory-inventory-by-parent) exclude the [internal modules of three scanning tools](evidence/a55de2c/README.md#go-dependencies-in-the-scanning-tools).

The [tests](../tests/build_review/test_advisory_inventory.py) first failed on the missing reader and later on missing input digests in the report. After both changes, repeat the focused command below under `Component origin regression` at 12aea35. All 270 earlier Python cases and 11 new cases passed in 99.89 seconds. All 26 dashboard tests passed. Neither suite skipped a case. Ruff S and Bandit reported no findings in the new reader.

In a disposable copy, replace each of the manifest, lock, advisory snapshot, Terraform module table and two supplier reports in turn. Append a space, remove the file and substitute a symbolic link to the correct bytes, restoring the original between trials. Also swap the two command arguments. Each of the 19 trials returned exit 1, empty stdout and a generic hold. Controls before and after produced identical bytes. This exercise verifies input consistency. It grants no approval.

## Component origin regression

**22 December 2026 · [31063bf](https://github.com/vjsequi/renewable-energy-intelligence/commit/31063bf48f69cd1d2a988fcc337673eeeef4fc7e) · ST-10A and ST-10C.** The [path reader](../ci/README.md#trace-cargo-components-without-individual-hashes) checked the two fixed-order installations, the offline regression environment and the working environment. The four reports were identical at 4,542 bytes with SHA-256 `f61ae41c8f390ed821bd42f3d277d23553751459f665ce7c70776e0198e3a2af`. Default output still matched the earlier 51,539 bytes. A second calculation checked each chain against the original 1,304 edges and found no shorter route. All 41 required entries and the one excluded entry matched the [supplier evidence](evidence/a55de2c/README.md#component-origins-and-remaining-gaps). Changing any individual pinned document, including either outside the Cargo report, caused a hold and empty stdout.

The first 15 [new tests](../tests/build_review/test_supplier_paths.py) failed before the option existed. A further fixture showed that a child could claim the root directory. Only the root may now use `file://.` in these inventories. The expanded tests also check that filtering preserves the other pins. While repeating the Go comparison, the long scratch path prevented GnuPG from completing key import. A short private path worked with identical offline settings and no agent startup.

The focused selection passed 270 Python tests and 26 dashboard tests with no skips. The earlier 268 Python cases are included. Bandit and Ruff S reported no findings in the changed reader. Repeat at 31063bf in the [offline test environment](#integrated-source-regression). The frozen T039 selection and its release hold are unchanged.

~~~bash
set -euo pipefail
python -I -B -m pytest -q -p no:cacheprovider \
  tests/build_review tests/security_review tests/forecast_review tests/detector_review tests/infrastructure_review \
  tests/contract/{test_controls,test_offline_build,test_provenance,test_evidence_packet,test_release_reports,test_release_rehearsal,test_evidence_denial,test_source_inputs}.py
node --test tests/dashboard/*.mjs
~~~

## Sender deadline regression

**22 December 2026 · [d5f50a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/d5f50a955f87d482bae3cb32cb2d337ec68c2930) on `codex/rei-stage5-sender-deadline`.** The [original read failure](security-review/README.md#sender-response-timing) also occurred in the parent source at [85d6426](https://github.com/vjsequi/renewable-energy-intelligence/commit/85d6426b87354b342df6fdb8f822ee66845ffa0b). Its replay file matched a55de2c byte for byte. With sender doubles, a missing site, an extra report or a duplicate replacing another site each reached the original callback. A first check of the new guard expected different exception wording. We verified the guard rejected all three cases and corrected the test expectation.

The [separate correction](https://github.com/vjsequi/renewable-energy-intelligence/blob/d5f50a955f87d482bae3cb32cb2d337ec68c2930/simulator/site_replay.py) checks membership before issuing tokens and requires a complete acknowledgement per site. The sites share 30 seconds per frame because one sender can need three attempts and two pauses. Killing the fixed children releases their pipe ends before the coordinator joins the threads. This assumes the children own those ends exclusively. Shutdown, callbacks and service latency outside the lab require separate measurements. Earlier reports may already be accepted at the receiver when a batch stops.

The [15 new tests](https://github.com/vjsequi/renewable-energy-intelligence/blob/d5f50a955f87d482bae3cb32cb2d337ec68c2930/tests/security_review/test_sender_deadline.py) cover seven malformed replies, four stalls, one shared deadline and three membership failures. Four additional local trials used six disposable Python children and a 0.65-second test deadline. Silence, a partial reply with the pipe open and a blocked write timed out. A truncated reply at EOF raised a connection error. In every trial all six exited, no worker thread remained, the receipt file stayed empty and the callback count was zero.

The implementation and test files committed at d5f50a9 passed 76 tests in 87.46 seconds without skips. Repeat in a clean checkout using the offline test environment. This includes the lost acknowledgement retry and all 288 intervals of the six-site day. Bandit B404 stayed at line 7. B603 and Ruff S603 moved from line 133 to 136 with the fixed process launch. Their review remains open.

~~~bash
test "$(git rev-parse HEAD)" = d5f50a955f87d482bae3cb32cb2d337ec68c2930 || exit 1
python -I -B -m pytest -q -p no:cacheprovider tests/security_review \
  tests/contract/test_site_replay.py tests/integration/test_portfolio_replay.py tests/unit/test_site_map.py
~~~

This branch has no release status. Keep its results separate from a55de2c. Repeat the build, scans and handoff for any replacement candidate.

## Source review regression

**22 December 2026 · Developer checks.** The [source review](security-review/README.md#frozen-source-retest) covers the [held candidate](evidence/a55de2c/README.md) and the separate CI scripts at the same revision. The application, test selector, build inputs and recorded packet stayed fixed.

1. In a clean detached checkout of `a55de2cbc420debf0fc904c2bf3f1c7d90d3764e`, the [T039 procedure](../specs/001-portfolio-operations/security/stage-5-handoff.md) passed all 265 tests in 101.04 seconds. The class and test names exactly matched the prior selection and included all 169 release tests.
2. The [pinned procedure](evidence/a55de2c/README.md#compare-offline) reproduced the archive with SHA-256 `7e077f1deae4b828b00b198d1a935275dcb08d8dfd413883a2737c5a4755f96c`. In a disposable tool directory an inert substitute for Node made the real pinned command exit 1 with only `HOLD. Candidate check failed.` and empty standard output. The original and restored tool runs produced identical measurement files with SHA-256 `9f8b0ed5fbaf1f0f35d68995780dbc734fa55a293924a947090b308b2f956bb7`. This exercises local pin checks. The builder identity remains unverified.
3. A separate detached checkout of the candidate with only the four additional test files below passed all 13 supplemental checks. To repeat, run this block from the evidence revision. Set `trial` to a fresh detached worktree of the exact candidate and use the offline Python environment. Keep the modified test checkout separate from pinned measurements.

~~~bash
set -euo pipefail
umask 077
extra=(tests/build_review/test_candidate_process.py
       tests/security_review/test_{replay_rendering,sender_boundary,simulation_seeds}.py)
git archive --format=tar HEAD -- "${extra[@]}" | tar -x -C "${trial:?}"
cd "$trial"
test "$(git rev-parse HEAD)" = a55de2cbc420debf0fc904c2bf3f1c7d90d3764e
python -I -B -m pytest -q -rs -p no:cacheprovider "${extra[@]}"
git diff --exit-code
~~~

The working branch passed 331 distinct focused Python tests and 26 dashboard tests with no skips. The Python selection shares 218 test names with the frozen handoff. Keep the two totals separate. [Browser qualification](../tests/browser/qualify.py) also passed at both widths in the source review. To repeat the focused selection with the [local test environment](#integrated-source-regression), use Bash from the repository root.

~~~bash
set -euo pipefail
python -I -B -m pytest -q -rs -p no:cacheprovider \
  tests/security_review tests/build_review tests/infrastructure_review tests/detector_review tests/forecast_review \
  tests/contract/{test_evidence_packet,test_offline_build,test_provenance,test_controls,test_site_replay,test_source_inputs,test_outlook,test_release_reports,test_release_rehearsal,test_evidence_denial}.py \
  tests/unit/test_site_map.py tests/integration/{test_recovery,test_portfolio_replay,test_outlook,test_refresh,test_investigations,test_windows}.py
node --test tests/dashboard/*.mjs
~~~

## Journal and advisory retest

**22 December 2026 · [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e) · Stage 5 developer evidence · HOLD.** The [T045 packet](evidence/a55de2c/README.md) records the selected source and scanner outcomes. The [T039 handoff](../specs/001-portfolio-operations/security/stage-5-handoff.md) links the [separate reviews](#separate-review-records). The commit containing this note is outside the selected build.

- **Original failures.** At `fffec0e` the existing 468 checks passed again. A reviewer reproduced reuse of an earlier synthetic review after a missing or offset-free advisory time raised an exception before quarantine. The next seven clock tests failed on unchanged verifier code at `b478206`. Ten new journal tests also failed there. Restore refused the writes but left no separate denial.
- **First correction.** [44fd07a](https://github.com/vjsequi/renewable-energy-intelligence/commit/44fd07a5abf7dc4df2ffb5f5ed991dac5422df5b) passed 485 tests. A review against CTRL-09 found the configured journal release absent. CTRL-10 review attempts with unusable times also needed explicit denial. Three new review cases raised time errors. Four new invalid release checks and ten journal setups could not supply a release to the old constructor. The original records remain separate from the retest.
- **Corrected behavior.** [ST-09B](../tests/contract/test_evidence_denial.py) covers three roles attempting to change receipts, evidence or expiry. Each refusal retains the original and appends a restricted event with the configured release before consuming any backup row. Denial records expire after 30 days. [ST-10D](../tests/contract/test_release_rehearsal.py) preserves quarantine for affected and unresolved advisories when incident time is unavailable. An untimed verification is denied, keeps prior evidence and cannot count as meeting the one-hour objective. The local journal exercises receipt metadata. It provides no evidence of physical IAM enforcement or external log coverage.
- **Retest.** All 102 focused checks passed. The [full procedure](#integrated-source-regression) passed 492 Python tests in 535.766 s per JUnit and 26 dashboard tests. All 492 collected identifiers matched the report with no duplicates or skips. Their sorted SHA-256 was `cd57a4480383da484f74912fed0c1041d94bc72c6647b638717bebb4ec299c3c`. Both review subsets passed separately. Ruff lint and formatting passed. Nine mocked Terraform plans passed. The [six-month assessment](../simulator/assessment/results.md) and [cost model](infrastructure-review/README.md) reproduced the prior reports byte for byte. These local measurements establish neither real forecast accuracy nor actual billing.

## Integrated source regression

**Stage 5 in progress · 22 December 2026 · [ab4b5a2](https://github.com/vjsequi/renewable-energy-intelligence/commit/ab4b5a2bcf64a5410db54641eb6cb2fea7193e61)**. After the [six approved merges](../DELIVERY.md#approved-integration-on-22-december-2026), the delivery lead ran the full suite in a clean detached checkout of the merged source. Use Linux CPython 3.12.14 with the [fixed installation order](toolchain-checks.md#reproduce-both-full-installations) at the original install path, an isolated home, UTC, offline uv, disabled dbt telemetry and the project's socket guard. Use Node 24.22.3 for the dashboard.

~~~bash
python -m pytest -q -rs --junitxml=results.xml
node --test tests/dashboard/*.mjs
ruff check --no-cache analytics ci clients collectors ops services simulator tests
ruff format --check --no-cache analytics ci clients collectors ops services simulator tests
~~~

All 362 Python tests passed in 244.74 seconds and all 26 dashboard tests passed with no skips. A repeat count corrected the earlier description of the 145 files. Lint covered 129 Python files. Formatting covered those files and 16 Markdown files. Both checks passed. The [developer index](../specs/001-portfolio-operations/security/stage-5-integrated.md) maps 81 executed instances to the 37 planned security cases. These counts include the merged workstreams. Do not add earlier runs.

A separate focused rerun passed 75 build, security, evidence, provenance, launcher and recovery checks in 12.77 seconds while preparing this record. These overlap the full suite.

The [source and installation checks](evidence/ab4b5a2/README.md) retain two incomplete Terraform test setups and the successful retest of all eight mock plans. Security-specific scans still flagged source findings, historical verification metadata and six infrastructure policy failures. T045 awaits independent evidence and T039 remains open. Any changed release input requires retesting. The [separate review records](#separate-review-records) remain pending.

## Installed package records

**22 December 2026 · [017fc93](https://github.com/vjsequi/renewable-energy-intelligence/commit/017fc93387de530d04e16a22f1b898ded3f22902) · T045 and T039.** The delivery lead applied the [strict comparator](../ci/README.md#check-the-installed-package-records) to the two inactive Linux installations built for [ab4b5a2](evidence/ab4b5a2/README.md). The comparator and tests are outside the source archive. Their results supplement the [37-case index](../specs/001-portfolio-operations/security/stage-5-integrated.md). They do not change the measured revision or count as independent assurance.

The ordinary comparison exited 0 and preserved the prior tree fingerprint. The strict check exited 1 with `recordHashesVerified=false` and `promotion=HOLD`. Each tree contained 118 installed distributions, 118 self rows and 13,491 hashed file claims. A separate developer calculation also found three mismatches over the same two paths per tree. Every other hashed row matched its recorded size and SHA-256.

| Installed file | Installed owner and bytes | Conflicting claims per installation |
| --- | --- | --- |
| `dbt/__init__.py` | dbt-core 1.11.17, 341 bytes | dbt-bigquery 1.11.3 and dbt-duckdb 1.12.0 each expect 76 bytes |
| `dbt/adapters/__init__.py` | dbt-adapters 1.25.0, 252 bytes | dbt-duckdb 1.12.0 expects 76 bytes |

The third shared file, `dbt/include/__init__.py`, agreed across owners. See the [installation-order comparison](toolchain-checks.md#reproduce-the-installation-order-difference). Matching local RECORDs alone cannot authenticate packages. Keep these discrepancies open for independent review.

Eleven new checks initially failed because the strict mode was absent. A twelfth showed that a missing RECORD exposed a synthetic local directory name in diagnostics. The corrected helper reports a generic failure for unreadable inputs and omits package paths. The [positive case](https://github.com/vjsequi/renewable-energy-intelligence/blob/017fc93387de530d04e16a22f1b898ded3f22902/tests/build_review/test_installed.py#L175), [identical but inconsistent trees](https://github.com/vjsequi/renewable-energy-intelligence/blob/017fc93387de530d04e16a22f1b898ded3f22902/tests/build_review/test_installed.py#L189), [invalid rows](https://github.com/vjsequi/renewable-energy-intelligence/blob/017fc93387de530d04e16a22f1b898ded3f22902/tests/build_review/test_installed.py#L214) and [missing record](https://github.com/vjsequi/renewable-energy-intelligence/blob/017fc93387de530d04e16a22f1b898ded3f22902/tests/build_review/test_installed.py#L233) all passed on retest. Standard lint and formatting passed. Bandit and Ruff S reported no findings on the changed comparator. Gitleaks found no matches under `ci` or `tests/build_review`. These checks do not clear other source or infrastructure findings.

Using the same offline environment as the integrated regression, this targeted run passed **118 checks** in 51.21 seconds with no skips. The run covered 43 build, 21 security, 23 contract, four recovery, 15 cost, nine forecast and three detector checks. Do not add these results to the earlier full regression.

~~~bash
python -m pytest -q -rs tests/build_review tests/security_review \
  tests/contract/test_{release_rehearsal,evidence_packet,provenance,offline_build}.py \
  tests/integration/test_recovery.py tests/infrastructure_review tests/forecast_review \
  tests/detector_review
~~~

## Separate directories trial

**22 December 2026 · [3faa513](https://github.com/vjsequi/renewable-energy-intelligence/commit/3faa51361ca34e6b8909cbaceef96941948a030c) · T045 and T039 · HOLD.** The [dbt file ownership experiment](dbt-ownership.md) tested the same pins in a disposable installation. All 24 single-directory orders left at least two mismatches. Separate package directories reconciled 13,491 file claims per installation, but uv saw 115 packages and the single-root verifier rejected the pair. Python saw 118 installed distributions. Preserve the failed checks. This layout has no release approval.

The delivery lead ran a clean detached checkout with the trial interpreter restored at the original absolute path, UTC, a private home, offline uv, dbt telemetry disabled and the pytest socket guard. Run `python -B -m pytest -q -rs --junitxml=results.xml` and `node --test tests/dashboard/*.mjs`. The Python run began at 08:16:07 UTC and passed **374 tests** in 225.39 seconds per pytest. The Node 24.22.3 run passed **26 tests**. No skips or failures. The checkout stayed clean.

The Python counts were 132 integration, 105 contract, 42 unit, four load, 43 build, 21 security, 15 infrastructure, nine forecast and three detector tests. Matching JUnit module and parameterized test names against the merged regression confirmed all 362 earlier instances, including the 81 in the [security case index](../specs/001-portfolio-operations/security/stage-5-integrated.md). The 12 additional instances cover [ST-10A through ST-10C](https://github.com/vjsequi/renewable-energy-intelligence/blob/017fc93387de530d04e16a22f1b898ded3f22902/tests/build_review/test_installed.py#L175). Their fixtures test the comparator. The real installation failures are separate from the fixture outcomes. No measured archive, deployed behavior or independent assessment is superseded by the trial.

## Package discovery regression

**22 December 2026 · [15be47b](https://github.com/vjsequi/renewable-energy-intelligence/commit/15be47bbc261f25e9f711f98e07043d0ace1bffb) · T045 and T039 · HOLD.** The [discovery retest](dbt-ownership.md#package-discovery-retest) accounts for all 118 packages on the trial pair. The ordinary uv check still misses three. The original installations still fail the file check. Keep these results separate from the passing regression tests.

The delivery lead added [15 ST-10A through ST-10C cases](https://github.com/vjsequi/renewable-energy-intelligence/blob/15be47bbc261f25e9f711f98e07043d0ace1bffb/tests/build_review/test_installed.py#L274). Eleven initially failed because the checker lacked the explicit trial option. Two of four further cases exposed acceptance of a renamed metadata directory and an unrelated file in a nested root. The checker now validates the directory name and limits nested ownership to dbt and the package's own metadata.

- The ordinary Linux CPython 3.12.14 environment passed 106 focused tests in 34.81 seconds. Run `python -m pytest -q -rs tests/build_review tests/security_review tests/contract/test_{evidence_packet,release_rehearsal,offline_build,provenance}.py tests/integration/test_recovery.py` under Bash.
- A clean detached checkout used the [previous trial procedure](#separate-directories-trial) with the same isolated interpreter and network restrictions. The full run began at 08:31:18 UTC. Pytest passed **389 tests** in 219.75 seconds. Node 24.22.3 passed **26 dashboard tests**. There were no failures or skips. The checkout remained clean.
- Matching JUnit class and test names confirmed all 374 prior instances and all 106 focused cases in the 389. The 15 additions bring the build tests to 58. The remaining counts were unchanged, including 21 security, 15 infrastructure, nine forecast and three detector tests. This run used the trial layout for developer testing only. Independent assurance and QA remain pending.

## Metadata placement regression

**22 December 2026 · [dd92a57](https://github.com/vjsequi/renewable-energy-intelligence/commit/dd92a57f8074439588721ea8a07800b77764af0f) · T045 and T039 · HOLD.** The [four-tree comparison and omission control](dbt-ownership.md#metadata-placement-trial) explain why successful package checks still need an import test. Standard uv and pip checks passed on both trial copies and on a broken copy without the path file. The comparator and interpreter rejected the broken copy.

### Developer build evidence

- For the local source comparison, run `git archive --format=tar dd92a57f8074439588721ea8a07800b77764af0f analytics clients collectors config ops services simulator terraform pyproject.toml uv.lock`. Two local worktrees sharing the Git store produced identical 166-file archives with SHA-256 `26717fb1dc1842ed659f317f4a5d2ee44c0fa41063ef040d54067f1cb34ccf86`. All regular files matched the detached checkout. Seven paths under `ops` differed from the integrated source, all documentation or evidence. The archive excludes `ci` and tests. Keep the earlier manifest bound to its own source.
- The project file and Python and Terraform locks matched the prior inputs. Two offline [CycloneDX exports](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd92a57f8074439588721ea8a07800b77764af0f/ci/replay.py#L78) in separate temporary homes reproduced the [recorded SBOM digest](evidence/ab4b5a2/manifest.json). All 534 distribution URLs and hashes matched the lock across 11 direct and 108 transitive components. Excluding conditional `tzdata` left the same 118 names and versions as both Linux inventories. This comparison cannot authenticate downloads.
- Bandit with suppressions ignored and Ruff security checks reported no findings in `ci/installed.py`. Gitleaks found no matches in `ci` or `tests/build_review`. No fresh advisory assessment, independent scan disposition, authenticated builder or deployable artifact is claimed. The [open findings](../DELIVERY.md#release-evidence-and-blockers) still apply.

### Developer tests

Eleven [ST-10A and ST-10B fixtures](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd92a57f8074439588721ea8a07800b77764af0f/tests/build_review/test_installed.py#L378) failed before the checker recognized the relocation option. All passed afterward. The checker rejected two copies with the same altered file even when both installed records supplied a matching new hash. The [focused command](#package-discovery-regression) passed 117 tests in 42.11 seconds in the ordinary Linux test environment. The initial pip list wrapper invocation lacked a required argument. It produced no inventory. The corrected invocation supplied `list` and repeated all three controls.

With the first functional copy at the original install path, repeat the [isolated regression](#separate-directories-trial) on a clean detached checkout of `dd92a57`. The run started at 08:45:46 UTC. **400 Python tests passed** in 249.38 seconds per pytest and **26 dashboard tests passed** under Node 24.22.3. No failures or skips. The checkout stayed clean.

The JUnit results included all 389 previous instances and all 117 focused instances. The 11 additions brought the build count to 69. The remaining counts were 132 integration, 105 contract, 42 unit, 21 security, 15 infrastructure, nine forecast, four load and three detector tests. Matching case IDs, source files and parameterized names against the [merged security index](../specs/001-portfolio-operations/security/stage-5-integrated.md) confirmed all 81 indexed instances across all 37 cases. Their linked test files were byte-identical. This is developer coverage. The [separate reviews](#separate-review-records) remain pending.

## Infrastructure regression

**22 December 2026 · [9903650](https://github.com/vjsequi/renewable-energy-intelligence/commit/99036501c7b0a39b2fa9c9b54531a5b794688430) · T045 and T039 · HOLD.** The delivery lead verified that the resource declarations, lock, identity settings, delivery settings and roster matched `cc4e5f7`. Nine mock Terraform tests passed, including three expected input rejections. Eleven [incorrect configurations](infrastructure-review/README.md#reproduce-the-eleven-counterexamples) passed the earlier tests and failed at the intended assertions on retest. Checkov still reported all [six original failures](infrastructure-review/README.md#compare-the-scanner-and-plan-results). Gitleaks found no matches in the exported Terraform directory. The filesystem mirror reported an unauthenticated package. Local hashes matched the prior manifest. The platform owner and independent reviewer still need to verify provenance and effective controls.

Repeat the [source comparison and SBOM export](#developer-build-evidence) with the full revision above. Two local worktrees sharing the Git store produced the same 166-file tar with SHA-256 `1a65e66b7b4e68aa88254a420d9bcd39e633364ae21fc0c68fae39e892e1a704`. The extracted tree matched the archive. Two offline exports from separate private directories reproduced the [prior SBOM digest](evidence/ab4b5a2/manifest.json), with 11 direct and 108 transitive dependencies and all 534 distribution URLs and hashes accounted for. These measurements cover this source revision alone. No earlier scan packet, approval or runtime evidence transfers to it.

The [integrated regression commands](#integrated-source-regression) ran in a clean detached checkout with the ordinary Linux CPython 3.12.14 test environment, socket guard, offline uv and dbt telemetry disabled. The run began at 09:03:04 UTC and passed **400 Python tests** in 232.65 seconds per pytest. Node 24.22.3 passed **26 dashboard tests**. No skips or failures. The checkout stayed clean. All Python instance names matched the [preceding run](#metadata-placement-regression). All 81 instances across the [37 security cases](../specs/001-portfolio-operations/security/stage-5-integrated.md) passed with unchanged linked test files. These are developer results. The original [file ownership conflicts](dbt-ownership.md#finding) and the [separate reviews](#separate-review-records) remain open.

## Release report regression

**22 December 2026 · [dd2f278](https://github.com/vjsequi/renewable-energy-intelligence/commit/dd2f27866ac01555519ff7fc9c5c20108065a63f) · T045 and T039 · HOLD.** The delivery lead tested the [offline comparator](release.md#comparing-reports-offline). The earlier [source packet](evidence/ab4b5a2/README.md) still describes its original revision. The exercises below confer no release authority.

**Failures retained.** At [465de04](https://github.com/vjsequi/renewable-energy-intelligence/commit/465de04480538441771cb7d5ba4f25c4683d8adb) the verifier accepted five passing labels without reports. Separate examples showed that it treated `peer` as eligible when given the string `another-peer` and ignored an extra failed check. Two tests reproduced acceptance without reports. Seven more failed because the API could not receive report bytes. The first fix still accepted a malformed reviewer list and let later changes to the original hash map affect recovery. At [e8f0209](https://github.com/vjsequi/renewable-energy-intelligence/commit/e8f020904d26cf36e5c6bfa7d531d0adb4d253e6) both issues were fixed, but five follow-up checks found that a denial could not identify missing evidence or an outage. The final [comparison](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/ops/verify_release.py#L61) checks the exact bytes against both records. The [recovery event](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/ops/verify_release.py#L134) keeps missing check names and service availability separate from the outcome.

**Test coverage.** The [integrated regression](#integrated-source-regression) in separate clean detached checkouts passed 411 Python tests at `e8f0209` in 328.961 seconds and **416 at `dd2f278` in 284.861 seconds** per JUnit. Both runs passed 26 dashboard tests with no skips or failures. The runs overlapped on one host. Use their results separately. All 400 prior Python instance names recur in the final run. The 68 focused tests overlap the full suite. Lint and format checks passed. The [37-case index](../specs/001-portfolio-operations/security/stage-5-integrated.md) retains its original revision. To repeat the mapping, match file, function and parameter names in JUnit. Review changes to the following six functions, accounting for 15 of the original 81 executions. The other 66 retain the same function bodies.

- ST-10A/B/C. The [inventory and target](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_provenance.py#L52), [nine candidate variants](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_provenance.py#L13) and [self-review denial](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_release_rehearsal.py#L43) now supply synthetic reports.
- ST-10D. The [three-candidate rollback](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_release_rehearsal.py#L51), [hold and recovery](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_controls.py#L143) and [55- and 61-minute checks](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/integration/test_recovery.py#L176) also recheck reports. The timing tests require one additional denial each for missing reports.
- The 16 additional [report tests](https://github.com/vjsequi/renewable-energy-intelligence/blob/dd2f27866ac01555519ff7fc9c5c20108065a63f/tests/contract/test_release_reports.py) cover two ST-10B, twelve ST-10C and two ST-10D test instances. These do not add controls or establish independent results.

**Source and inventory.** Repeat the [archive and SBOM procedure](#developer-build-evidence) for the full revision above. Two local worktrees sharing one Git store reproduced a 166-file source archive with SHA-256 `26f1e80c92f8e9d1620bdbd31a78b6559a8004d86251b456d39238ba68e029ae`. Every file matched the detached checkout. Two offline CycloneDX exports matched the [earlier Python inventory digest](evidence/ab4b5a2/manifest.json) across 11 direct and 108 transitive packages and 534 distribution URLs and hashes. The Python and Terraform locks matched the earlier measurements. The run used no live advisory service and produced no deployable artifact.

**Outstanding findings.** Repeat the [offline scan procedure](evidence/ab4b5a2/README.md#recheck-without-a-network) at this revision. Gitleaks 8.28.0 reported the same 13 locations in the archive and in the 96-commit history. They comprise the [12 previous metadata matches](evidence/ab4b5a2/secrets.json) and the [later checksum alert](evidence/ab4b5a2/README.md#separate-check-of-this-record). Bandit 1.9.4 covered 65 Python files and 8,148 lines with 11 findings. Ruff S reported eight. The separate CI scans found two and one respectively. All matched the [earlier locations](evidence/ab4b5a2/README.md#checks-and-unresolved-findings). The changed verifier had none. ESLint repeated 98 warnings and zero errors on seven dashboard modules. Checkov 3.4.15 repeated eight passes and [six failures](infrastructure-review/README.md#six-open-checkov-results) across 25 resources with no skips or parse errors. Keep all findings and [packaging conflicts](dbt-ownership.md#finding) open for independent review. The [separate reviews](#separate-review-records) require their own evidence.

## Offline dbt runtime regression

**22 December 2026 · [031fdcb](https://github.com/vjsequi/renewable-energy-intelligence/commit/031fdcba26910416e1c31d86146cb33fa69df0f9) · T045 and T039 · HOLD.** The delivery lead checked whether the [metadata placement trial](dbt-ownership.md#metadata-placement-trial) still matched the measured installation after running the pilot. Successful queries alone missed a change to both copies.

**Reproduce on Linux CPython 3.12.14.** Keep the two original split installations inactive. For each revision use a clean detached checkout and a fresh pair of disposable copies with relocated metadata. Run the [four-tree comparison](../ci/README.md#verify-a-metadata-relocation-against-its-inputs) with an external interpreter before and after testing the pair. Save both outputs and exit codes. Use the following Bash command for each copy with absolute paths and a new private empty home outside the installation. Use only the local DuckDB target.

~~~bash
env -i PATH="$copy/bin:/usr/bin:/bin" HOME="$private" TMPDIR="$private" \
  TZ=UTC UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never DBT_SEND_ANONYMOUS_USAGE_STATS=false \
  CHECKPOINT_DISABLE=1 "$copy/bin/python" -I -B -m pytest -q -rs -p no:cacheprovider \
  tests/integration/test_{metrics,anomalies,windows,outlook,recovery}.py \
  tests/contract/test_{offline_build,release_reports}.py
~~~

| Source | Tests per copy | Comparison after both runs |
| --- | --- | --- |
| [00b2eda](https://github.com/vjsequi/renewable-energy-intelligence/commit/00b2eda64528a69e110b1b18f4159fc77d989e5a) | 84 passed in each | Exit 1 with `unexpected relocation output`. Each copy gained 1,248 bytecode files under 176 new cache directories. All pre-existing paths below each root kept their modes, contents and link targets. |
| [031fdcb](https://github.com/vjsequi/renewable-energy-intelligence/commit/031fdcba26910416e1c31d86146cb33fa69df0f9) | 84 passed in each | Exit 0. The result matched the pre-run output byte for byte, including the [relocated tree digest](dbt-ownership.md#reproduce-the-comparison) and 13,491 verified claims per input. Promotion stayed on hold. |

The strengthened [ST-10A test](https://github.com/vjsequi/renewable-energy-intelligence/blob/031fdcba26910416e1c31d86146cb33fa69df0f9/tests/contract/test_offline_build.py#L6) failed against the original launcher. The isolated [dbt child](https://github.com/vjsequi/renewable-energy-intelligence/blob/031fdcba26910416e1c31d86146cb33fa69df0f9/analytics/offline.py#L32) starts a new interpreter. It needs its own `-B` to suppress automatic bytecode writes. That flag cannot prevent arbitrary writes or exclude existing bytecode. Keep the [original file conflicts](dbt-ownership.md#finding) open. This exercise neither adopts the trial layout nor verifies filesystem access controls.

**Developer regression.** The [full suite](#integrated-source-regression) ran separately in the ordinary locked environment at `031fdcb`. All **416 Python tests** passed in 372.430 seconds per JUnit and **26 dashboard tests** passed without failures or skips. The Python results include every targeted instance above and all 48 earlier checks for security, costs, forecasting and anomaly detection. All [37 security cases](../specs/001-portfolio-operations/security/stage-5-integrated.md) retained their 81 mapped executions. The launcher assertion and [six previously revised tests](#release-report-regression) account for 16 executions with changed function bodies. Keep the [separate reviews](#separate-review-records) pending.

**Source and scans.** The [local archive and SBOM procedure](#developer-build-evidence) produced matching 166-file archives from one Git store at `031fdcb` with SHA-256 `eda580916c682919ae1c653e51f065a8f8f01cd4e725f9ebded80ce97dbee13a`. Both offline CycloneDX exports matched the [recorded digest](evidence/ab4b5a2/manifest.json) and all 534 distribution references. The archive scans repeated the [prior findings](#release-report-regression) at the same locations. Gitleaks reported 13, Bandit 11 across 65 Python files and 8,149 lines, and Ruff S eight. This run did not refresh history, CI, dashboard lint, infrastructure scans or advisory data.

## Candidate automation regression

**22 December 2026 · [fffec0e](https://github.com/vjsequi/renewable-energy-intelligence/commit/fffec0e9eb4872ad2f46016e628a084b82fa4037) · ST-10A/B/C and T039 · HOLD.** The delivery lead tested the [builder](../ci/candidate.py) and [workflow](https://github.com/vjsequi/renewable-energy-intelligence/blob/fffec0e9eb4872ad2f46016e628a084b82fa4037/.github/workflows/rei-ci.yml) in an isolated worktree. The job on [GitHub run 51085565320](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51085565320) was skipped with no runner assigned. The following results are local.

- **Initial failures.** The first 12 tests failed with the workflow and builder absent. A second pass exposed four missing recipe and profile checks. All [16 checks](https://github.com/vjsequi/renewable-energy-intelligence/blob/fffec0e9eb4872ad2f46016e628a084b82fa4037/tests/build_review/test_candidate.py) then passed. A first local workflow rehearsal expected empty output for a dirty checkout. Git printed the changed path and the job correctly failed. The revised rehearsal checked failure and the absence of a measurement record.
- **Repeatability.** A depth-one fetch using a local copy of this repository in place of the network URL and no credential reproduced the portable build. A changed recipe and dirty checkout were rejected. Two pinned runs matched byte for byte. The source tar SHA-256 was `f4942586bc10bf376b1d3c4a0d792ba48f28333c8cdd29a46126cd8a6a3f496d`. The [existing export paths](evidence/ab4b5a2/manifest.json) produced the same digest in a separate Git archive comparison. The workflow SHA-256 was `55c7816724ed3b2eeabf4f22c58e5c88835fadda32b2a2d487f857f6f1130d4d`. The portable and pinned checks matched on source, materials, recipes, dashboard tests and the four synthetic release comparisons.
- **Inventory.** The pinned profile matched 11 direct dependencies, 108 transitive dependencies and 534 distribution records. The normalized SBOM SHA-256 was `1cb32e3a2279cfe4d9fbdc49095ff6f9ed885d723b76133d9ab7bfcfed1c4f1d`. This does not resolve installed package conflicts, current advisory coverage or authentication of tools.
- **Regression.** The [integrated procedure](#integrated-source-regression) passed 468 Python tests in 302.775 seconds per JUnit and 26 dashboard tests. The sorted Python identifier SHA-256 was `fd56510cd5ed29554b79995fb93d5172bd8bde2d0ff4c148f476115966dc4d3d`. Ruff checks and formatting passed. The staged secret scan found no matches. Bandit flagged B404 on the builder's subprocess import. The import identifies the exception type caught at the CLI boundary. Keep this finding for independent review. The six-month assessment and illustrative cost report matched the prior records byte for byte.
- **Limits.** Real runner isolation, enforced review, actual credential scope and a trusted build identity remain unverified. Keep the [release hold](release.md#independent-verification-record-for-t045) and repeat on the final candidate.

## Supplier inventory regression

**22 December 2026 · [3b5fa5e](https://github.com/vjsequi/renewable-energy-intelligence/commit/3b5fa5e57bddd9e99cda5c6885f81254c7a4062a) · ST-10A and ST-10C.** The delivery lead verified the [six supplier documents](../ci/README.md#check-supplier-inventories-in-the-linux-wheels) against the [expanded file inventory](dbt-ownership.md#reconcile-the-inputs-before-installation). In each of two offline caches, match the wheel filename and lock hash in the cache metadata. Compare each document's size and SHA-256 with its owning RECORD and the three installations. All copies matched. The original registry ZIPs and independent authentication remain outstanding.

- **Coverage.** The first pass assumed platformdirs listed tools under `formulation` and stopped on a missing field. Its CycloneDX 1.6 document lists them under `metadata.tools.components`. Keep these separate from the four CycloneDX 1.5 Cargo graphs and the additional OpenSSL declaration. For each Cargo graph resolve every edge, start at the metadata root and check that every component is reachable. All 1,304 edges resolved. All 476 component rows matched the local report. Group by exact name and version within the same ecosystem. Shared rows agreed on available hashes.
- **Scope.** Run `uv export --offline --frozen --no-config --no-cache --no-python-downloads --no-header --no-annotate --no-emit-project --no-hashes` once per selection with `--no-default-groups`, `--only-group analytics` and `--only-group dev`. Compare the 118 Linux pins after applying platform markers. The five parent memberships agreed with the saved Python graph. The 119-pin application inventory and six additional documents have different scopes. Neither establishes a complete runtime inventory.
- **Failure and retest.** The initial test collection failed because the reader was absent. After implementation all nine [tests](https://github.com/vjsequi/renewable-energy-intelligence/blob/3b5fa5e57bddd9e99cda5c6885f81254c7a4062a/tests/build_review/test_supplier_inventory.py) passed. On fresh copies of the six documents, omit each file, change one byte in the format name, substitute another document and add an unexpected sibling in separate runs. All 24 controls exited 1 with no report on stdout. The intact set reproduced the same digest. Bandit and Ruff S found no issues in the new reader. Redacted Gitleaks found no matches in the staged reader and tests.
- **Regression.** The [integrated procedure](#integrated-source-regression) in a clean detached checkout passed 452 Python tests in 365.602 seconds per JUnit and 26 dashboard tests with no skips. The sorted Python test name digest from the [handoff procedure](../specs/001-portfolio-operations/security/stage-5-handoff.md#repeat-either-selection) is `56e35b2d574673c060bc4fab8bf4955f783c03f857df1fa469179b30733fd391`. All 443 previous names remain. The separate selections overlap this run. A fresh [six-month replay](../simulator/assessment/results.md) and [illustrative cost calculation](infrastructure-review/README.md#reproduce-and-change-the-assumptions) matched the earlier outputs byte for byte. Terraform and pilot behavior were unchanged. The six prior infrastructure policy findings remain open.
- **Candidate boundary.** The [source export](#developer-build-evidence) using this revision had SHA-256 `cf88918f517223197e21bd4e7f83a56ec6f0d2e197dbb9537b4adb3bfa8222bc`. All 166 files and modes matched [f877b64](https://github.com/vjsequi/renewable-energy-intelligence/commit/f877b64bad1feb4cfd072b398ee72a2def356e56). The archive contains revision metadata and excludes `ci` and tests. The normalized application SBOM matched all 534 locked distribution references. The independent verifier must authenticate the inputs and actual build, establish shipped scope and obtain current advisory evidence. No release decision follows from these results.

## Warehouse column regression

**22 December 2026 · [937b9ff](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a) · ST-04A, ST-06A/C and T045 · HOLD.** The [four DuckDB checks](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/tests/integration/test_storage_contract.py) isolate how a changed warehouse layout affects approved settings and site readings. At [29ffd60](https://github.com/vjsequi/renewable-energy-intelligence/commit/29ffd6040b2bc01fd92aa029c84dcb99c1ee6f1f) three failed and the repeated-hour check passed. After the changes all 11 tests in `tests/integration/test_storage_contract.py`, `test_control_release.py` and `test_overview.py` passed together.

| Fixture | Original observation | Verified on retest |
| --- | --- | --- |
| Swap the two count columns in the synthetic release table | The reviewer selected four readings to open and two to recover. The database stored two to open and four to recover. | The stored release and dbt anomaly view both use four and two for that revision. These are test values only. |
| Move the interval end ahead of the site | Refresh used a timestamp as the site key and failed. | The site revision and energy remain identical. |
| Replace decimal power with floating point | Refresh accepted a different type. | The service blocked reads until a successful refresh restored the exact types and original revision. |
| Supply two readings an hour apart at the repeated Madrid 02:00 | The original hourly and daily totals were correct. | Both offsets remained distinct and each reading counted once in the local day. |

**Energy comparison.** Run both revisions of `energy` against five-minute slots between consecutive Madrid midnights on 29 March, 18 June and 25 October 2026. Use the site order S01–S03 then W01–W03. With zero-based slot `i` and site `j`, leave S01 absent and omit S03 every fifth reading starting at zero. Set S02 to zero and use `(2*j + i%23)/10` MW elsewhere. At the closing midnight request each nonempty site subset for that date. Compare hourly and daily results to a separate UTC walk grouped by offset-aware Madrid hour or local date, summing available MW and dividing by 12. All 378 comparisons across 63 subsets agreed. The 4,725 result rows included 1,125 complete, 3,525 partial and 75 with no data.

**Developer evidence.** Repeat the [integrated regression](#integrated-source-regression) in a clean detached checkout with `python -I -B`. All 443 Python tests passed in 332.277 seconds per JUnit, including the previous 439. All 26 dashboard tests passed. No skips or failures. The [six-month replay](../simulator/assessment/results.md) and [illustrative costs](infrastructure-review/README.md#reproduce-and-change-the-assumptions) matched the previous outputs byte for byte.

Two local Git exports sharing one object store matched all 166 files. Source tar SHA-256 was `42584c7258a33f9debded216815c49d30a997a3dee93266e69e2149bad9c9264`. Both offline SBOM exports matched the [retained digest](evidence/ab4b5a2/manifest.json) and 534 distribution references. The [source retest](release.md#warehouse-query-retest) removed three warnings from each scanner. Gitleaks retained the same 13 archive and history locations. All nine offline mock Terraform plans passed. The local mirror reported an unauthenticated installation. Checkov matched the prior eight passes and [six open failures](infrastructure-review/README.md#six-open-checkov-results) with no skips or parse errors. The independent verifier must still authenticate the builder, inputs, findings and exact artifact.

## Advisory quarantine regression

**22 December 2026 · [b5791fe](https://github.com/vjsequi/renewable-energy-intelligence/commit/b5791fe5b1489d655c844719aeae4627bf9576c6) · ST-10A through ST-10D and T039 · HOLD.** At [de664d5](https://github.com/vjsequi/renewable-energy-intelligence/commit/de664d52594543d143537745a1b6dca5132278bc) replacing a 2.0 lock with the 1.0 fallback removed an affected build from the simulated advisory lookup. Direct artifact verification still rejected the changed lock. Restoring the lock and replaying the original reports could then clear a generic incident hold. No live artifact or real advisory was involved.

The [updated exercise](https://github.com/vjsequi/renewable-energy-intelligence/blob/b5791fe5b1489d655c844719aeae4627bf9576c6/tests/contract/test_release_rehearsal.py#L53) keeps both affected builds on hold and rechecks the distinct fallback. The first test run failed 11 cases before the advisory check existed. The first implementation still returned `no_match` in two cases with a missing or replaced artifact. Five assertions then exposed the missing quarantine indicator in the denial record. The final focused run passed all 91 checks. The counts overlap.

- Repeating the [integrated regression](#integrated-source-regression) in a clean checkout with `python -I -B` passed **439 Python tests** in 338.023 seconds per JUnit and **26 dashboard tests** with no skips or failures. The previous 427 names and parameters were present. The rollback test changed and 12 instances were added. The [security handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/29ffd6040b2bc01fd92aa029c84dcb99c1ee6f1f/specs/001-portfolio-operations/security/stage-5-handoff.md) records the subsets.
- Two local exports sharing a Git store matched all 166 files. The [source archive](#developer-build-evidence) SHA-256 was `d9c112ae7f1590308674d60f59fc305273f7c2873b273251c51aa0400ec72714`. Both normalized SBOM exports matched the [locked inventory](evidence/ab4b5a2/manifest.json) and 534 distribution references. To repeat the developer check, use this source tar as the artifact and bind its measured digest to the unchanged lock and inventory hashes. For each pair from `inventory("uv.lock")` call `check_advisory` with that exact pair and a UTC time on a fresh `Candidate`. Use an empty reviewer set and no owner. No approval or live advisory is needed. All 119 matched, including the platform-specific pin. A synthetic absent package returned `no_match`. This tests lookup coverage only.
- Gitleaks returned the same 13 locations in the archive and history. Bandit reported 11 findings across 65 Python files and Ruff S reported eight. All nine mock Terraform runs passed. Checkov retained eight passes and six failures. Findings remain open. No updated advisory feed, authenticated builder or independent retest was available.
- The [cost calculation](infrastructure-review/README.md#reproduce-and-change-the-assumptions) and [six-month replay](../simulator/assessment/results.md) matched the earlier outputs byte for byte. The labelled detector exercises ran separately within the Python suite. Retain the simulated-data and assumed-price limits.

## Recovery order and identity regression

**22 December 2026 · [f9e5ee7](https://github.com/vjsequi/renewable-energy-intelligence/commit/f9e5ee780e412fc09ae4734dae166d7d1f608360) · T045 and T039 · HOLD.** The delivery lead tested [C84](../specs/001-portfolio-operations/test-plan.md#combined-control-cases) using synthetic records and explicit UTC times. At [174c919](https://github.com/vjsequi/renewable-energy-intelligence/commit/174c919ac7f33fd440f78f9d51fc5d98890406a0) the initial run of the new cases gave 11 failures alongside 68 passes. The verifier compared review time with the earliest hold alone and accepted an owner based on a matching nonempty value without checking its type or formatting.

| Counterexample | Expected result on retest |
| --- | --- |
| [Three notices](https://github.com/vjsequi/renewable-energy-intelligence/blob/f9e5ee780e412fc09ae4734dae166d7d1f608360/tests/contract/test_release_rehearsal.py#L89) arrive with times of 0, 61 and 5 minutes. A minute 55 review cleared the incident. | Retain all three notices. Deny reviews at minutes 55 and 59. A complete review at minute 61 records 3,660 seconds and a missed target. |
| [Evidence missing at minute 60](https://github.com/vjsequi/renewable-energy-intelligence/blob/f9e5ee780e412fc09ae4734dae166d7d1f608360/tests/contract/test_release_rehearsal.py#L109) followed by a complete review dated minute 0. | Deny the older review. A complete review at minute 60 records exactly 3,600 seconds within target. |
| [Six invalid owner values](https://github.com/vjsequi/renewable-energy-intelligence/blob/f9e5ee780e412fc09ae4734dae166d7d1f608360/tests/contract/test_release_reports.py#L139) and [three padded identity cases](https://github.com/vjsequi/renewable-energy-intelligence/blob/f9e5ee780e412fc09ae4734dae166d7d1f608360/tests/contract/test_release_reports.py#L156) passed local comparison. | Reject malformed identities even if supplied consistently. Require a distinct owner after compromise. |

**Developer results.** Repeat the [integrated regression](#integrated-source-regression) in a clean detached checkout of `f9e5ee7` with the ordinary locked environment and `python -B`. **427 Python tests** passed in 332.171 seconds per JUnit. **26 dashboard tests** passed. No skips or failures. All 416 previous instances and all 79 focused checks ran in the full suite. The [37-case index](../specs/001-portfolio-operations/security/stage-5-integrated.md) still covers 81 executions. The [previous 16 changes](#offline-dbt-runtime-regression) to mapped executions remain the only differences in their test functions. The 11 additional instances supplement ST-10B and ST-10D. The clock examples measure fixture decisions only.

**Evidence for the four streams.**

- Two [source exports](#developer-build-evidence) sharing one Git store matched all 166 files at `f9e5ee7`. Archive SHA-256 was `0b1dc0e9e88584373670fb19e6c68b428d761b981f76e248adc30d123477ea2c`. Two offline SBOM exports matched the [recorded inventory digest](evidence/ab4b5a2/manifest.json) and all 534 distribution references. The original [package conflicts](dbt-ownership.md#finding) remain open.
- Gitleaks reported the same 13 locations in the archive and in the 101-commit history. Bandit found 11 across 65 Python files and 8,170 lines. Ruff S found eight. Their locations and rules matched the [previous archive scans](#offline-dbt-runtime-regression). Separate scans of the CI helpers repeated two Bandit findings and one Ruff S finding in `ci/replay.py`. No live advisory data was retrieved.
- All nine [mock Terraform plans](infrastructure-review/README.md#export-and-retention-retest) passed. The offline mirror reported an unauthenticated provider. An initial quiet Checkov report omitted the detail needed for reconciliation. Repeating without `--quiet` matched all eight passes and [six failures](infrastructure-review/README.md#six-open-checkov-results) across 25 resources with zero skipped checks or parse errors. Both scans exited 1. The [illustrative cost model](infrastructure-review/README.md#reproduce-and-change-the-assumptions) reproduced the earlier output byte for byte.
- Regenerating the [February–July synthetic report](../simulator/assessment/results.md) with `python -B -m simulator.assessment.report` reproduced the file byte for byte. The three [labelled detector tests](../tests/detector_review/test_solar.py) remain separate from the forecast run. Neither result measures real-site accuracy.

The release maintainer must retain the original failures. The independent verifier must authenticate identity, timing and the exact build, then repeat the checks. The [separate reviews](#separate-review-records) remain pending.

## Earlier developer runs

**Historical baseline · 21 December 2026 · [implementation 9c0a58652103130f167acd0f24d66c28fa30cb01](https://github.com/vjsequi/renewable-energy-intelligence/commit/9c0a58652103130f167acd0f24d66c28fa30cb01)**

Codex ran these developer checks on `codex/001-portfolio-lld` following [52735b3](https://github.com/vjsequi/renewable-energy-intelligence/commit/52735b37c0f2664c18dd86f28244e0b18a15d8e6). The owner is vjsequi. The work spans [shared controls](https://github.com/vjsequi/renewable-energy-intelligence/issues/1), [solar](https://github.com/vjsequi/renewable-energy-intelligence/issues/2), [wind](https://github.com/vjsequi/renewable-energy-intelligence/issues/3) and [outlook](https://github.com/vjsequi/renewable-energy-intelligence/issues/4). All inputs were synthetic or came from the locked repository. No deployed revision exists.

**Decision pending.** The simulated checks support further review. T045 remains blocked on independent evidence for a release candidate. T039 has the handoff index below and awaits that candidate evidence. No live performance, supplier, monthly cost, recovery or availability target has been certified. No independent review, new risk acceptance, stage change or release has taken place.

## Follow-up security evidence

The [7b20d84 evidence packet](evidence/7b20d84/README.md) adds actual developer scans, a fresh build and a detached integrity check. It retains all six failed Terraform policies, the source warnings and the GitHub review gaps. This follow-up covers the same executable code and locks with a new archive digest. Earlier results below describe their original revision. Independent disposition, build authentication and human acceptance remain pending.

The [retest by security case](../specs/001-portfolio-operations/security/stage-5-retest.md) maps a fresh 271-test run at the full candidate revision to 37 planned cases. It separates individual fixture executions and remaining checks from the historical reference index below. All independent decisions remain pending.

## Combined workstream regression

**21 December 2026 · Stage 5 developer record.** The delivery lead used a detached worktree at [8ea5bc8](https://github.com/vjsequi/renewable-energy-intelligence/commit/8ea5bc8e2938db97d73685bd62ddc0335a40f987). Each additional branch starts at [3c185a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/3c185a920873b1d203d08df3018f22a26e420e86). Review the additions in each diff against that base. Copy only those disjoint files into the disposable worktree and compare their bytes against the exact commits before relying on the result. These are development tools, evidence and tests. The combined copy carries no release digest or merge approval.

| Additive branch | Tested revision and reproduction record |
| --- | --- |
| `codex/rei-stage5-security` | [042ffd15e53dfffc1d66f6bd986a23bc180afe0d](https://github.com/vjsequi/renewable-energy-intelligence/blob/042ffd15e53dfffc1d66f6bd986a23bc180afe0d/ops/security-review/README.md) |
| `codex/rei-stage5-build` | [64fcd7808bafbaf324bcf876cd3082bddeb20fe8](https://github.com/vjsequi/renewable-energy-intelligence/blob/64fcd7808bafbaf324bcf876cd3082bddeb20fe8/ci/README.md) |
| `codex/rei-stage5-infrastructure` | [a4a137c5f1f6a2816f68f1d6d3ce4900602c12e1](https://github.com/vjsequi/renewable-energy-intelligence/blob/a4a137c5f1f6a2816f68f1d6d3ce4900602c12e1/ops/infrastructure-review/README.md) |
| `codex/rei-stage5-data` | [1adb82d65e0bc2fff02f12f31b3d5e268fde5052](https://github.com/vjsequi/renewable-energy-intelligence/blob/1adb82d65e0bc2fff02f12f31b3d5e268fde5052/simulator/assessment/README.md) |
| `codex/rei-stage5-anomalies` | [8074270d8e7b10c80ef87b88bce49bdfd7dff8f0](https://github.com/vjsequi/renewable-energy-intelligence/blob/8074270d8e7b10c80ef87b88bce49bdfd7dff8f0/simulator/detector_review/README.md) |

The first combined run passed 79 focused checks. The expanded run included the additional detector fixture, anomaly unit tests and security checks. It passed 95 checks in 107.99 seconds. The forecast README then gained its validation notes. After matching all five remote revisions byte for byte, the final rerun passed **95 Python tests** in 37.52 seconds, with no skips, errors or failures. All **26 dashboard tests** passed. Ruff lint and formatting passed for the 19 changed Python files. Use the locked development and analytics environment, the replay tool versions recorded in the build branch and an isolated home. From the combined tree in Bash, run

```bash
export DBT_SEND_ANONYMOUS_USAGE_STATS=false CHECKPOINT_DISABLE=1 TZ=UTC
python -m pytest -q -rs tests/{build_review,security_review,infrastructure_review,forecast_review,detector_review} \
  tests/contract/test_{release_rehearsal,provenance,controls,evidence_packet,offline_build}.py \
  tests/integration/test_recovery.py tests/unit/test_anomalies.py
node --test tests/dashboard/*.mjs
```

The build branch passed all 292 tests in its full run. The infrastructure run passed 291 collected tests, followed by 15 focused checks including four additions. The forecast run passed 288 collected tests, followed by 54 focused checks including the final added case. The combined run above is a targeted regression. Counts overlap and must be kept separate.

The [security comparison](https://github.com/vjsequi/renewable-energy-intelligence/blob/042ffd15e53dfffc1d66f6bd986a23bc180afe0d/ops/security-review/reconcile.py) initially accepted an extra generated scanner cache alongside the source files. The revised check rejected it, and Ruff without caching reproduced the same findings. All 140 regular files in the clean extraction matched the pinned archive. This is a point-in-time comparison. It gives no independent proof of scanner scope or builder identity. The [independent verification record](release.md#independent-verification-record-for-t045) remains pending.

Two separate warehouse runs produced identical reports with SHA-256 `62caf3d097d78edbb87a7cc833159a333f2759dc88845433a5ad2c8b86aa4b18`. The [six-month comparison](https://github.com/vjsequi/renewable-energy-intelligence/blob/1adb82d65e0bc2fff02f12f31b3d5e268fde5052/simulator/assessment/results.md) reproduced the final 30-day score, 24.47 MWh daily mean absolute error and +15.60 MWh bias. The 181-day frozen error was 28.72 MWh with +11.65 MWh bias. Common comparisons exclude 1 and 2 February for missing history and 29 and 31 March for incompatible hour grids. Later forecasts were worse for April solar and July W03. Do not replace historical forecasts with the replay. The labelled detector series is a separate S01 rule test with repeated conditions. Neither run measures real-site performance.

### Full regression across all workstreams

On 21 December 2026 the delivery lead reconstructed the combined worktree at [ad6a3e8](https://github.com/vjsequi/renewable-energy-intelligence/commit/ad6a3e8de9d3cc89ee62ea1a6399f8ffd77a326c) with the five exact revisions in the table above. All 19 additions matched the Git blobs before and after execution. The tracked base stayed clean. There was no merge. This run includes the final infrastructure and forecast tests added after their earlier full-suite collections.

With an isolated home, frozen development environment, UTC, offline uv and telemetry disabled, `python -m pytest -q -rs --junitxml=results.xml` passed **342 tests** in 275.90 seconds from 22:24:53 UTC. No skips, errors or failures. The count includes 132 integration, 104 contract, 42 unit, four load and 60 workstream checks. The separate `node --test tests/dashboard/*.mjs` run passed **26 tests** without skips. Neither count should be added to the previous focused runs. The [installation comparison](toolchain-checks.md#python-package-files) identifies an environment difference despite passing tests.

GitHub reported no combined status entries or workflow runs for either `7b20d84` or `ad6a3e8` at 22:29 UTC. The local results supply developer evidence only. T045 still precedes final T039 handoff and human Stage 5 acceptance.

### Regression with the isolated launcher and installed tree check

**21 December 2026 · T039 and T045 · Developer results.** The source candidate for that run was `7b20d84`. Its full 271-test Python run passed in 202.45 seconds using the [rebuilt environment](toolchain-checks.md#reproduce-both-full-installations).

For the separate combined run, use a disposable worktree at [a44c975](https://github.com/vjsequi/renewable-energy-intelligence/commit/a44c975594fbed4ceaffd124e8e2fc824d829636). Its only changes against [7c6448d](https://github.com/vjsequi/renewable-energy-intelligence/commit/7c6448d073c4fc514ae3ff84f85724c8cadc8bfe) are the offline launcher and its contract test. Follow the [five-branch procedure](#combined-workstream-regression) above with the build branch advanced to [0f0da43](https://github.com/vjsequi/renewable-energy-intelligence/commit/0f0da4368bcf5cee1451986ecba7e198fca69593). The other four revisions stayed fixed. All 21 added files matched their Git blobs. Preserve the two measured trees and run against a copy restored at the installation path.

Using Linux CPython 3.12.14 with the 118 checked packages, a private home and UTC, `python -m pytest -q -rs --junitxml=results.xml` passed **362 tests** in 223.74 seconds with no failures, errors or skips. The additional 20 cases cover the installed tree comparator and launcher isolation. All **26 dashboard tests** passed separately with `node --test tests/dashboard/*.mjs`. See the [original failure and non-author follow-up](toolchain-checks.md#offline-dbt-process-isolation). That run preceded the working-branch merge decision and conferred no release authority. Only a fresh verification of the intended candidate can support handoff.

## Reproduce the local checks

Use the [offline environment](compatibility.md), a fresh working directory for each generated fixture, the [mock Terraform setup](../terraform/README.md) and the committed HTML examples. The optional accessibility smoke check requires a separate environment with Playwright and local Chromium. The load test runs in its own process because the synthetic roster temporarily replaces the in-memory site configuration.

```bash
pytest -q
node --test tests/dashboard/*.mjs
ruff check .
ruff format --check analytics clients collectors ops simulator services tests
python -m tests.load.portfolio
python tests/browser/qualify.py
terraform -chdir=terraform fmt -check -recursive
terraform -chdir=terraform validate
terraform -chdir=terraform test
(cd terraform && tflint)
```

| Evidence | Observed result and limits |
| --- | --- |
| Python 3.12.14, uv 0.13.9 | 271 tests passed in 282.45 seconds from 21:23:24 UTC. The earlier run before launcher qualification passed 270 in 290.98 seconds. Pytest socket access disabled. The dbt subprocess used local DuckDB and disabled usage reporting. |
| Node 24.22.3, Chromium 156.0.8078.79 | 26 dashboard tests passed. Offline keyboard checks passed at 1,280 px and 390 px with forced colors on the narrower viewport. Hour selection moved focus and updated the live text. The wind marker displayed La Muela on focus, Escape dismissed it and Enter opened details. No network request or page error was observed. Manual assistive technology review remains open. |
| C19–C22, C76–C80, C83 | A manager saw 47.5 MW on six sites. A separate operator saw 13 MW on two sites. A grant change during disclosure denied the old request and page. With identical facts a fresh read showed 6 MW for S01 only. All three channels and both routes were exercised. An unavailable grant service or failed audit prevented disclosure. |
| C23 and R51 | [Capacity measurements](capacity.md) include all six completed local traces, first failure and rerun. [Recovery](recovery.md) records the deliberately incomplete archive, correction, grant change and simulated late review. |
| C25–26 and C75 | [Qualification](qualification.md) covers both Madrid clock changes, missed checks, thresholds, shorter expiry and restored evidence. Effective cloud permissions, deletion, regional billing and actual weather coverage remain open. |
| Build and release | [Measured inputs, findings and retests](release.md). Ruff 0.17.8 standard lint and the 116-file project formatting check passed. A whole-tree formatting check also selected four bundled skill documents and the Spec Kit Markdown helper. Those five pre-existing differences remain untouched. The extra security rules retained eight findings for review. Terraform 1.17.3 validation, eight mock plans and TFLint 0.66.0 passed. |

### Failure history

The prior [Stage 5 record](../specs/001-portfolio-operations/security/stage-5.md) retains earlier failures. This increment started with a failing inventory check, three missing load-harness checks, a missing decoder guard, thirteen unavailable calendar and alert checks and a missing offline launcher. The targeted checks passed after the changes. The first 500-site load run exhausted the manager's quota. The [trace correction](capacity.md) removed duplicate measurements and kept the quota. A separate run deliberately exceeded quota and denied work. The release scanner findings and unverified evidence remain visible in the [release record](release.md).

## Security case index

**22 December 2026 · Candidate automation.** The [previous handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/b478206f951de7fb5343d09a43e9f941849a9cb4/specs/001-portfolio-operations/security/stage-5-handoff.md) at [fffec0e](https://github.com/vjsequi/renewable-energy-intelligence/commit/fffec0e9eb4872ad2f46016e628a084b82fa4037) covered 37 cases with 241 checks, including 159 release checks. All matched the [previous regression](#candidate-automation-regression). The [selected revision](#journal-and-advisory-retest) includes new denial and timing tests.

**22 December 2026 · Supplier inventories.** The [developer handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/f698ed2a11b046c2637f926e1952746d3606cc2c/specs/001-portfolio-operations/security/stage-5-handoff.md) for [3b5fa5e](https://github.com/vjsequi/renewable-energy-intelligence/commit/3b5fa5e57bddd9e99cda5c6885f81254c7a4062a) covers all 37 planned cases. The 143 release checks appear in the 225 handoff checks. Both selections match their subsets of the [452-test run](#supplier-inventory-regression). Repeat the handoff on the exact T045 candidate before the [separate reviews](#separate-review-records).

**22 December 2026 · Warehouse retest.** The [handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/f877b64bad1feb4cfd072b398ee72a2def356e56/specs/001-portfolio-operations/security/stage-5-handoff.md) at [937b9ff](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a) adds four checks under ST-04A and ST-06A/C. All 134 release instances appear in the 216 handoff results, which match the [full regression](#warehouse-column-regression).

**22 December 2026 · Advisory retest.** The [previous handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/29ffd6040b2bc01fd92aa029c84dcb99c1ee6f1f/specs/001-portfolio-operations/security/stage-5-handoff.md) for [b5791fe](https://github.com/vjsequi/renewable-energy-intelligence/commit/b5791fe5b1489d655c844719aeae4627bf9576c6) adds 12 advisory checks and updates the rollback drill. All 134 release instances appear in the 212 handoff results. All 212 match the [439-test run](#advisory-quarantine-regression). The first documentation retest rejected a section anchor for ST-10D because the index requires an evidence file. Linking the rollback test file restored traceability. Keep the prior evidence below for comparison.

**22 December 2026 · T039 developer handoff.** At [f9e5ee7](https://github.com/vjsequi/renewable-energy-intelligence/commit/f9e5ee780e412fc09ae4734dae166d7d1f608360) the [test map](../specs/001-portfolio-operations/security/stage-5-f9e5ee7.tsv) ties every planned case to exact test functions, source lines and instance counts. The [prior selections](https://github.com/vjsequi/renewable-energy-intelligence/blob/de664d52594543d143537745a1b6dca5132278bc/specs/001-portfolio-operations/security/stage-5-handoff.md) passed 122 release checks and 200 checks in the larger run, which includes those 122. Both matched their subsets of the [427-test result](#recovery-order-and-identity-regression). Use the map for that revision and the table below for open checks. Retain the [earlier merged mapping](../specs/001-portfolio-operations/security/stage-5-integrated.md) with its original results. Refresh the evidence on the T045 candidate before the [separate reviews](#separate-review-records).

This index maps all 37 [security test definitions](../specs/001-portfolio-operations/security/security-test-plan.md) to developer evidence. Use the [current map](../specs/001-portfolio-operations/security/stage-5-handoff.tsv) for exact lines at [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e). Each row links to the corresponding control and risk by number. Exercises can cover only part of a case. Every row needs independent assessment. The [risk register](../specs/001-portfolio-operations/security/risk-register.md) assigns responsibility.

| Case | Local evidence | Outstanding verification |
| --- | --- | --- |
| ST-01A | [Intake](../tests/contract/test_intake.py) and [ordering](../tests/contract/test_schema_evolution.py) exercise retries after correction. | Real sender identity lifecycle |
| ST-01B | [Six senders and 30 wrong pairs](../tests/contract/test_intake.py) | Effective collector, scheduler and environment permissions |
| ST-01C | [Suspension and verification outage](../tests/contract/test_intake.py) | Revocation lag for issued credentials |
| ST-01D | [Sender permission simulation](../tests/contract/test_controls.py) | Inherited IAM, private storage and route isolation |
| ST-01E | [Disputed S01 receipt and containment](recovery.md) | Human tabletop, notification and resumption decision |
| ST-02A | [Original observations, changes and flags](../tests/integration/test_metrics.py) | Supplier-specific false alarm review |
| ST-02B | [Identity, conventions and incomplete forecasts](../tests/contract/test_source_inputs.py) | Live origin, terms and variable definitions |
| ST-02C | [Age and timer boundaries](../tests/integration/test_refresh.py), [forecast parts](../tests/integration/test_source_parts.py) | Managed timer delivery and real outages |
| ST-02D | [Disputed frozen input and scores](../tests/integration/test_outlook.py) | Owner review of incident handling |
| ST-03A | [47.5 MW manager and 13 MW operator](../tests/integration/test_clients.py) | Real identities and MFA |
| ST-03B | [Separate grant administration](../tests/contract/test_evidence.py) and [page scope](../tests/contract/test_scoped_reads.py) | Effective role separation |
| ST-03C | [Revocation during disclosure, expiry and outage](../tests/integration/test_clients.py) | Distributed revocation latency |
| ST-04A | [Versioned solar factor and rollback](../tests/integration/test_control_release.py), [warehouse contract](../tests/integration/test_storage_contract.py) | Independent release review |
| ST-04B | [Invalid settings](../tests/contract/test_controls.py) and [overlap](../tests/unit/test_station_assignments.py) | Real publisher write isolation |
| ST-04C | [Atomic settings and audit failure](../tests/contract/test_settings.py) | Deployed rollback rehearsal |
| ST-05A | [All six delegated reads](../tests/contract/test_outlook.py) and [ambiguous intent](../tests/contract/test_reader_safety.py) | Live client delegation |
| ST-05B | [Unsupported writes and wrong scope](../tests/contract/test_scoped_reads.py) | Host and tool isolation |
| ST-05C | [Evidence loss](../tests/contract/test_evidence.py) and [expired grants](../tests/integration/test_clients.py) | Managed writer outage |
| ST-06A | [Weather expiry, retries and reruns](../tests/integration/test_refresh.py), [warehouse contract](../tests/integration/test_storage_contract.py) | Cross-worker timers |
| ST-06B | [Older publication](../tests/integration/test_summary.py) and [revoked pages](../tests/integration/test_clients.py) | Distributed publication ordering |
| ST-06C | [Missing and corrupt pages](../tests/contract/test_scoped_reads.py), [warehouse contract](../tests/integration/test_storage_contract.py) | Managed store interruption |
| ST-06D | [Pending reports, silence and ambiguity](../tests/integration/test_overview.py) | Real queue lag and reconciliation |
| ST-07A | [Direct and cached traces](capacity.md) and [alerts](qualification.md) | Sustained concurrency, active render, billed usage |
| ST-07B | [Admission limits](../tests/load/test_portfolio.py) and [query bounds](../tests/contract/test_scoped_reads.py) | Enforced warehouse ceilings and HTTP retry behavior |
| ST-07C | [Reconnect sharing](../tests/integration/test_refresh.py) and [archive failure](recovery.md) | Distributed fallback and intake isolation |
| ST-07D | [Repeated hour, old grant and late review](../tests/integration/test_recovery.py) | Timed end-to-end restoration including human review |
| ST-08A | [Version cutover and TLS gate](../tests/contract/test_controls.py) | Actual encryption and key access evidence |
| ST-08B | [Workload boundaries](../tests/contract/test_workloads.py) | Effective IAM and egress policy |
| ST-08C | [Revocation and issuer outage](../tests/contract/test_controls.py) | Independent service continuity |
| ST-09A | [Correction references and integrity holds](../tests/contract/test_evidence.py) | Production evidence completeness and minimization |
| ST-09B | [Separated journal roles](../tests/contract/test_controls.py) and [denied restores](../tests/contract/test_evidence_denial.py) | Effective grants, protected storage, log completeness and retention |
| ST-09C | [Writer failure during a read](../tests/integration/test_clients.py) | Operational evidence outage process |
| ST-09D | [Expiry and isolated backup restore](../tests/integration/test_retention.py) | Physical expiry and prevention of re-exposure in every store |
| ST-10A | [Lock inventory and source digest](release.md) | Authenticated build, SBOM, scans and provenance |
| ST-10B | [Changed digest and self-review](../tests/contract/test_provenance.py) | Actual builder and release permissions |
| ST-10C | [Missing reports and mismatched inventory](../tests/contract/test_provenance.py) | Independent evidence verification service |
| ST-10D | [Advisory quarantine and untimed review](../tests/contract/test_release_rehearsal.py), [compromise and review clock](../tests/integration/test_recovery.py) | Persistent holds, trusted time source and independently reviewed fallback |

For ST-10A through ST-10C, the [metadata placement regression](#metadata-placement-regression) supplements these historical file links with the inventory, substitution and [missing path file](dbt-ownership.md#test-discovery-and-imports-separately) checks at `dd92a57`. The first documentation retest failed because the file index treated a section anchor as a file name. After restoring the original file links and moving the additional references outside the table, all 40 security review, evidence packet and provenance tests passed.

## Separate review records

### Stage 6 security assurance

Use the [independent assurance report](../specs/001-portfolio-operations/security/security-assurance-report.md) after Stage 5 acceptance. A reviewer independent of the implementer must verify the exact candidate, record each outcome, retain failures, document fixes and rerun affected cases. Identify risk owners and obtain explicit residual decisions and human approval before QA. Reviewer, evidence and decision are pending.

### Stage 7 independent QA

Use a fresh record against the [business test plan](../specs/001-portfolio-operations/test-plan.md) and [traceability](../specs/001-portfolio-operations/traceability.md). Recreate the six-site baseline independently, then check replay order, coverage, Madrid periods, warning history, wind comparisons, forecast issue times, disputed inputs and direct versus cached results in dashboard, chat and MCP. Record revision, operator scopes, UTC inputs, independent expected results, observed differences, duration, retests and approval. No QA outcome has been entered.

### Stage 8 operator validation

Use a separate owner record for each [business outcome](../specs/001-portfolio-operations/spec.md). Have the solar operator choose an investigation and explain recovery, the wind planner compare windows and recognize missing safety inputs, and the portfolio manager compare frozen and latest estimates and explain the historical score. Record the decision actually made, evidence visible, usability, uncertainties, operational and business risks, owner and decision date. The owner has yet to validate those decisions. Release requires its own authorization.

## Pilot and supplier regression

**22 December 2026 · Stage 5 developer checks.** The [dependency comparison](evidence/a55de2c/README.md#dependency-coverage-at-the-frozen-revision) and [storage exercises](infrastructure-review/README.md#pilot-access-and-recovery-supplement) supplement the [frozen handoff](../specs/001-portfolio-operations/security/stage-5-handoff.md). The two new Python examples and single additional mock plan are outside the original 492-test and nine-run counts.

With the locked Python environment, UTC, sockets disabled and no cloud credentials, the delivery lead ran these two selections on the evidence branch. All 237 distinct cases passed without skips. The first selection covered 94 build, 21 security, 17 infrastructure, 28 contract and integration, three detector and nine forecast cases. The second added 65 cases covering release reports, incident rehearsals and evidence denials. This is a focused regression. It does not update the historical six-month assessment or issue independent assurance.

```bash
python -I -B -m pytest -q -rs -p no:cacheprovider tests/build_review tests/security_review \
    tests/contract/test_evidence_packet.py tests/infrastructure_review \
    tests/contract/{test_delivery,test_replay}.py tests/integration/{test_delivery,test_recovery}.py \
    tests/detector_review tests/forecast_review
python -I -B -m pytest -q -rs -p no:cacheprovider \
    tests/contract/{test_release_reports,test_release_rehearsal,test_evidence_denial}.py
```
