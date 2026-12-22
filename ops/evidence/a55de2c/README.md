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
    config ops services simulator terraform pyproject.toml uv.lock |
    python -I -B ops/evidence/recheck.py "$packet/manifest.json" "${manifest_sha:?}"
python -I -B ci/candidate.py "$revision" --pinned > "$packet/build.json"
test "$(sha256sum < "$packet/build.json" | cut -d' ' -f1)" = "${build_sha:?}"
test -z "$(git status --porcelain)"
echo "Local match only. Release remains on hold."
~~~

## Check the later evidence edit separately

The staged secret scan flagged [line 40 of this manifest](manifest.json#L40). The delivery lead reproduced the value by hashing the complete [redacted report](secrets.json). This is a report digest. Keep the alert for independent confirmation. It belongs to the evidence edit, outside the candidate's 13 locations.
