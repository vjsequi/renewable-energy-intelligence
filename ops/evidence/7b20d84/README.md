# Stage 5 security evidence for the simulated pilot

**Hold for independent verification.** Codex prepared this developer record on 21 December 2026 for [7b20d847eb271fa5419cb16ff5509d2c4a37ee89](https://github.com/vjsequi/renewable-energy-intelligence/commit/7b20d847eb271fa5419cb16ff5509d2c4a37ee89), branch `codex/001-portfolio-lld`. The project owner is vjsequi. Independent reviewer and release authority decisions are pending. [SEC-10 and CTRL-10](../../../specs/001-portfolio-operations/contracts/operations.md) require a reviewed revision, verified builder and separate release authority. This record supplies local checks for T045 and a review handoff for T039.

## Scope and trust

The artifact is a **140-file Git source archive** for `isolated-test`. Its SHA-256 is `302fc8b9bee9bdd6a2ba42b847b00d80aeb83c50ce31ee801242fec20e976c9c`. The [manifest](manifest.json) binds it to both dependency locks, the inventory and six report files. The archive differs from the [previously measured export](../../release.md) by six operations documents and measurement files. The runtime, Terraform and locks are unchanged. This evidence commit follows the measured revision. It cannot certify itself or a future image.

GitHub reported the feature branch and main as unprotected. The measured commit was unsigned, with zero check runs and zero push workflow runs. The branch rules endpoint returned HTTP 403 under the current plan. No GitHub Actions workflow, container base image or release identity participates in this local build. Build policy declares no release or secret grants. Tests ran with an empty environment plus explicit tool paths, local home, locale, UTC and offline settings. Effective platform isolation and a protected source review remain unverified. No settings, access, subscription, deployment, approval or public visibility changed.

### Verify the exact export

Start with a separately trusted checkout and the expected manifest SHA-256 from the reviewer’s own records. The digest recorded for comparison in this developer run is `0e1dd65fed1aac3c3578e02d83dfc8dd1ffc183fef7cc7b72f56656916579aa0`. A copy of the digest from the same branch can establish internal consistency only. Review [the checker](../recheck.py) before use. From the repository root with Git 2.56.1, Bash and Python 3.12 run the following command after supplying the expected digest.

```bash
set -o pipefail
revision=7b20d847eb271fa5419cb16ff5509d2c4a37ee89
git archive --format=tar "$revision" analytics clients collectors config ops services simulator terraform pyproject.toml uv.lock |
  python -I ops/evidence/recheck.py ops/evidence/7b20d84/manifest.json "${EXPECTED_MANIFEST_SHA256:?supply trusted digest}"
```

The checker reads the tar stream without extracting or running any candidate files. It compares the Git revision, file count, locks, report hashes and the Python package set in the lock, advisory report and software bill of materials. It cannot verify the author's identity or the truth of a scanner's conclusions. Its only success state retains the hold. Separate negative tests changed the archive, report, manifest and report list and removed a report. All were refused. The existing release comparator rejected the actual unapproved packet. The [checker tests](../../../tests/contract/test_evidence_packet.py) and other release controls passed 24 targeted checks after the packet was written.

## What ran

| Evidence | Actual outcome | Remaining decision |
| --- | --- | --- |
| [Python CycloneDX 1.5](python.cdx.json) | uv 0.13.9 exported 119 external packages with 11 direct dependencies across all groups and 108 transitive packages. All 534 distribution URLs and SHA-256 values matched the lock. The graph excludes the environment-specific build helper. | Recheck the new artifact if any input changes. |
| [Advisory results](advisories.json) | pip-audit 2.10.1 reported no known PyPI advisories for any of the 119 pins or the separately checked setuptools 84.2.1 build helper. No skips. | This is a dated Python check. Re-evaluate current advisories for the actual runtime image, toolchain and upstream binaries before release. |
| [Terraform tooling inventory](terraform-modules.tsv) | Syft 1.38.0 catalogued 260 embedded entries in Terraform 1.17.3 and 85 in the Google provider 8.12.0. Both binaries matched signed upstream archives. | Entries without a module checksum use the explicit marker `NOT_EMBEDDED`. Eleven Terraform internal or main modules lack embedded versions. The provider main module carries a `+dirty` build label. Resolve these against the signed binaries with the release maintainer. The catalog does not establish advisory status. |
| [Python and JavaScript findings](source.json) | Bandit 1.9.4 examined 59 Python files, 7,361 lines, no skips or parse errors, four medium and seven low findings. Ruff 0.17.8 retained eight overlapping indications. ESLint 10.17.0 with eslint-plugin-security 4.2.1 checked seven JavaScript modules, zero errors and 98 warnings. | Developer triage below. Independent disposition remains open. |
| [Secrets](secrets.json) | Gitleaks 8.28.0 with default rules and full redaction returned zero matches in the export and 62 reachable commits including merge diffs. | Scope ends at the named revision. No claim about untracked material, other branches or managed secret stores. |
| [Terraform configuration](terraform.json) | Checkov 3.4.15 found 25 resources, eight passed checks, six failures, no skipped checks or parsing errors. Repeating without quiet mode gave the same totals. Formatting, validation, TFLint 0.66.0 and eight mocked plan tests passed. | The six policy results need explicit disposition. Mock plans cannot prove deployed IAM, logging or storage behavior. |

Normalized reports retain tool versions, outcomes, locations and rule IDs. They omit raw source excerpts, local paths and possible secret material. The CycloneDX file omits the random serial number and export time. No scanner finding was suppressed. Tests and examples are outside the runtime source scan. The history check covers tracked content.

## Findings and recommended actions

| Area and references | Developer assessment | Accountable action before clearance |
| --- | --- | --- |
| **Source review and builder identity**, RISK-10 | The current GitHub configuration supplied no protected review, authenticated build or independent attestation for this digest. A reproducible tar alone leaves the author and reviewer roles unresolved. | Release maintainer to preserve the hold. Establish protected review or an independently controlled review and build process satisfying CTRL-10. Record the reviewer, target and actual builder, authenticate the exact digest and reports, and retain separate release authority. |
| **Storage access logging**, CKV_GCP_62, RISK-09 | The replay bucket has no bucket logging destination in this Terraform module. Effective Cloud Audit Logs and their retention were not evidenced. An unauthorized read could be hard to reconstruct. | Platform owner to demonstrate equivalent protected object-read and write audit coverage, inspect retention and test access with separate roles. If missing, add scoped audit logging before operational use. Avoid retaining payloads or extending provider deadlines. |
| **Object versioning**, CKV_GCP_78, RISK-07 and RISK-09 | The seven-day archive is a short-lived replay copy. [Storage configuration](../../../terraform/storage.tf) disables soft delete and uses lifecycle expiry. Object versioning would create additional copies subject to rights limits. The export role permits creation without overwrite or deletion. | Platform owner to verify effective write restrictions, replacement detection and recovery from retained receipts. Assess versioning together with explicit noncurrent-version deletion if stronger recovery is required. No exemption assumed. |
| **Key custody**, CKV_GCP_80, CKV_GCP_81 twice and CKV_GCP_83, RISK-08 | Four checks call for customer-supplied keys covering one table, two datasets and a topic declaration. [CTRL-08](../../../specs/001-portfolio-operations/contracts/operations.md) explicitly selects Google-managed encryption at rest for the synthetic pilot. The scan does not indicate plaintext storage. | Security reviewer to confirm applicability and obtain evidence of effective encryption. Reopen key custody for changed data classification or a new contractual obligation. No keys provisioned and no waiver recorded. |
| **Python query construction**, B608 and S608 | The four sites are the HTML day template, two parameter placeholder lists, and the choice of a fixed hour or day grouping expression. Values remain bound. | Application reviewer to confirm query choices and data binding at the recorded lines. |
| **Python randomness and process launches**, B311, S311, B404, B603 and S603 | Randomness serves seeded simulation only. The scripts use the current interpreter, fixed entry points and no shell interpolation. The earlier three path-dependent dbt launches were replaced. | Confirm build environment trust and process isolation. Preserve the [launcher regression](../../../tests/contract/test_offline_build.py). |
| **JavaScript**, 97 dynamic property warnings and one timing warning | The recorded lookups select authorized rows, time slots, technology, scenario and display labels. The timing rule at `day.js:353` compares the public URL fragment with `player`. No credential comparison or dynamic code execution was identified. | Reviewer to check the allowed key sets and scoped payloads. Repeat foreign-site and revoked-access cases before independent sign-off. |

## Reproduction and retained failures

1. Use a fresh checkout of the candidate. Export the entire lock in CycloneDX format with `uv export --offline --frozen --group analytics --format cyclonedx1.5`. For advisory coverage materialize a requirements file containing each external package pinned once, all lock hashes and no platform markers. Run `pip-audit --disable-pip --require-hashes --strict -r locked.txt -f json`. The bulk OSV feed returned 403. PyPI package metadata supplied the advisory results. A preliminary run without hashes emitted a warning. A strict hashed run gave the same results. Only public package identifiers went to PyPI.
2. Build from the normal marker-aware `uv export --offline --frozen --group analytics --no-header --no-annotate --no-emit-project` output. An initial binary-only attempt stopped because halo 0.0.31 is source-only. The fresh build used a clean cache, `uv pip install --require-hashes --no-deps --build-constraints build.txt -r runtime.txt`, with `setuptools==84.2.1` in the build constraint. Verify the helper wheel digest separately. All 118 eligible Linux packages matched and passed `uv pip check`. Only the Windows and Emscripten tzdata pin was inactive.
3. The clean candidate test run started 21:37:11 UTC. Python 3.12.14 passed **271 tests in 285.97 seconds**. Node 24.22.3 passed **26 dashboard tests**. Use `python -m pytest -q` and `node --test tests/dashboard/*.mjs`. No live service was exercised.
4. Scan the isolated export with `bandit -r analytics clients collectors ops services simulator --ignore-nosec -f json` and `ruff check analytics clients collectors ops services simulator --select S --ignore-noqa --output-format json`. Use the ESLint security plugin's recommended configuration plus the four rules listed in the source report. The initial deprecated ESLint 9.39.1 run and the 10.17.0 rerun gave the same counts. Use `gitleaks dir --redact=100` on the archive contents. A first branch scan counted 61 commits. Repeating `gitleaks git --log-opts="--full-history -m $revision" --redact=100` against Git included the merge.
5. The local Go command could not list embedded modules. Syft scanned the two binary files locally. The HashiCorp signing subkey in the manifest belongs to primary key `C874011F0AB405110D02105534365D9472D7468F`. Both checksum signatures verified, all 12 provider ZIP hashes matched the Terraform lock and both installed binaries matched the verified Linux archives. The local filesystem mirror reported the provider as unauthenticated during initialization. The separate signature and byte checks supplied the origin evidence. Repeat the [mock plan checks](../../../terraform/README.md) with no backend and `checkov -d terraform --framework terraform --skip-download --download-external-modules false -o json`. The checker still returned six failures.

## Separate check of the evidence files

The subsequent evidence change is outside the 62-commit candidate scan. The first whitespace check identified empty trailing fields in the module inventory. The final inventory labels absent checksums explicitly. The manifest digest was regenerated and all integrity checks repeated.

A full-redaction Gitleaks scan of these evidence files returned **12 generic-api-key matches**. The developer matched all 12 to public verification data, with no credential material identified. The disposition awaits independent review. No ignore rule was added.

| Location | Matched value and verification |
| --- | --- |
| `manifest.json` line 35 | Public HashiCorp signing fingerprint, compared with the verified signature status for both checksum files. |
| `manifest.json` line 44 | SHA-256 of the redacted history report, compared with the digest of the local report bytes. |
| `terraform-modules.tsv` lines 5, 35, 95, 234, 240, 250, 251, 265, 335 and 340 | Public Go module checksums next to module names. All ten matched the Syft inventory for the same binary, module and version. |

## Handoff

The [risk register](../../../specs/001-portfolio-operations/security/risk-register.md) retains the prior pilot decisions. A designated independent reviewer must record evidence and dispositions against this revision. A separate authority must authenticate the build, verify the intended artifact and complete the [release checks](../../release.md). Retain failed results and independently retest each change. Keep T045 and the dependent T039 handoff open until that work is complete. Human acceptance is required before entering Stage 6.
