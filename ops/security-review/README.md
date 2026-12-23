# Stage 5 security reconciliation

## Checking scanner scope

**22 December 2026 · ST-10A/B/C · Developer evidence.** Use the [held pilot procedure](../evidence/a55de2c/README.md#compare-offline) with a separately reviewed [comparator](https://github.com/vjsequi/renewable-energy-intelligence/blob/7cf18eaedab55b46829f5a3110e0eaaa057f20ce/ops/security-review/reconcile.py) and independently verified inputs. The `--coverage` comparison runs before the build. Both Git tar headers must identify the reviewed commit. The 166 selected files must have the same names, modes and bytes as the corresponding part of the full 445-file export. The full export also supplies the CI script list. The comparison reads the archives without executing or extracting their contents.

| What to check | Observations for [a55de2c](../evidence/a55de2c/source.json) | Limits |
| --- | --- | --- |
| Python | Bandit lists 65 source and four CI files with eight and three findings respectively. No skipped tests. | Ruff's retained results identify four source files and one CI file with findings. They cannot establish which other files ran. |
| Dashboard | ESLint lists seven modules with 98 warnings, including one module with no warnings. | Exit 0 leaves warnings for review. |
| Inventory and infrastructure | The packet checks the CycloneDX inventory. Checkov records eight passes, six failures, zero skips and zero parsing errors. | Inventory and report checks cannot authenticate tool origin or prove which rules ran. |
| Secret scans | Both the selected archive and the separate 115-commit history record 13 matches. | Preserve the [original redacted locations](../evidence/a55de2c/README.md#reconciliation-of-the-thirteen-redacted-locations) and independent decisions. |

For the Ruff 0.17.8 retest, copy the Python files from the verified exports into an empty scratch directory, preserving paths. Compare `ruff check --isolated --no-cache --select S --show-files` on `analytics clients collectors ops services simulator` and separately on `ci` with the two Bandit file lists. Remove the scratch prefix and sort paths with one LF per entry. Run `ruff check --isolated --no-cache --select S --ignore-noqa --output-format json` for each group and then for each path. The initial attempt combined `--show-files` with `--ignore-noqa` and exited 2. The separate commands matched all 69 paths and the five source findings and one CI finding by file, line and rule.

The original Gitleaks archive log reported about 1,341,418 bytes for 1,389,621 bytes of file contents. The difference equals the 48,203 bytes of the two SVGs, but the log does not identify skipped paths. For a supplemental comparison, verify Gitleaks 8.28.0 against the manifest. In a private empty directory pass each regular file separately to `gitleaks stdin --redact=100 --ignore-gitleaks-allow --no-banner --report-format json --report-path REPORT`. Use a new private report per file. Compare the byte count to the tar member size and the exit to the presence of matches. Compare the counts of each file, starting line and rule with the redacted archive record.

All 166 byte counts matched. Both SVGs returned zero matches. The 13 matches across three files agreed exactly with the redacted locations. This test covers only the selected files. It cannot establish the original scan's scope or decide whether a match is safe.

## Verify a clean reviewer checkout

Use a fresh, private Linux clone for each comparison. An ignored file can affect imports and still leave `git status` clean. Before running any project code, the reviewer must establish the Git tools, repository origin, Git metadata and configuration, and control of the workspace. Prevent other writers throughout. Run the [comparison tool at c9b0102](https://github.com/vjsequi/renewable-energy-intelligence/blob/c9b01022bcc474de7626be6c0e79b5f08f23a50a/ops/security-review/reconcile.py) from a separate, trusted checkout after reviewing it. It uses the Python standard library and does not import the candidate.

Supply `clone` as an absolute path to the private clone and `scratch` as a new private directory outside it. Obtain `revision`, `reviewed_tree` and `full_sha` through independent review. Computing the expected digest from the export being tested would allow a changed export to validate itself. The developer measurements below are for reproduction only.

~~~bash
set -euo pipefail
umask 077
actual=$(git -C "$clone" --no-replace-objects rev-parse --verify HEAD)
test "$actual" = "$revision"
tree=$(git -C "$clone" --no-replace-objects rev-parse --verify 'HEAD^{tree}')
test "$tree" = "$reviewed_tree"
git -C "$clone" --no-replace-objects -c tar.umask=0002 archive --format=tar HEAD > "$scratch/full.tar"
python -I -S -B ops/security-review/reconcile.py --checkout "$clone" "$scratch/full.tar" "$full_sha" "$revision"
~~~

Repeat after the isolated build using the same protected pins and a new scratch directory. Stop on any mismatch. The tool compares paths, bytes and Git executable flags against the pinned tar and checks the commit in its header. It excludes only the root `.git` directory, whose contents the reviewer must secure separately. A linked worktree is unsuitable. The existing scanner comparison continues to reject Git metadata in the extracted source. Neither comparison proves what ran between observations.

For [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e) with Git 2.56.1, tree `ee816712ce51bcf0104b715b4ee61396c56a47c6`, the full export held 445 files with SHA-256 `82708eadbec085600b6b494ebb863cbfd80ad1a02fe57b71cff42c7981df4a55`. The [pilot manifest](../evidence/a55de2c/manifest.json) separately pins the 166-file source selection and the dashboard and release test inputs. Retain those checks. A successful [developer comparison](../validation.md#full-checkout-regression) still returns `HOLD`.

## Frozen source retest

**22 December 2026 · Developer review of [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e).** T039 now has a [developer handoff](../../specs/001-portfolio-operations/security/stage-5-handoff.md). T045 remains on hold. Use the [source report](../evidence/a55de2c/source.json) for this revision. The older results below describe different builds.

### Why the playback page triggered a SQL warning

Bandit B608 and Ruff S608 both flag the [HTML returned by the day view](https://github.com/vjsequi/renewable-energy-intelligence/blob/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e/clients/dashboard/day.py#L126). Applying Bandit's case-insensitive SQL pattern to the joined literal parts of that formatted string matched 3,510 characters. It starts at `select` in the playback speed menu on line 146 and ends at `from ` in “Energy accumulates from midnight” on line 217. The function returns a page. It sends no query to a database. I recommend a false-positive disposition for the SQL finding, subject to independent confirmation. We kept the template and both warnings intact.

The separate rendering question is whether a name or warning can change the document or reveal another site's data. The [feed](https://github.com/vjsequi/renewable-energy-intelligence/blob/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e/simulator/portfolio_day.py#L266) checks grants under lock before export and on subsequent reads. The page requires the same site keys in every frame. Labels use HTML escaping. Embedded data escapes the less-than sign in JSON. The [warning panel](https://github.com/vjsequi/renewable-energy-intelligence/blob/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e/clients/dashboard/day.js#L168) assigns text through `textContent`. This assumes the local site configuration, script and stylesheet sources have been reviewed.

- Five [rendering and grant tests](../../tests/security_review/test_replay_rendering.py) covered portable and loopback pages. The operator saw S01 and S02 only. Accents, quotes, ampersands and angle brackets survived as text. Script and style hashes matched the emitted content. Portable pages disallowed connections. Loopback pages allowed only same-origin connections and embedded no readings.
- Reducing any one of the overview, energy or solar investigation grants after buffering blocked both exports and further reads. Previously exported copies cannot be recalled.
- In six separate disposable copies, the tests caught unescaped labels, unencoded less-than signs in JSON, a wrong script digest, swapped connection modes and two omitted grant checks. With the original code restored all five passed.
- In offline Chromium 156.0.8078.79, focus showed the label, Escape dismissed it and Enter opened the site. The panel, timeline and warning history displayed literal text. A link to S03 revealed nothing and S02 still opened. No unexpected elements, page errors or network requests were observed at 1,280 pixels or at 390 pixels with forced colors.

### Other source findings

An offline rerun matched the recorded files, rules, locations and exit codes. Bandit 1.9.4 with `--ignore-nosec` found one medium and seven low findings across 65 Python files. Ruff 0.17.8 with `--select S --ignore-noqa` found five. The four CI files added three low Bandit findings and one Ruff finding. Each Python scan exited 1. ESLint 10.17.0 with eslint-plugin-security 4.2.1 exited 0 with 98 warnings at 86 distinct file, line, column and rule combinations. No warnings were suppressed.

| Observation | Developer evidence and limits |
| --- | --- |
| 97 JavaScript property lookup warnings | `day.js` (26) and `layers.js` (8) read scoped frames and sites. `overview.js` (4) reads groups and markers. `outlook.js` (36) reads choices, site and hourly forecasts and scenarios. `solar.js` (7) reads series and state labels. `windows.js` (16) reads indexed reports, thresholds and statuses. `refresh.js` had none. Authorization must still precede delivery of the data. |
| One JavaScript comparison warning | [day.js line 353](https://github.com/vjsequi/renewable-energy-intelligence/blob/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e/clients/dashboard/day.js#L353) compares a public URL fragment with the navigation label `player`. There is no credential comparison. Site navigation operates on panels already rendered. |
| B311 and S311 | The three uses in `simulator/gateways.py` and `simulator/outlook.py` vary simulated power and weather. [Seed checks](../../tests/security_review/test_simulation_seeds.py) replayed S01 and W01 on 18 June in reverse order with seed 42. Seed 43 changed values. The global random state stayed fixed. Using global weather randomness or ignoring the power seed each failed the corresponding check. Keep these generators outside authentication. |
| B404, B603 and S603 | [Process checks](../../tests/security_review/test_sender_boundary.py) covered the fixed offline dbt entry point and six private sender pipes. The dbt child uses an explicit environment and a resolved database path. Each sender uses the current interpreter with `-I -S`, a fixed script and an empty environment. Site tokens travel through the matching pipe. The tests caught 11 separate changes to launch, routing, flushing, database handling and cleanup. These doubles cannot establish OS isolation. |
| CI process warnings | `ci/candidate.py` imports subprocess for error handling. [Build checks](../../tests/build_review/test_candidate_process.py) exercised the launcher in `ci/replay.py` with child failure and timeout. Removing the 30-second deadline or disclosing simulated diagnostics failed the tests. A changed Node input stopped the pinned check before the dashboard ran. See the [real pinned comparison](../validation.md#source-review-regression). |

### Sender response timing

The five-second child shutdown wait starts only after the [reply read](https://github.com/vjsequi/renewable-energy-intelligence/blob/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e/simulator/site_replay.py#L230) returns or raises. The sender's HTTPS timeout does not bound that read. On the frozen code we replaced child processes with six local pipes. Five returned a complete reply. The first stayed silent in one trial and returned a single digit without a newline in another. After six seconds both trials were still waiting with zero cleanup calls and no batch callback. Closing the writers caused the silent trial to fail immediately. The unfinished digit reached the callback before final reconciliation rejected the missing receipts. Neither trial returned a successful summary.

The simulator maintainer should bound the entire exchange and reject incomplete replies before the callback. Preserve the lost-acknowledgement retry and ensure all six children exit. A changed implementation requires fresh evidence before selection. The security reviewer retains disposition of the scanner findings and the platform owner retains the timing review.

## Historical review on 21 December 2026

**T045 and T039 remain blocked.** On 21 December 2026 Codex repeated five developer scans on the isolated source export. The results match the [packet](../evidence/7b20d84/README.md), including the failures. The release maintainer still needs a protected source review, authenticated builder and target, independently verified reports and dispositions, and a separate release authority. No deployment exists. The project owner is vjsequi. Independent reviewer, renewed risk decisions and stage acceptance are pending.

## Evidence by revision

| Revision | Scope |
| --- | --- |
| `52735b37c0f2664c18dd86f28244e0b18a15d8e6` | Original 11 Ruff security findings reproduced. Three S607 launches selected dbt through the executable search path in `simulator/demo.py:111`, `live.py:324` and `portfolio.py:223`. The [release record](../release.md#failures-and-retest) also retains the original false inventory acceptance. |
| `9c0a58652103130f167acd0f24d66c28fa30cb01` | Implementation named by the [37-case index](../validation.md#security-case-index). The launcher now selects the running interpreter and a fixed offline dbt entry point. The release comparator recomputes inventory and binds builder and target. Eight Ruff findings remained. |
| `7b20d847eb271fa5419cb16ff5509d2c4a37ee89` | **Only candidate.** Git 2.56.1 exported 140 files, SHA-256 `302fc8b9bee9bdd6a2ba42b847b00d80aeb83c50ce31ee801242fec20e976c9c`. Relative to the implementation, the export adds six operations records. Runtime, locks, Terraform and the separate test tree are unchanged. The tar digest changed. |
| `3c185a920873b1d203d08df3018f22a26e420e86` | Follow-up record containing the detached manifest, six reports, packet checker and its tests. The candidate scan excludes these new files. A separate fully redacted Gitleaks rerun on `ops/evidence/7b20d84/` reproduced 12 generic-key matches. See below. |
| `6a37e3b3b407b1b16291c8ffacbb4cf13b5c85de` | Supplemental comparison and ST-01C fixture. From 22:00:42 UTC the 41 targeted Python checks passed in 9.16 seconds, including the launcher, inventory, recovery and missing-report regressions. Local test results only. |

## Case coverage and gaps

The [comparison](reconcile.py) joins the candidate [test plan](../../specs/001-portfolio-operations/security/security-test-plan.md) to the index. All **37 unique IDs** match their SEC and CTRL numbers. All 47 references resolve to 27 distinct files. Thirty-four rows cite at least one of 23 Python files. ST-01E, ST-07A and ST-10A cite only operational records. Each output row retains its original outstanding check. All independent outcomes are **unrun**. The second archive in the procedure below includes tests and specifications for this lookup only.

| Cases | What the references establish and what remains |
| --- | --- |
| ST-01C | The [original test](../../tests/contract/test_intake.py) checks S02 after S01 suspension. The [supplemental fixture](../../tests/security_review/test_suspension.py) saw a 403 for S01 one simulated microsecond after the policy change, 202 for S02, S03 and W01–W03, then six 503 responses with no new publication on loss of verification. The clock step selects the next request. Actual revocation latency and issued-token behavior remain unmeasured. |
| ST-01E, ST-07A/D, ST-10D | Preserve the [incomplete archive and 61-minute miss](../recovery.md), [load trace correction](../capacity.md) and [alert exercise](../qualification.md). The injected advisory held a fixture. A human tabletop, timed restoration including approval, real cost and independently verified fallback digest are absent. |
| ST-08A/B, ST-09D | Mock roles and local expiry exercises leave effective encryption, access logging, grant boundaries and deletion of every retained copy unverified. The six policy failures below remain open. |
| ST-10A–C | The index predates the SBOM and detailed scans. The packet supplies those developer records. Its substitution and missing-report checks run at the later evidence revision. No authenticated builder, approved source, effective isolation or independently approved exact release artifact is evidenced. |

Aggregate test totals and links alone cannot establish each case's expected and observed behavior, identity, fixture, UTC timeline, duration or restricted evidence reference. Keep the [Stage 6, 7 and 8 records separate](../validation.md#separate-review-records). Follow the [risk register](../../specs/001-portfolio-operations/security/risk-register.md#follow-up-developer-evidence-on-21-december-2026) for ownership. No new risk acceptance is inferred.

## Candidate reruns

The [source report](../evidence/7b20d84/source.json) has eight Ruff 0.17.8 findings. Each matched Bandit 1.9.4 at the same path, line and rule number. All eight remain for application review under RISK-10 before T045 closure. Preserve each location for retest.

| Candidate location | Ruff / Bandit | Developer review |
| --- | --- | --- |
| `clients/dashboard/day.py:126` | S608 / B608 | HTML template. Verify escaping and scoped content. |
| `services/config/release.py:98` | S608 / B608 | Placeholder list for the release insert. Values are bound separately. |
| `services/read/pilot.py:35` | S608 / B608 | Hour or local day selects one of two fixed expressions. Site and time values are bound. |
| `services/read/pilot.py:124` | S608 / B608 | Fixture insert builds placeholders and binds slot values. |
| `simulator/gateways.py:32` | S311 / B311 | Seeded synthetic generation. |
| `simulator/outlook.py:56` | S311 / B311 | Seeded daily sky simulation. |
| `simulator/outlook.py:57` | S311 / B311 | Seeded per-site variation. Keep all three generators out of credential generation. |
| `simulator/site_replay.py:133` | S603 / B603 | Fixed sender under the current interpreter with an empty environment. Confirm process isolation. |

- **Bandit** reproduced four medium and seven low findings across 59 files. The three additional low items are B404 at `analytics/offline.py:4` and `simulator/site_replay.py:7`, plus B603 at `analytics/offline.py:12`. The dbt launcher inherits environment variables. The release maintainer must verify the isolated build environment.
- **ESLint 10.17.0 with eslint-plugin-security 4.2.1** reproduced zero errors and 98 warnings across seven files. Preserve all 97 dynamic-property warnings and one timing warning at `day.js:353`. There are 86 distinct file, rule, line and column combinations. Review allowed keys, scoped data and the public fragment comparison. Repeat revoked-site checks.
- **Checkov 3.4.15** reproduced [eight passes and six failures](../evidence/7b20d84/terraform.json) across 25 resources with zero skips and parse errors. The platform owner must demonstrate replay access audit coverage (CKV_GCP_62, RISK-09) and recovery with timely deletion (CKV_GCP_78, RISK-07/09). The security reviewer must reconcile the pilot's [Google-managed encryption](../../specs/001-portfolio-operations/contracts/operations.md#identity-and-evidence) with CKV_GCP_80 for receipts, CKV_GCP_81 for each raw and replay dataset and CKV_GCP_83 for the topic (RISK-08). No exemption granted.
- **Gitleaks 8.28.0** returned zero [candidate archive and history matches](../evidence/7b20d84/secrets.json) through 62 commits including merge diffs. The later packet's 12 matches are at manifest lines 35 and 44 and ten [module checksum locations](../evidence/7b20d84/README.md#separate-check-of-the-evidence-files). The developer attribution to public verification data awaits independent disposition. No raw matches or ignore rules are included here.
- **Dependencies** remain a dated check. The [21 December PyPI record](../evidence/7b20d84/advisories.json) reports no advisories for 119 pins and the separately listed build helper. No live query was repeated. The Terraform module inventory supplies no current advisory verdict. Recheck upstream tools, binaries and the intended image before reliance.

Keep the hold. After any change, record a new digest, link the original finding, change revision, responsible reviewer and independent retest. Quarantine affected artifacts on a material advisory or lost provenance. Validate any rollback digest and current grants before reuse.

## Extracted files

At `4f646055b4c0014cd28fe1204f48555815861bdf` the comparison checked the archive digest but accepted an extra `.ruff_cache` directory in the extracted tree. The revised check rejects that tree. It requires the same 140 regular files, bytes and 27 directories as the pinned tar, rejects links and unexpected entries, and reads paths relative to open directory handles on Linux. Use a fresh directory and disable the Ruff cache as shown below. Keep all reports outside `candidate/`.

This measures bytes at comparison time. It cannot establish the files present during an earlier scan, authenticate scanner execution or prove build provenance. The hold remains in force.

## Repeat locally

Use a private Bash session in the evidence checkout with Python 3.12, Git 2.56.1, the scanner versions above and a clean, offline environment. Put the project Python first on `PATH`. In the first replay the scanner interpreter lacked pytest. With the project interpreter the procedure reproduced the comparison and all 41 targeted tests passed in 11.16 seconds. Set `ESLINT_CONFIG` to an absolute path for the locally installed plugin's recommended configuration plus the four error rules in [source.json](../evidence/7b20d84/source.json). Keep scanner output private outside the checkout. The byte comparisons use developer values for internal consistency. Independent review needs a trusted manifest pin and separately authenticated scanner origin, versions, execution and scope.

```bash
set -euo pipefail
umask 077
revision=7b20d847eb271fa5419cb16ff5509d2c4a37ee89
pin=0e1dd65fed1aac3c3578e02d83dfc8dd1ffc183fef7cc7b72f56656916579aa0
run=$(mktemp -d)
mkdir "$run/candidate"
git archive --format=tar "$revision" analytics clients collectors config ops services simulator terraform pyproject.toml uv.lock > "$run/source.tar"
python -I ops/evidence/recheck.py ops/evidence/7b20d84/manifest.json "$pin" < "$run/source.tar"
git archive --format=tar "$revision" ops tests specs/001-portfolio-operations/security/security-test-plan.md > "$run/cases.tar"
tar -xf "$run/source.tar" -C "$run/candidate"
gitleaks git --log-opts="--full-history -m $revision" --redact=100 --report-format json --report-path "$run/history.json" .
(
  cd "$run/candidate"
  gitleaks dir --redact=100 --report-format json --report-path "$run/secrets.json" .
  # The three tools with retained failures return 1. Reject other errors.
  files=(analytics clients collectors ops services simulator)
  ruff check "${files[@]}" --no-cache --select S --ignore-noqa --output-format json > "$run/ruff.json" || test $? = 1
  bandit -q -r "${files[@]}" --ignore-nosec -f json -o "$run/bandit.json" || test $? = 1
  eslint -c "${ESLINT_CONFIG:?}" --format json clients/dashboard/*.js > "$run/eslint.json"
  CKV_SKIP_UPDATE_CHECK=true AWS_EC2_METADATA_DISABLED=true checkov -d terraform --framework terraform --skip-download --download-external-modules false -o json > "$run/terraform.json" || test $? = 1
)
python -I ops/security-review/reconcile.py "$run"
python -m pytest -q tests/security_review tests/contract/{test_evidence_packet,test_offline_build,test_provenance,test_controls}.py tests/integration/test_recovery.py
```

A zero comparison exit means the recorded data match, including repeated findings. The script prints the original outstanding checks and **HOLD**. It cannot prove who ran the scanners or when. The [packet verification procedure](../evidence/7b20d84/README.md#verify-the-exact-export) and separate human decisions remain necessary.
