# Stage 5 developer handoff for the isolated pilot

**22 December 2026 · HOLD** · The delivery lead selected [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e) after the [denial and clock retests](../../validation.md#journal-and-advisory-retest). Use that commit for review. The evidence commit adds files under `ops` that would change a new export. No permission, risk or release decision is recorded here.

The [manifest](manifest.json) identifies the tree, selected paths, material and recipe hashes, tool digests, test input and 166-file source tar for `isolated-test`. The tar SHA-256 is `7e077f1deae4b828b00b198d1a935275dcb08d8dfd413883a2737c5a4755f96c`. Two local worktrees with one Git store gave byte-identical source exports and pinned measurement records. The workflow and CI helpers are reviewed separately from the tar. The complete test suite runs on the checkout. The developer cannot authenticate the host or authorize promotion.

## Decisions and open work

| Evidence | Result on the selected revision | Who acts next |
| --- | --- | --- |
| [Build inputs](../../../ci/README.md#build-and-test-a-candidate) | 11 direct and 108 transitive Python pins, 534 distributions. Frozen offline export matched the [retained SBOM](../7b20d84/python.cdx.json) after removing the generated timestamp and serial number. All material hashes and the recipe matched. | The build reviewer must independently retain the source, recipe and material pins and establish tool origin, actual builder identity and isolation. The local Git commit is unsigned. |
| Dependencies | The [21 December advisory snapshot](../7b20d84/advisories.json) covers the same 119 Python pins. No live lookup ran. The [embedded inventory](../7b20d84/terraform-modules.tsv) is reused against matching Terraform and provider binary digests. | The release maintainer must verify current advisory coverage, [supplier dependencies](../../../ci/README.md#check-supplier-inventories-in-the-linux-wheels) and [three conflicting package claims](../../dbt-ownership.md#finding). Reproducible bytes alone did not resolve ownership. |
| [Source](source.json) | Bandit checked 65 Python files with one medium and seven low findings. Ruff S flagged five. CI added three low Bandit findings and one Ruff S finding. ESLint recorded 98 warnings and zero errors on seven dashboard modules. | The application reviewer must check the remaining HTML string alert, deterministic simulation, subprocess boundaries and JavaScript handling. Three earlier SQL alerts disappeared after [binding named columns](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a). Retain the [original results](../ab4b5a2/source.json). |
| [Secret scans](secrets.json) | Gitleaks reported 13 matching locations in both the export and the 115-commit history including merge diffs. The hits point to earlier checksum and fingerprint metadata. Only redacted locations are retained. | The security reviewer must verify the classification against original metadata. No rule was suppressed. |
| [Infrastructure](../../infrastructure-review/README.md#six-open-checkov-results) | Nine mock plans, format, validation and TFLint passed. The offline provider mirror reported unauthenticated installation. Checkov reproduced [eight passes and six failures](../7b20d84/terraform.json) on 25 resources with no skips or parse errors. | The platform owner and security reviewer must assess four customer-managed key checks against CTRL-08, prove archive access logging and check recovery against seven-day expiry before retaining versions. A journal denial cannot demonstrate cloud logging. |

The developer comparator denied a candidate with no independent review. Archive reconciliation rejected the previous build and all 14 missing or changed manifest and report variants. A separate check rejected the previous pinned build record. The four positive and negative workflow smoke checks use synthetic reports. The [independent verification record](../../release.md#independent-verification-record-for-t045) remains open. The [handoff](../../../specs/001-portfolio-operations/security/stage-5-handoff.md) separates developer results, later reviews and authority over a deployment.

## Compare offline

Review the source before running it. Use a clean checkout of the exact implementation, the [pinned tools](../../../ci/replay.py), a private empty scratch directory outside that checkout and a copy of this evidence directory. Set `scratch` and `evidence` to their absolute paths. For a developer replay the recorded `manifest_sha` is `7643f49090dfc3a1593d049fbd8cbe0d76fe70d03727a50c3f3d8f1c1b55d573` and `build_sha` is `9f8b0ed5fbaf1f0f35d68995780dbc734fa55a293924a947090b308b2f956bb7`. An independent verifier must supply both from separately protected records. This comparison checks report bytes. Repeat the [scanner procedures](../ab4b5a2/README.md#recheck-without-a-network) to verify execution, scope and findings.

Set `review_tool` to the absolute path of a separately reviewed copy of [reconcile.py at 7cf18ea](https://github.com/vjsequi/renewable-energy-intelligence/blob/7cf18eaedab55b46829f5a3110e0eaaa057f20ce/ops/security-review/reconcile.py), outside the candidate. Use the [full checkout comparison](../../security-review/README.md#verify-a-clean-reviewer-checkout) before and after this procedure. Set `full_tar` to the absolute path of the first complete export and `full_sha` to its separately retained SHA-256. Keep the export outside the candidate. Run the comparisons from the reviewer environment with the original pins. Keep the reviewer inputs and tool inaccessible to the build worker. This local example assumes trusted tools and a private workspace. It cannot establish those isolation controls.

~~~bash
set -euo pipefail
umask 077
revision=a55de2cbc420debf0fc904c2bf3f1c7d90d3764e
test "$(git rev-parse HEAD)" = "$revision"
test -z "$(git status --porcelain)"
packet=$(mktemp -d "${scratch:?}/rei-evidence.XXXXXXXX")
cp "${evidence:?}"/{manifest,source,secrets}.json "$packet/"
for report in advisories.json python.cdx.json terraform.json terraform-modules.tsv
do
    git show "$revision:ops/evidence/7b20d84/$report" > "$packet/$report"
done
git -c tar.umask=0002 archive --format=tar "$revision" -- analytics clients collectors \
    config ops services simulator terraform pyproject.toml uv.lock > "$packet/source.tar"
python -I -S -B "${review_tool:?}" --coverage \
    "$packet/manifest.json" "${manifest_sha:?}" "${full_tar:?}" "${full_sha:?}" "$revision"
python -I -B ops/evidence/recheck.py "$packet/manifest.json" "$manifest_sha" < "$packet/source.tar"
python -I -B ci/candidate.py "$revision" --pinned > "$packet/build.json"
python -I -S -B "${review_tool:?}" --build \
    "$packet/manifest.json" "$manifest_sha" "$packet/build.json" "${build_sha:?}" "$revision"
test -z "$(git status --porcelain)"
echo "Local match only. Release remains on hold."
~~~

The [scanner comparison](../../validation.md#scanner-coverage-regression) checks the selected archive against the complete export, including paths, bytes and modes. It compares the recorded Bandit and ESLint file lists with their expected scope and checks all nine exit records. Ruff records findings only. [Repeat the scans](../../security-review/README.md#checking-scanner-scope) to check execution. A matching exit code of 1 still requires finding review.

The [combined check](../../validation.md#build-report-regression) requires the report hash supplied by the reviewer to match `pinnedRecord` in the verified manifest. It then compares the actual bytes with the sorted JSON line expected for this pilot, including 26 dashboard checks, four release checks, 11 direct and 108 transitive packages and 534 distributions. Revisit those expectations when the reviewed build format or coverage changes. A match retains `HOLD`. Do not substitute a portable result, a normalized archive or a pin taken from the report itself.

## Check the later evidence edit separately

The staged secret scan flagged [line 40 of this manifest](manifest.json#L40). The delivery lead reproduced the value by hashing the complete [redacted report](secrets.json). This is a report digest. Keep the alert for independent confirmation. It belongs to the evidence edit, outside the candidate's 13 locations.

## Dependency coverage at the frozen revision

**22 December 2026 · ST-10A and ST-10C · Developer evidence only.** The build lead matched all 534 distribution references in the [frozen lock](https://github.com/vjsequi/renewable-energy-intelligence/blob/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e/uv.lock) to the original saved PyPI metadata. The [report](../7b20d84/advisories.json) contains no listed advisories for the 119 registry pins and one separate build helper at the snapshot date. Its scope ends there. No advisory refresh ran.

### Recheck the historical metadata

1. Use a private copy of the 120 retained HTTP responses. Normalize Python project names per PEP 503 and preserve versions. Require one successful JSON response per exact pair at `https://pypi.org/pypi/{name}/{version}/json`. Check the SHA-224 of the URL against its cache key and the name and version against the body. HTTP dates ranged from 21:34:05 to 21:38:14 UTC on 21 December. The unsigned cache cannot prove origin or freshness.
2. Require unique keys, no yanked release or selected file and an explicit empty vulnerability list in each response and report row. For each locked distribution, match its exact URL, size and SHA-256 within that release. All 415 wheels and 119 source archives matched, including platform-specific pins. The 119 releases advertised 1,753 files in total. A match compares metadata and says nothing about downloading every file. Separately, the saved 876,263-byte setuptools 84.2.1 wheel matched its report digest and exactly one release file.
3. For each row join fields with tabs, append LF, sort the UTF-8 rows bytewise and hash their concatenation with SHA-256. Use lower-case hex digests. The 120 rows of normalized name, version and SHA-256 of the decompressed JSON bytes gave `19e2e5adda4057ad4847357fedc225e14cadc40b11e06012c97e9de4326fc3b0`. The 534 rows of normalized name, version, URL, decimal size and lock hash including `sha256:` gave `efaae52a2db54f6c8b0ebf8b0412ed11892e65fb25bbf07bcfdc995188758b39`.
4. Eleven separate changes to private copies each failed the intended comparison. Remove a response, change its version, mark the release yanked, insert an advisory, duplicate a file URL, omit a selected file, mark it yanked, change its hash, change its size, append a byte to the helper wheel or remove its release files. Keep raw responses and installation paths private.

### What still needs advisory evidence

| Scope | Developer observation | Verification still due |
| --- | --- | --- |
| Native libraries | All three local environments reported **two OpenSSL versions**. CPython 3.12.14 with built-in `_ssl` reported 3.5.8. The cryptography 51.0.1 backend reported 4.1.1, consistent with its supplier declaration. | Check both versions and their actual usage on the intended builder and runtime. Authenticate the binaries and assess relevant advisories for each. |
| [Wheel declarations](../../../ci/README.md#check-supplier-inventories-in-the-linux-wheels) | The six documents gave identical inventory bytes in three installations. Among 415 distinct required Cargo pairs, 41 lack a supplier SHA-256, including seven of 136 base or analytics pairs. The 29 excluded rows represent 27 other pairs. | Verify actual inclusion and check advisories by ecosystem, version and parent. The Rust crate `idna` 1.1.0 and Python distribution `idna` 3.22 share only a name. |
| Supplier tools | Of 16 PyPI tool pairs in the incomplete platformdirs declaration, packaging 26.4 and pluggy 1.7.0 match application entries. Setuptools 84.2.1 matches only the build entry. The other 13 lack exact matches, including pathspec 1.1.1 versus 0.12.1 in the lock. The seventeenth tool is CPython 3.15.2. | Check supplier build inputs separately. Coincident versions do not establish which tools ran. Retain the [vendored helper gaps](../../../specs/001-portfolio-operations/security/stage-5-halo.md). |
| [Embedded Go inventory](../7b20d84/terraform-modules.tsv) | Of 345 rows, 331 contain an h1 value with a 32-byte decoded digest. Terraform and the provider share 75 of those module names but use different versions for 38. Retain all 294 distinct module, version and digest combinations. | Reconcile 14 missing digests separately. Eleven Terraform development or local rows lack versions. The other three are both Go standard libraries and the modified provider main. Resolve [provider provenance](../../toolchain-checks.md) before relying on an advisory match. |

In each checked Linux environment use the isolated interpreter with `-I -B` to read `ssl.OPENSSL_VERSION` and `backend.openssl_version_text()` after `from cryptography.hazmat.backends.openssl.backend import backend`. The first path check assumed a separate file for `_ssl`. Its module spec identified a built-in, so the retest measured the interpreter itself. Its SHA-256 was `fa67443527ed9647f760d807e2a38f26340757123e643c4639cf273ed15d5ea7`. The loaded `_rust.abi3.so` matched its RECORD in three installations and two expanded caches at 14,884,664 bytes and SHA-256 `a4293d463889c7d16c69908e36d32a3ee2c983cfe76eb24ff207bdf9a1a3d424`. Neither file listed a direct libssl or libcrypto dependency in `readelf -d`. These local observations cannot authenticate upstream sources or the eventual runtime.

The release maintainer owns the component inventory. The independent verifier must establish protected source and material pins, current advisory evidence and applicability for the exact candidate. The [pilot recovery supplement](../../infrastructure-review/README.md#pilot-access-and-recovery-supplement) addresses separate storage checks. The signed-off disposition and release decision remain outstanding.

## Component origins and remaining gaps

**22 December 2026 · T045 developer follow-up on a55de2c.** The [reader at 31063bf](https://github.com/vjsequi/renewable-energy-intelligence/blob/31063bf48f69cd1d2a988fcc337673eeeef4fc7e/ci/supplier_inventory.py) runs outside the held build. Its [path report](../../../ci/README.md#trace-cargo-components-without-individual-hashes) identifies which projects to review. Supplier declarations cover all targets and do not establish which dependencies were linked.

| Parent | Declared origin | Evidence outstanding |
| --- | --- | --- |
| cryptography 51.0.1 | The Cargo root `cryptography-rust@0.51.1` directly references seven required workspace libraries. Their versions are all 0.51.1. | Obtain the source revision and build inputs for this wheel, including its separate OpenSSL declaration. |
| Ruff 0.17.8 | The `ruff@0.17.8` graph has 18 direct required workspace dependencies, 15 at distance two and one at distance three. The latter is `ruff_index@0.0.25` via `ruff_linter` and `ruff_python_semantic`. The excluded `ruff_unicode_names2_generator` is a separate row. | Check toolchain impact separately from the runtime. The supplier repository URL gives no authenticated build revision. |
| pydantic-core and rpds-py | All 101 and 17 dependency rows respectively have registry digests. | Check advisories and actual inclusion. Each graph root is counted separately from its dependencies. |

**Parent bytes.** The build lead checked cryptography and Ruff against the [cache measurements](../../dbt-ownership.md#reconcile-the-inputs-before-installation) and frozen lock. The two cache expansions each matched 120 and eight hashed RECORD entries respectively. Four installations each matched 122 and ten after allowing for INSTALLER and REQUESTED and locating the unchanged Ruff executable under `bin`. This gives 784 comparisons including all three supplier documents across those six copies. The cache metadata agreed on wheel URL and digest. No intact matching wheel was found in those locations. Neither installation metadata nor a parent checksum fills in a missing source digest.

**Build tools.** The incomplete platformdirs declaration lists 737 file hashes for 16 Python tools. For packaging 26.4 and pluggy 1.7.0 all 28 and 18 claims matched both expanded caches, omitting only each outer RECORD. All 323 setuptools 84.2.1 claims matched the retained wheel. The remaining 368 claims span 13 other tool versions. CPython 3.15.2 has no file list. For comparison, sort the UTF-8 lines of tool name, version, file name and lowercase SHA-256, with tabs and final LF. The 737 lines hash to `939e4629e3a7cd4591d8eb34acab1d908c7f41880eac59b049decdea5ea29b74`. File agreement cannot prove a tool ran.

**Go components.** The platform worker and delivery lead repeated the [archive and build metadata checks](../../toolchain-checks.md#terraform-and-google-provider) without running either binary. All 345 rows matched. The [Terraform main](../7b20d84/terraform-modules.tsv#L122) and [ten local replacements](../7b20d84/terraform-modules.tsv#L128-L137) report `(devel)`. The zero pseudo-version precedes each replacement and gives no release identity. The other missing digests belong to the Go standard libraries at lines 261 and 346 and the [modified provider main](../7b20d84/terraform-modules.tsv#L305). Both retained archive signatures verified against the saved key. Independent key trust, provider modifications and the 14 individual digests remain unresolved.

The release maintainer owns source evidence and the independent verifier owns applicability and current advisory checks. Retain the [regression results](../../validation.md#component-origin-regression) and the T045 hold.

## Advisory inventory by parent

**22 December 2026 · T045 developer evidence · HOLD.** The [offline inventory](../../../ci/README.md#prepare-the-offline-advisory-inventory) for a55de2c contains 977 uses of 900 distinct ecosystem, name and version combinations, including unresolved versions. This counts declarations and build inputs. It cannot establish installation, code inclusion or a vulnerability count.

| Source | Uses | Evidence available |
| --- | ---: | --- |
| PyPI | 136 | The [21 December snapshot](../7b20d84/advisories.json) lists zero advisories for the 119 locked requirements and the separate setuptools build helper. The 16 tools in the platformdirs declaration have no direct observation. |
| Cargo | 484 | 447 required, 29 excluded, four project roots and four inventory generators. Retain all scopes for target review. The two Rust uses of idna 1.1.0 have no observation from the Python idna 3.22 check. |
| Go | 345 | The [two Terraform binaries](../7b20d84/terraform-modules.tsv) retain 11 unknown versions, 14 missing digests and the modified provider version. |
| Other | 12 | Four builder tools and five inputs in the [manifest](manifest.json), CPython in the platformdirs declaration and OpenSSL 3.5.8 for the builder interpreter and 4.1.1 for cryptography. |

Of the 857 uses without a directly attributed observation, packaging 26.4, pluggy 1.7.0 and setuptools 84.2.1 in platformdirs match an observed name and version. They describe the supplier's tools. Copying the observation would hide which inputs were actually checked. No live lookup ran. The release maintainer needs to establish source identity and inclusion. The independent verifier needs current evidence for all applicable inputs, including the 120 with dated results. See the [retest](../../validation.md#advisory-inventory-regression).

## Go dependencies in the scanning tools

The delivery lead compared three local archives with their retained checksum lists, then compared the archived executables with the installed files and the five-input manifest. All three matched. These local checks leave publisher trust open. The following dependency rows fall outside the 977 uses above. They include 245 distinct module and version pairs. Of those, 168 are absent from the two Terraform inventories. Keep the parent even where versions coincide.

| Tool | Go version | Dependency rows | Module identity |
| --- | --- | ---: | --- |
| TFLint 0.66.0 | go1.26.10 | 160 | Main module v0.66.0 reports an unmodified tree. |
| Google ruleset 0.41.0 | go1.27.3 | 55 | Main module v0.41.0+dirty reports `vcs.modified=true` at `b24ee93b2561e481f97ff1d9764c33fff057510f`. Obtain the build changes before relying on the tag. |
| Gitleaks 8.28.0 | go1.24.1 | 65 | Entry point `command-line-arguments` has no main module record. The dependency `github.com/zricethezav/gitleaks/v8` reports `(devel)` without a checksum. The archive label alone cannot resolve that version. |

For reproduction, read the ELF `.go.buildinfo` section without executing the tool. Decode its two length-prefixed strings and remove the 16-byte framing at both ends of the second string. Hash the unmodified metadata from `path` through the final LF. In table order the SHA-256 values are `90b41b5402013e46f561131ca40b89f88548e78346e1a60f978cc3f66058d4c4`, `649f840585f5a094455247113965cf57a1cd50e1a672775bf3195e467a0feaa9` and `ff907fd97cd43cc14bb5fc09e08b5ade0d97e3080592c9998bf25366f2655d01`. Count only `dep` rows. All but the Gitleaks development entry carry an `h1` checksum. No replacements were declared.

The first archive comparison assumed one framed block and stopped. Each archive member contains two identical copies. Only one follows the compiler string. Both matched the corresponding ELF section. The build lead should bind the 280 rows, main modules and Go versions to their respective binaries in a separate reproducible report. The security reviewer retains the provenance and advisory decisions.

## Scanner and Terraform comparison

**22 December 2026 · T045 · [81c9929](https://github.com/vjsequi/renewable-energy-intelligence/commit/81c992981b0945817ef6d5b58d44fd6557891836).** The build worker extracted the Go section from each retained archive member using the ELF section table. The [offline reader](../../../ci/README.md#check-the-dependencies-of-the-scanning-tools) located the inline Go header in each pinned file. Both methods agreed on all 280 dependency rows. Sort arrays of manifest input label, module name, verbatim version and `h1` checksum or null. Serialize the array of rows as compact JSON with one final LF. Its SHA-256 is `3da79e5e234a4d53c5db31735791401c559dd9016dc149ee56600b28e769cc1c`.

The delivery lead compared these rows with the [345 embedded Terraform rows](../7b20d84/terraform-modules.tsv). Match the two binary labels to `terraform-1.17.3` and `terraform-provider-google-8.12.0` explicitly. The first join failed because the latter file name ends in `_v8.12.0_x5`. Preserve `UNKNOWN` and convert `NOT_EMBEDDED` to null.

| Included rows | Rows | Module and version pairs | Pairs repeated across binaries | Rows missing checksums |
| --- | ---: | ---: | ---: | ---: |
| Three scanners, dependencies only | 280 | 245 | 33 | 1 |
| Plus both Terraform inventories | 625 | 476 | 89 | 15 |
| Plus two scanner main modules and three Go standard library versions | 630 | 480 | 90 | 20 |

All 89 repeated pairs in the middle row have equal checksums. The last row adds a shared standard library version, `go1.26.10`, with no checksum in either TFLint or the provider. Across the five binaries 87 module names have multiple versions. An equal checksum identifies the same declared input across parents. It cannot establish whether an advisory applies. The release maintainer owns source evidence for the [modified and development builds](#go-dependencies-in-the-scanning-tools). Independent verification remains open.

## Reconciliation of the thirteen redacted locations

The delivery lead matched the [retained locations](secrets.json) in the frozen export and the 115-commit history including merge diffs. For each location the file matched byte for byte in the reported historical commit, the a55de2c tree and its tar. All 13 checks rejected a one-character substitution in the referenced field. No scanner rule changed.

| Historical commit | Metadata and cross-check |
| --- | --- |
| [3c185a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/3c185a920873b1d203d08df3018f22a26e420e86) | Ten [module checksums](../7b20d84/README.md#separate-check-of-the-evidence-files) matched the embedded module, version and binary above. [Manifest line 44](../7b20d84/manifest.json#L44) matched the digest of the complete [earlier report](../7b20d84/secrets.json). |
| [3c185a9](https://github.com/vjsequi/renewable-energy-intelligence/commit/3c185a920873b1d203d08df3018f22a26e420e86) | [Line 35](../7b20d84/manifest.json#L35) matched the signing subkey in both retained `VALIDSIG` records. The first comparison used the primary fingerprint and failed. Both signatures identify the same subkey and its separate primary key in the [saved key record](../../toolchain-checks.md#terraform-and-google-provider). Publisher trust remains open. |
| [55697b0](https://github.com/vjsequi/renewable-energy-intelligence/commit/55697b0b1027411d7c3dd1ceabce75f7353c7785) | [Manifest line 40](../ab4b5a2/manifest.json#L40) matched the SHA-256 of the [redacted report](../ab4b5a2/secrets.json) in that commit. |

The later [evidence edit](#check-the-later-evidence-edit-separately) remains outside these 13. The security reviewer retains all dispositions. This review used the existing redacted scans and did not rescan unrelated history.
