# Offline replay of the simulated pilot

**Stage 5 · T045 and T039 remain open · HOLD.** This developer exercise reproduces
the 140-file source tar for `isolated-test` at
[`7b20d847eb271fa5419cb16ff5509d2c4a37ee89`](https://github.com/vjsequi/renewable-energy-intelligence/commit/7b20d847eb271fa5419cb16ff5509d2c4a37ee89).
The [historical packet](../ops/evidence/7b20d84/README.md) was added in
`3c185a920873b1d203d08df3018f22a26e420e86`. The replay recipe comes later.
No image, installed runtime, later change or deployed service is covered.

## Pull request build

The [pr-build job](../.github/workflows/rei-pr.yml) checks GitHub's proposed
merge commit for pull requests into `main` or `codex/001-portfolio-lld`. It
uses a standard Ubuntu runner with an empty permissions map, fetches the
public commit anonymously into bare Git and compares two full archive hashes.
It compiles Python from the original bytes so the interpreter checks each
encoding declaration. It checks JavaScript module syntax on stdin.
The job never checks out the tree, runs application code, loads dependencies
or uploads files. Logs show counts and the PR archive digest on success.
That digest covers a different export from the candidate build.

Run `python -B -m pytest -p no:cacheprovider -q tests/build_review/test_pr_check.py`
for file-only examples, including a moved tip and invalid source. Review workflow
changes as executable code. A PR can change the very checks it proposes.

For a full offline regression in the locked environment, use a fresh private
`TMPDIR` and run the following from the clean checkout. Pytest removes each
passing test's scratch directory and retains failures for investigation.
Keep the test report outside the checkout and the scratch directory.

~~~bash
python -B -m pytest -p no:cacheprovider -o tmp_path_retention_policy=failed \
  -o tmp_path_retention_count=1 -q -rs
~~~

After observing a successful run, use `pr-build` from GitHub Actions for a
required PR check where the workflow is available. Verify the same check runs
on PRs into each target before requiring it there. Keep `source` separate.
It runs after a protected push or dispatch and still requires explicit opt-in.
A PR build provides no runtime, provenance or release approval.

### Require the build on the delivery branch

The [delivery ruleset](rei-pr-build.json) adds one required status check to
`codex/001-portfolio-lld`. It matches the [successful PR 6 job](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51395403989/job/158800561373)
by name (`pr-build`) and GitHub Actions app ID (`15368`). It has no bypass
actors and does not require syncing the branch before every merge. The
[shared review ruleset](source-review.json) still protects both branches.
Keep this check off `main` until a PR targeting it demonstrates the check.

1. In **Settings → Rules → Rulesets**, inspect the effective rules first.
   If the check is already required, verify its source and avoid a duplicate.
2. Select **New ruleset → Import a ruleset** and load `ci/rei-pr-build.json`.
   Confirm **Active**, only `codex/001-portfolio-lld`, and `pr-build` from
   **GitHub Actions**. Keep **REI source review** unchanged. Choose **Create**.
3. Check both effective rule lists below. Only delivery should gain a
   `required_status_checks` rule with the above context and integration ID.
   Both must retain deletion, force push and review protection. On the next
   PR into delivery, confirm GitHub shows `pr-build` as required.

~~~bash
repo=vjsequi/renewable-energy-intelligence
for ref in codex%2F001-portfolio-lld main; do
  echo "$ref"
  gh api "repos/$repo/rules/branches/$ref" --jq '.[] | {type, parameters, ruleset_id}'
done
gh pr checks "${PR_NUMBER:?supply the delivery PR number}" --repo "$repo" --required
~~~

Confirm the required check is named `pr-build` and follows the current PR head.
The [first PR 7 job](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51421542119/job/158891148957)
ran before the [rule](https://github.com/vjsequi/renewable-energy-intelligence/rules/30367116)
went live. GitHub can count an existing result. Check the next push separately.

## Run locally

Use a private, independently reviewed checkout containing the recipe, checker,
packet and complete local Git objects for the candidate. Verify the tools and
checkout before executing them. Keep the Git configuration and binaries outside
untrusted write access. Use an isolated machine with no secrets or outbound access.
The recorded Linux amd64 executable hashes in [replay.py](replay.py) pin Git
2.56.1, uv 0.13.9 and Python 3.12.14. These local measurements do not authenticate
the tool suppliers, interpreter, libraries or host. A different tool build needs a
separately reviewed set of pins and new measurements.

Run from the repository root in Bash. Supply the manifest SHA-256 from the
reviewer's own record. The value in the table below only reproduces a developer
comparison. Keep all outputs private, outside the checkout.

```bash
set -euo pipefail
umask 077
pin="${EXPECTED_MANIFEST_SHA256:?supply the expected manifest digest}"
work="$(mktemp -d)"
for pass in first second
do
  python -I -S ci/replay.py build "$work/$pass" --manifest-sha256 "$pin"
  python -I -S ci/replay.py verify "$work/$pass" --manifest-sha256 "$pin"
done
diff -rq "$work/first" "$work/second"
```

A zero exit means the bytes matched. **Release remains on hold even on success.**
Missing inputs, unexpected reports, altered content or a different pin fail the
check. Keep failed runs separate. Use a fresh destination every time. For a
detached check use the same `verify` command with the received directory and a
trusted Python 3.12 interpreter. It only needs the reviewed script, checker and
packet. It checks the recorded build pins without executing Git or uv.

- **Source.** Build reads the fixed Git object and the manifest path list. It
  disables lazy fetching, replacement objects, global Git settings and terminal
  prompts. Child processes receive an explicit environment with a temporary home.
  The pinned [checker](../ops/evidence/recheck.py) verifies the archive, revision,
  locks, inventory and six report hashes before any project input goes to uv.
- **Dependencies.** Only `pyproject.toml` and `uv.lock` are copied from the verified
  archive. Frozen offline uv export includes the analytics group and uses no
  package cache, install or Python download. Remove the generated serial number
  and timestamp only. Compare the entire normalized CycloneDX 1.5 document and
  reconcile 534 distribution URLs and SHA-256 values for 11 direct and 108
  transitive Python dependencies. The [Terraform inventory](../ops/evidence/7b20d84/terraform-modules.tsv)
  and build helper checks remain historical evidence.
- **Evidence.** `review.json` binds the source, target, recipe, checker, tools,
  locks, inventory, artifact and original reports. It records no authenticated
  builder, scan refresh or approval. The six Checkov failures, source findings
  and evidence-file scanner matches in the packet still need independent review.

## Developer results on 21 December 2026

Two fresh local builds and both detached checks matched. All three output files
were byte-identical across the two directories.

| Input or output | SHA-256 |
| --- | --- |
| [Historical manifest](../ops/evidence/7b20d84/manifest.json) | `0e1dd65fed1aac3c3578e02d83dfc8dd1ffc183fef7cc7b72f56656916579aa0` |
| Replay script | `da19503500438619c68ad762057d7af4eb5e12f4cfa69f5be0648c54e70f3452` |
| `source.tar` | `302fc8b9bee9bdd6a2ba42b847b00d80aeb83c50ce31ee801242fec20e976c9c` |
| `python.cdx.json` | `1cb32e3a2279cfe4d9fbdc49095ff6f9ed885d723b76133d9ab7bfcfed1c4f1d` |
| `review.json` | `b632c6d25566fe880c9ad140a9eef40a0f94c305befe9b947c25849151852271` |

Run `python -m pytest -q -rs tests/build_review/test_replay.py` in the locked test environment.
Require all 12 checks for this replay. A skip on a different platform means
the build evidence is missing. The first run failed with the CLI absent. The
missing-report regression then exposed an unhelpful interpreter flag in the failure
message. The retest identifies packet verification and preserves the hold.
All 12 checks passed on the pinned builder. The broader run below passed 36
checks including the existing [advisory and incident drill](../tests/integration/test_recovery.py).

```bash
python -m pytest -q -rs tests/build_review/test_replay.py tests/contract/test_evidence_packet.py \
  tests/contract/test_provenance.py tests/contract/test_offline_build.py \
  tests/integration/test_recovery.py
```

Separate checks on the new helper retained Bandit 1.9.4 B404 and B603 (low)
and Ruff 0.17.8 S603. The subprocess calls use fixed argument lists, checked
executables or the current trusted interpreter, and no shell. A substituted Git
executable was rejected before launch. The release maintainer must independently
review process isolation, binary origins and the findings. No suppression or
waiver applies. Gitleaks 8.28.0 reported no matches with full redaction on
`ci/` and `tests/build_review/`. These results apply to the replay change only.

```bash
bandit -r ci --ignore-nosec
ruff check ci --select S --ignore-noqa
gitleaks dir --redact=100 ci
gitleaks dir --redact=100 tests/build_review
```

## Compare installed environments separately

Use an external trusted Python 3.12 interpreter on Linux after two offline uv
installs at the same absolute path. Move each completed tree aside before the
next install. Set `installed` to their parent directory and keep both trees
inactive and read-only during comparison.

```bash
python -I -S ci/installed.py "$installed/first" "$installed/second"
python -m pytest -q tests/build_review/test_installed.py
```

The comparator requires distinct roots, the pinned lock, Python 3.12.14 metadata,
118 Linux package names and versions, the expected uv files and a complete set
of installed `RECORD` paths. It rejects unclaimed files, unexpected links, special
files, empty directories and differences. It never follows links or opens paths
from a `RECORD`. The fingerprint is SHA-256 over compact ASCII JSON rows sorted
by relative path. Each row contains the path, full POSIX mode and file SHA-256,
raw link destination or null for a directory. The root is `.`. Timestamps,
owners and extended attributes are outside this comparison.

The first comparator accepted matching empty directories and ambiguous paths
containing `missing/../`. Both examples now fail. All 19 fixture checks passed.

### Check the installed package records

For T045 also run the strict check on the same pair of inactive environments.
Two identical installations can contain the same incorrect bytes. The default
comparison still measures repeatability and leaves `recordHashesVerified` false.

~~~bash
python -I -S ci/installed.py --check-records "$installed/first" "$installed/second"
~~~

The strict mode compares each distribution's unpadded URL-safe SHA-256 and byte
count to the file measured during the tree walk. It never follows a path from
a record. Count all owners of shared files. Require each distribution's own
metadata and one unhashed self row. Missing, ambiguous or malformed rows fail
the check. The JSON summary reports counts per installation when the two trees
match. Any disagreement exits nonzero. Preserve both the output and exit status.

**HOLD.** The [merged installations](../ops/evidence/ab4b5a2/README.md) reproduced
three discrepant claims over two dbt paths in each tree. Keep this failure
visible for independent review. A local RECORD and its payload can change
together. A clean comparison cannot authenticate the wheels, interpreter
targets, tool origin, runtime behavior or release authority. Keep the installed
tree fingerprint separate from the source tar digest.

### Check the isolated dbt trial explicitly

Keep the default checks on the original installations. For the [separate
directories experiment](../ops/dbt-ownership.md#separate-directories-trial)
use two private, inactive trees at the tested layout.

~~~bash
python -I -S ci/installed.py --check-records --split-dbt "$trial/first" "$trial/second"
~~~

This mode requires every Linux pin in its designated root. The ordinary
site directory holds 115 packages, the adapters directory holds dbt-adapters
and dbt-bigquery, and the DuckDB directory holds dbt-duckdb. The check reads
the path file as bytes, validates both target locks, disallows extra path
files and checks the known Google namespace file against its developer digest
when present. It checks package directory names and file ownership in each
root. Executable launchers can only be claimed from the main site directory.
It never starts either target interpreter.

A successful result reports `layout` as `split-dbt` with `promotion` still
`HOLD`. The check compares installed records. It cannot authenticate the
packages, verify dependency resolution at runtime, approve the path list or
authorize a release. Preserve any failed dependency checks for independent
review. Never retry a failed default check with a different layout to get a pass.

### Verify a metadata relocation against its inputs

For the [metadata placement trial](../ops/dbt-ownership.md), keep both original
three-root installations and both output copies offline and inactive. The
command below requires all four trees. Use an external Python interpreter.

~~~bash
python -I -S ci/installed.py --check-records --split-dbt \
  "$source/first" "$source/second" --relocated "$copies/first" "$copies/second"
~~~

The comparator verifies the original pair first. It predicts the output by
moving only the three adapter `.dist-info` directories to `site-packages`
and prefixing their installed `dbt/` paths with the original relative layer.
No recorded payload hashes, sizes or code may change. Both copies must match the prediction
by path, mode, bytes and link target. A matching change to both copies and
their own records still fails if it differs from the originals.

The top-level digest describes the inputs. The `relocated` object contains
the output digest and the number of prefixed paths. The command only reads
files and always retains `HOLD`. A complete inventory can coexist with broken
imports. Check dependencies and imports separately on isolated functional
copies. This test cannot authenticate the input archives or approve a layout.

## Check supplier inventories in the Linux wheels

**T045 · Developer comparison at [3b5fa5e](https://github.com/vjsequi/renewable-energy-intelligence/commit/3b5fa5e57bddd9e99cda5c6885f81254c7a4062a) · HOLD.** Use the
[offline reader](https://github.com/vjsequi/renewable-energy-intelligence/blob/3b5fa5e57bddd9e99cda5c6885f81254c7a4062a/ci/supplier_inventory.py) to see which components
the wheel suppliers declared. Keep the application lock, supplier declarations
and [build helper inventory](../specs/001-portfolio-operations/security/stage-5-halo.md)
separate. A declaration cannot establish which code a build linked or ran.

Use a trusted external CPython 3.12.14 interpreter. Point `env_dir` at an
absolute path to an inactive Linux installation in a private, read-only
workspace. Set `scratch` to a fresh private directory outside that tree.
First check the [locked inputs and installed records](#check-the-installed-package-records).
Retain any discrepancies. The supplier comparison can still help investigate a held tree.

~~~bash
set -euo pipefail
umask 077
python -I -S ci/supplier_inventory.py "${env_dir:?}/lib/python3.12/site-packages" \
  > "${scratch:?}/suppliers.json"
sha256sum "$scratch/suppliers.json"
~~~

Only six reviewed documents under top-level `*.dist-info/sboms/` are in scope.
The reader checks the file set and SHA-256 values before reporting results.
It never imports packages from that installation. Failure returns a nonzero
status and leaves stdout empty. The two [fixed-order installs](../ops/toolchain-checks.md#reproduce-both-full-installations)
and the regression environment each produced 51,539 bytes with SHA-256
`17e4bae1280ffb1aff5125b93cd4985909eeb2505ccaab05121010e1ea322ab0`.
Keep the local output private.

Each document identifies the parent distribution, filename and digest.
Component rows give the ecosystem, name, version, supplier scope and
supplier SHA-256 in order. Null means unspecified. The separate tool rows
give names and versions. File paths, URLs and author metadata are omitted.

| Wheel reporting Rust dependencies | Required | Excluded | Required without SHA-256 | Dependency edges |
| --- | ---: | ---: | ---: | ---: |
| cryptography 51.0.1 | 33 | 7 | 7 | 86 |
| pydantic-core 2.50.5 | 97 | 4 | 0 | 225 |
| rpds-py 2026.9.1 | 15 | 2 | 0 | 27 |
| Ruff 0.17.8 | 302 | 16 | 34 | 966 |

**Review order.** The first three parents occur in the base or analytics
groups. Their 145 required rows cover 136 distinct Cargo name and version
pairs. Ruff appears only in development. Its 302 required pairs share 23
with the first three. Review the resulting 415 distinct required pairs by
parent. Retain all 29 excluded rows separately. All 42 missing hashes
across both scopes were path references, including one excluded Ruff row.

The other two documents need different interpretations.

- The second cryptography document lists OpenSSL 4.1.1 with a hash and no
  scope. Verify the actual linked library separately.
- The platformdirs 4.16.0 document marks its composition incomplete and
  lists 17 supplier build tools. All 323 file hashes it reports for
  setuptools 84.2.1 match the retained helper, including the nested wheel
  RECORD that names the absent launcher. Its list omits the outer RECORD
  and 24 INSTALLER or REQUESTED files. This corroborates the file claims.
  The [launcher discrepancy](../specs/001-portfolio-operations/security/stage-5-halo.md#build-tool-inventory)
  still needs a supplier explanation.

The [retest record](../ops/validation.md#supplier-inventory-regression)
describes graph checks, coverage limits and assigned follow-up. The reader
performs no advisory lookup and cannot qualify a build.

### Trace Cargo components without individual hashes

The [path report](https://github.com/vjsequi/renewable-energy-intelligence/blob/31063bf48f69cd1d2a988fcc337673eeeef4fc7e/ci/supplier_inventory.py) supplements the original inventory. Use the same inactive environment and an external interpreter as above. Run from the evidence checkout. Keep the output private.

~~~bash
set -euo pipefail
umask 077
python -I -S -B ci/supplier_inventory.py --cargo-paths \
  "$env_dir/lib/python3.12/site-packages" > "$scratch/cargo-paths.json"
sha256sum "$scratch/cargo-paths.json"
~~~

The reader checks all six pins, then reports the four Cargo graphs. For each path dependency it reconciles the supplier's relative package location against its absolute component reference as text. It never opens those paths. Registry rows require a matching name, version and SHA-256 field. Each missing hash gets one shortest chain from its Cargo root. Equal-length paths use alphabetical order by name and version. Required dependencies must be reachable without passing through excluded nodes.

The owner is the Python distribution. The root identifies the Cargo project inside its declaration. The document hash covers the supplier inventory only. All four suppliers declared all build targets, so a chain alone cannot establish Linux inclusion. For example, the Python distribution `cryptography` 51.0.1 has a Rust root named `cryptography-rust` 0.51.1. Use the right ecosystem and version for each advisory. Review the [frozen inputs and remaining gaps](../ops/evidence/a55de2c/README.md#component-origins-and-remaining-gaps) before relying on the result.

### Prepare the offline advisory inventory

For the [held build](../ops/evidence/a55de2c/README.md#advisory-inventory-by-parent), use the [reader at 12aea35](https://github.com/vjsequi/renewable-energy-intelligence/blob/12aea356fa2dd7fc4b7476de7b6e7c1c087d89f7/ci/advisory_inventory.py). Use the external interpreter, inactive installation and fresh private directory described [above](#check-supplier-inventories-in-the-linux-wheels). Run from the evidence checkout. Keep all three files private.

~~~bash
set -euo pipefail
umask 077
site="$env_dir/lib/python3.12/site-packages"
python -I -S -B ci/supplier_inventory.py "$site" > "$scratch/suppliers.json"
python -I -S -B ci/supplier_inventory.py --cargo-paths "$site" > "$scratch/cargo-paths.json"
python -I -S -B ci/advisory_inventory.py "$scratch/suppliers.json" \
  "$scratch/cargo-paths.json" > "$scratch/review.json"
sha256sum "$scratch/review.json"
~~~

The reader pins the manifest and both supplier reports. The manifest pins the lock, historical advisory file and embedded Terraform component list. Stop on a failed command. A successful comparison still leaves promotion on hold.

Read each row using ecosystem, name, version, parent and scope together. A null snapshot means there is no dated observation for that use. A zero count means that the historical source listed no advisories for that input on that date. Neither supplies current coverage. A null digest leaves the individual component hash open. For example, a lock can list several distributions for one version. The three scanner binaries have their own rows. Their internal modules are a [separate measurement](../ops/evidence/a55de2c/README.md#go-dependencies-in-the-scanning-tools).

### Check the dependencies of the scanning tools

Use the [reader at 81c9929](https://github.com/vjsequi/renewable-energy-intelligence/blob/81c992981b0945817ef6d5b58d44fd6557891836/ci/scanner_inventory.py) from the evidence checkout with an external Python 3.12 interpreter. Set `tflint`, `ruleset` and `gitleaks` to absolute paths to private regular files from the measured Linux archives. The files need no execute permission. Use an empty private `scratch` directory outside the checkout.

~~~bash
set -euo pipefail
umask 077
python -I -S -B ci/scanner_inventory.py "$tflint" "$ruleset" "$gitleaks" \
  > "$scratch/scanners.json"
sha256sum "$scratch/scanners.json"
~~~

Stop on any failure. The reader checks each binary against the [manifest](../ops/evidence/a55de2c/manifest.json) before reading Go metadata from those same bytes. It checks the unframed text against the [separate section measurements](../ops/evidence/a55de2c/README.md#go-dependencies-in-the-scanning-tools). The Go header identifies which copy contains the associated compiler version. No tool is launched and no build flags are exported.

The final check compares the [dependency rows](../ops/evidence/a55de2c/README.md#scanner-and-terraform-comparison) with a separate developer extraction. This catches missing or misattributed rows even if the file hashes match. Preserve the development version, modified source flag and null fields for review. A successful comparison leaves promotion on hold.

## Build and test a candidate

The [source workflow](../.github/workflows/rei-ci.yml) checks a single commit for the simulated pilot. A local run needs neither an Actions runner nor a cloud account. Use a disposable, independently reviewed checkout with no credentials, no network, Git, Python 3.12 and Node 24. Take the expected full commit ID from a separate review record. Run from the checkout root.

~~~bash
set -euo pipefail
umask 077
python3 -I -S -B ci/candidate.py "${REVIEWED_SHA:?full reviewed commit required}"
~~~

The [builder](candidate.py) compares HEAD and the three recipe files with the commit. It exports the same source paths as the [merged packet](../ops/evidence/ab4b5a2/README.md) twice, requires identical bytes, checks the project and both locks, then runs the dashboard suite and four release comparisons on the exported files. The release comparisons use synthetic reports for a matching fixture, self-review, a changed digest and absent reports. The target stays `isolated-test`. A successful command emits one measurement record with `promotion=HOLD`, `authenticatedBuilder=false` and `approved=false`. Temporary archives are discarded. Keep the record private.

For the reproducibility exercise add `--pinned`. This requires the [recorded Git, Python and uv tools](replay.py) and the [Node executable](candidate.py) measured on the development machine. It also checks the normalized CycloneDX output against the lock. Compare two runs in separate clean checkouts. Local tool hashes document the bytes used. The reviewer must establish their origin and the host's integrity separately. The portable check omits the CycloneDX step. Neither profile installs dependencies, runs the full regression, signs a claim or publishes an artifact.

### Hosted execution and independent review

Before executing the candidate, a reviewer can [compare the complete checkout](../ops/security-review/README.md#verify-a-clean-reviewer-checkout) against a separately pinned full export. Keep `-B` in the Python command and repeat the comparison afterwards. A [local control](../ops/validation.md#full-checkout-regression) left ignored bytecode while producing the same report.

This workflow includes the [fetch correction](../ops/validation.md#fetch-isolation-regression)
introduced in `7befb48`. The historical build at `a55de2c` predates it.
Checkout and status checks suppress Git diagnostics because they can include
commit subjects and file paths. A failed command or dirty tree stops the job
before the candidate runs.

The workflow recognises pushes to `main` and `codex/001-portfolio-lld`. Manual dispatch requires the workflow on the default branch. The job requires this repository, an allowed protected branch and the explicit repository variable `REI_CI_ENABLED=true`. A skipped job supplies no test evidence, even if a status display appears green.

- For the Stage 5 delivery branch, follow [solo maintainer development builds](#solo-maintainer-development-builds). This procedure covers isolated developer checks only.
- For other targets, keep the separate platform review before activation. Verify both protected branches, bypass restrictions, independent review of source, workflow and locks, control of the opt-in variable, and owner authorization within the cost limit. Deny pilot credentials, deployment rights and write access.
- Before starting Git, the fetch step requires the runner's `GITHUB_WORKFLOW_SHA` to match the event commit. It also checks `GITHUB_WORKFLOW_REF` against this repository, the exact workflow path and `GITHUB_REF`. Both push and manual dispatch must use the same workflow revision as the source. Missing or inconsistent values stop the job. The [offline tests](../tests/build_review/test_workflow_fetch.py) use file-only Git and synthetic values. These comparisons cannot authenticate the runner or establish that the workflow was independently reviewed.
- The public build step logs [three SHA-256 values](#compare-portable-reports) and retains HOLD. Both processes must succeed and the filter must return exactly three lowercase hex digests. Builder output, report contents and diagnostics stay out of the public log. Reproduce failures privately.
- Only the fetch step receives the built-in read token. It retrieves the event SHA from the fixed repository without running project code or saving the token. The next step checks out the commit and uses a minimal environment. No external actions, package installs, shared caches or publication steps are used. The hosted runner label and its preinstalled tools can change. Environment filtering cannot establish network isolation. Treat all output as preliminary developer evidence.
- If protected branches are unavailable, leave the job disabled. An independent reviewer can retain the reviewed source ID, tree, workflow and lock hashes in a separately controlled record, then repeat the pinned build in isolation and compare all material and output digests. The reviewer must confirm whether this meets CTRL-10. Preserve unresolved findings and complete the [independent verification record](../ops/release.md#independent-verification-record-for-t045). Do not promote a candidate based on this check.

### Compare portable reports

In the same isolated checkout, compare the hosted build with a portable
build of **the same event commit**. The PR preview and the eventual merge
can have identical files but different commit IDs. Use the merge ID for a
push build. Keep shell tracing off and discard output on any failure.

~~~bash
set +x
set -euo pipefail
umask 077
digests=$(
  python3 -I -S -B ci/candidate.py "${REVIEWED_SHA:?full reviewed commit required}" |
    python3 -I -S -B ci/candidate.py --report-digests "$REVIEWED_SHA"
)
printf '%s\n' "$digests"
~~~

The three values follow the same order as the workflow log.

| Log label | Bytes measured |
| --- | --- |
| Candidate report | Exact portable report, including its final newline, as in previous builds |
| Candidate excluding tools | Every field except the top-level `tools` object, including source, archive, recipe, test inputs, materials, inventory, results and hold flags |
| Tools | Only the Git, Python and Node executable hashes in `tools` |

The last two use sorted compact JSON without a final newline. The filter
accepts one exact portable HOLD record under 65,536 bytes for the event
commit. Keep the report schema and expected test counts in sync with the
builder. A pinned record has different fields and fails this comparison.

When only the full and tools hashes differ, the recorded difference is
confined to tool measurements. Compare the executable origins privately.
A difference outside tools requires checking the source, inputs and results
even if tools also differ. A single historical hash cannot distinguish
these cases. Matching values cannot authenticate the runner, prove tool
origins or authorize a release.

### Compare one Actions attempt offline

Use [check_actions.py](check_actions.py) to test whether the saved records for a reviewed REI source job agree. A run can finish with every step skipped. Check both records before counting any hosted test evidence.

Obtain the expected commit, short branch, event, run ID, attempt and job ID from a separately controlled review record. Keep the two original GitHub REST responses in a private directory outside the checkout. For `vjsequi/renewable-energy-intelligence` use the attempt-specific responses under `/repos/vjsequi/renewable-energy-intelligence/actions/runs/{run_id}`.

- Save `/attempts/{attempt}` as `run.json`.
- Save `/attempts/{attempt}/jobs` as `jobs.json`. A latest-attempt listing can change on a rerun. Summaries can omit fields.

From a reviewed checkout with no credentials or network access, run the following with the expected values set separately. Each file must be regular UTF-8 JSON of at most 1 MiB. Keep the directory and files protected against concurrent writes.

~~~bash
python -I -S -B ci/check_actions.py "$records/run.json" "$records/jobs.json" \
  --commit "$commit" --branch "$branch" --event "$event" \
  --run "$run_id" --attempt "$attempt" --job "$job_id"
~~~

The [comparison tests](../tests/build_review/test_actions_evidence.py) cover `push` and `workflow_dispatch` on the two allowed branches. The comparator requires the REI workflow and repository IDs, matching source and attempt, one `source` job on `ubuntu-24.04` and successful completion of setup, fetch, build and teardown in that order. Step numbers can have gaps. A mismatch, unfamiliar job layout or incomplete file blocks comparison. Keep the failure for review.

A match returns `metadataMatched=true` and both file digests with `promotion=HOLD`. The command reads local records only. A reviewer must separately authenticate their origin, check freshness, verify the protected workflow bytes and builder, and match the actual test reports and artifact digest. Matching step names cannot identify which version of a script ran.

### Compare the logged build with a source archive

A successful metadata comparison establishes which steps GitHub reported.
To compare the build itself, supply **all five additional arguments** below.
Keep the original job log private. Record its SHA-256 against the job ID
when collecting it through an authenticated channel. The log lacks a
unique job ID, so a separate record must bind those bytes to the attempt.
Keep the original UTF-8 bytes, including any byte order mark, timestamps,
colour codes and final newline.

Use a separately reviewed copy of this checker with the reviewed
`ci/candidate.py`, `ci/replay.py` and `.github/workflows/rei-ci.yml`.
Keep the checkout, records and expected hashes outside the builder's
control. Obtain the expected source tar digest from the protected review
record. A hash copied from an unverified input cannot establish its origin.

In a clean, offline checkout of the exact push commit, follow the
[candidate procedure](#build-and-test-a-candidate) to create the local
portable report and selected source tar in a new private directory.
The tar excludes the separate test inputs and build recipe.

~~~bash
set -euo pipefail
umask 077
test "$(git rev-parse HEAD)" = "$commit"
git -c tar.umask=0002 archive --format=tar "$commit" -- \
  analytics clients collectors config ops services simulator terraform pyproject.toml uv.lock \
  > "$scratch/source.tar"
python3 -I -S -B ci/candidate.py "$commit" > "$scratch/portable.json"
~~~

Transfer those two files to the verifier without executing their contents.
From the verifier checkout, use the same attempt identifiers as above.

~~~bash
python3 -I -S -B ci/check_actions.py "$records/run.json" "$records/jobs.json" \
  --commit "$commit" --branch "$branch" --event "$event" \
  --run "$run_id" --attempt "$attempt" --job "$job_id" \
  --job-log "$records/job.log" --log-sha256 "$log_sha" \
  --report "$scratch/portable.json" \
  --archive "$scratch/source.tar" --archive-sha256 "$archive_sha"
~~~

The checker reads at most 1 MiB of log content and accepts the current
Ubuntu runner transcript format. It compares job times to whole seconds,
the runner label, logged token permissions, both echoed shell blocks,
the fetch commit, the three output lines, local recipe and material
hashes, the inventory pin and the source tar bytes. Changed formatting,
unexpected build output or a difference outside tools stops comparison.
Preserve the original evidence for review if this happens.

A successful full comparison includes `excludingToolsMatched=true`.
If `toolsMatched` and `fullReportMatched` are both false, investigate
tool origins. The log contains aggregate hashes only. It cannot identify
the particular executable that changed or reconstruct the hosted report.
The recorded image version is a label. This comparison cannot authenticate
the builder, prove isolation or authorize a release. Every result retains HOLD.

### Protect the two build branches

The [repository ruleset](source-review.json) covers only `main` and
`codex/001-portfolio-lld`. It blocks force pushes and deletion, requires a pull
request, dismisses stale approvals and requires resolved conversations. Each
change needs one approval from someone other than the author or last pusher.
There are no bypass actors. The reviewer must inspect the workflow, build
scripts, infrastructure and locks as well as application code. GitHub counts
approvals but cannot establish a reviewer's independence or competence.

**Owner setup**

1. Confirm a second eligible reviewer is available. If the owner is the only
   eligible reviewer, stop before enabling the ruleset. Check existing rules
   and the current value of `REI_CI_ENABLED`. Keep the variable absent or
   `false` during setup. If a matching rule already exists, compare it and
   avoid creating a duplicate.
2. Save the reviewed JSON file. In repository **Settings → Rules → Rulesets**,
   choose **New ruleset → Import a ruleset**, inspect both full refs, the
   active status and empty bypass list, then save. As an alternative, the
   owner can use the following command once from the reviewed checkout.

~~~bash
gh api --method POST repos/vjsequi/renewable-energy-intelligence/rulesets \
  --input ci/source-review.json --jq '{id, name, enforcement}'
~~~

3. An independent platform reviewer should inspect the saved rule, including
   its bypass list, and read the effective rules on **both** branches. Check
   for `deletion`, `non_fast_forward` and `pull_request` with the reviewed
   parameters. Confirm both branch flags are true. Stop on any discrepancy.

~~~bash
repo=vjsequi/renewable-energy-intelligence
gh api "repos/$repo/rulesets" --jq '.[] | {id, name, enforcement}'
for ref in main codex%2F001-portfolio-lld; do
  gh api "repos/$repo/branches/$ref" --jq '{name, protected}'
  gh api "repos/$repo/rules/branches/$ref" --jq '.[] | {type, parameters, ruleset_id}'
done
~~~

### Solo maintainer development builds

For Stage 5 on `codex/001-portfolio-lld`, a second agent can perform the
technical platform review. The owner decides in chat. This lets a solo
maintainer use the read-only `source` job for feedback without recruiting a
second person or attesting to checks the agents performed. Keep the result
as developer evidence with `promotion=HOLD`. The two agents may share
an environment or miss the same defect. Disclose that limitation to the
owner when requesting approval. Only the owner can decide whether to
proceed with this development run. Existing release findings stay open.

1. **Prepare the change.** The implementing agent tests the change, opens
   the PR and checks the proposed merge tree. Record the PR, base and head
   commits, preview tree and required GitHub Actions `pr-build` result.
2. **Check the build.** A different agent who did not implement the change
   inspects the diff and proposed inputs, including source, Terraform,
   workflows, build scripts and locks. Check the [live rules on both branches](#protect-the-two-build-branches),
   empty bypass lists and [required PR check](#require-the-build-on-the-delivery-branch).
   Verify who can change the workflow and variable and confirm the standard
   Ubuntu runner is within the approved cost limit. Only the fetch step may
   receive the read token. Confirm no repository writes, pilot secrets,
   cloud credentials, publishing or deployment. Report failures and any
   gaps in visibility.
3. **Ask once.** Explain the change, rationale, test results, risks and
   recommendation. Identify the exact PR head, base and target. State whether
   the request includes the review agent submitting its GitHub review, the
   merge and the resulting source build. An explicit owner approval in chat
   is sufficient for those named actions. Record the owner role, UTC time,
   scope and evidence references. Keep private messages out of GitHub.
   If the variable is true or its value is unknown, assume a merge will
   start the job. Do not merge unless the decision covers that run.
4. **Enforce the decision.** Only an eligible, authorized reviewer may
   submit a GitHub approval. Label an agent review as automated. Never
   self-approve, impersonate the owner or bypass a rule. Recheck both
   revisions, the preview tree, required checks and review status before
   merging. Stop on a changed input, missing control or blocking finding.
   Refresh the evidence and obtain a new decision if the proposal changes.
5. **Verify the result.** Compare the merged tree with the reviewed preview.
   Check the [actual source attempt](#compare-one-actions-attempt-offline)
   against the merge commit and record its outcome. Reading the variable may
   be unavailable. Distinguish an owner-reported setting from an API
   observation. Verify execution separately. A skipped job supplies no
   test evidence.

This procedure confers no independent human sign-off. Preserve the
[separate verification roles](../ops/release.md#independent-verification-record-for-t045),
Stage 6 assurance, Stage 7 QA and separate stage, risk and release decisions.
It does not authorize changes to `main`, permissions, spend or deployment.

#### First build

The `source` job runs after a push or dispatch. Requiring it before merge
would leave the pull request waiting for a check it cannot start. Keep it
out of the required status checks. The [pull request build](#pull-request-build)
uses its own trigger and isolated job.

The [integrated workflow at 242e5ec](https://github.com/vjsequi/renewable-energy-intelligence/blob/242e5ec6a25e6068bfef38becd8664026f6ef954/.github/workflows/rei-ci.yml)
includes the report digest change from `71f867a` and suppresses checkout
diagnostics as of `8cb1f24`. Earlier versions can expose private output.
Keep them disabled. Apply the [hosted execution prerequisites](#hosted-execution-and-independent-review)
to the actual target before the first build and on each subsequent change.
The repository variable applies to both allowed branches. Review the effect
on both before enabling it or introducing the workflow on another branch.

The **repository variable** `REI_CI_ENABLED` under **Settings → Secrets and
variables → Actions → Variables** must be `true` for the job to run. Setting
it does not trigger a run or grant merge approval. With a README-only default
branch, use the next reviewed, owner-authorized delivery change. Manual
dispatch requires the workflow on the default branch. Do not push an empty
commit or merge to `main` to start a build.

Compare the resulting [run and job records](#compare-one-actions-attempt-offline)
with the reviewed revision. A skipped job or a green badge alone cannot
establish that tests ran. To suspend future builds, set the variable to
`false` and leave the ruleset active. Check for already queued or running jobs.
Neither the ruleset nor a passing build authorizes a release.

## Least-privilege CI proposal

The source workflow above is gated. Full build isolation, trusted provenance and release authority remain unverified.
Apply [CTRL-10](../specs/001-portfolio-operations/contracts/operations.md#build-and-release-evidence)
and [ST-10A through ST-10D](../specs/001-portfolio-operations/security/security-test-plan.md)
before considering any promotion.

1. **Review and isolate.** Require protected independent review of the exact
   source, infrastructure, workflow and locks. Pin future actions by full commit
   and runner images by verified digest. Use an ephemeral worker with default
   permissions denied. If checkout requires it, grant only `contents: read` to an
   isolated fetch step and discard credentials before build. Never run untrusted
   changes in a privileged event or share writable caches across trust levels.
   Deny build access to tokens, OIDC, pilot data, cloud metadata, signing keys,
   deployment, package writes and repository writes. Enforce isolation outside
   the script and demonstrate the denials.
2. **Authenticate separately.** An independently controlled verifier must check
   the actual builder, workflow identity, reviewed commit, material digests,
   target, SBOM, artifact digest and complete current scan results. Require signed
   provenance from that trusted service or equivalent independent authentication.
   Verify the signature and issuer, builder and workflow identity against trust
   policy held outside the candidate. Retain the protected evidence, finding
   dispositions and independent retests. A worker cannot designate its own
   verifier or issue its own trusted approval.
3. **Keep release separate.** A separate human authority must verify the exact
   target and digest under [the release procedure](../ops/release.md). Missing,
   unverifiable or disputed evidence blocks promotion. On a new advisory,
   quarantine affected digests, preserve prior evidence and repeat review and
   verification on a fix or known-good rollback. Follow the [recovery drill](../ops/recovery.md)
   for current grants, holds and owner approval after compromise. Independent
   assurance and human stage acceptance remain pending.
