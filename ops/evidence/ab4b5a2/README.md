# Integrated source evidence for T045

**22 December 2026 · HOLD · [ab4b5a2](https://github.com/vjsequi/renewable-energy-intelligence/commit/ab4b5a2bcf64a5410db54641eb6cb2fea7193e61)**. The project owner approved integrating six named workstream revisions into `codex/001-portfolio-lld`. The delivery lead measured the resulting source before adding this record. The commit is unsigned. GitHub returned no commit statuses or push workflow runs at inspection. Branch protection was not reverified. There is no authenticated builder, independent release decision or packaged deployment target.

## What matched

Two Git 2.56.1 exports from separate worktrees sharing one Git object store matched byte for byte. The tree was `ff58bb91792b358ef250761b244006480ff2a1c7`. The 161-file source archive had SHA-256 `ae2afbd532303d82e9d68482b00e9f9a21e5afff5d548ea62c13ae236637d415`. The extracted scan tree matched all archive entries and bytes at comparison. The archive includes earlier evidence under `ops`. It excludes tests, `ci` and subsequent documentation. The full checkout supplied the [regression run](../../validation.md#integrated-source-regression).

The [manifest](manifest.json) had SHA-256 `1c230b95a608bc7aa3ee1872b8159bb55586c6b3e082f5a84b76625dcbc14bfd`. This developer value supports reproduction. A verifier must obtain an authenticated pin separately. The offline checker matched this packet, rejected the new archive against the old manifest, and the release comparator denied the developer record without an authorized reviewer.

The [fixed-order procedure](../../toolchain-checks.md#reproduce-both-full-installations) used two offline caches, separate installations at the same path and Python 3.12.14. Both passed `uv pip check` for 118 installed packages. The [tree comparison](../../../ci/installed.py) matched 13,618 files, 1,690 directories and four symlinks. The path-dependent digest was `f80ed6f6e489e070f640a20fcaa661005ae8ce98f7c2cf0fec14ebb722ce1cf2`. The comparator does not authenticate package RECORD hashes. The three disputed claims over two dbt paths [remain open](../../toolchain-checks.md#reproduce-the-installation-order-difference).

## Checks and unresolved findings

| Scope | Developer result | Remaining work |
| --- | --- | --- |
| Python dependencies | Frozen offline CycloneDX 1.5 export matched the [inventory](../7b20d84/python.cdx.json) after removing the serial number and timestamp. All 119 locked packages and 534 distribution URLs and hashes matched. | [Advisory data](../7b20d84/advisories.json) dates from 21 December 2026. No new advisory query ran. Refresh through an authorized process before reliance. |
| [Archive and history](secrets.json) | Gitleaks 8.28.0 exited 1 on each run. Both sets of 12 generic-api-key alerts point to the same prior public fingerprint and digest metadata. History covered 84 commits including merge diffs. The report retains locations only. | Review the [original classification](../7b20d84/README.md#separate-check-of-the-evidence-files) independently. No exclusion or waiver was added. |
| [Source](source.json) | Bandit checked all 65 Python files and 8,095 lines with no skips or errors. Four medium and seven low findings. Ruff S flagged eight overlapping locations. Both tools exited 1. ESLint checked seven dashboard modules with zero errors and 98 warnings. | The earlier [finding analysis](../7b20d84/README.md#findings-and-recommended-actions) still applies. The launcher subprocess moved from line 12 to [line 28](https://github.com/vjsequi/renewable-energy-intelligence/blob/ab4b5a2bcf64a5410db54641eb6cb2fea7193e61/analytics/offline.py#L28). Verify effective process confinement separately. |
| CI helpers outside the archive | A separate scan of two Python files identified low Bandit B404 and B603 at [replay.py lines 10](https://github.com/vjsequi/renewable-energy-intelligence/blob/ab4b5a2bcf64a5410db54641eb6cb2fea7193e61/ci/replay.py#L10) and [70](https://github.com/vjsequi/renewable-energy-intelligence/blob/ab4b5a2bcf64a5410db54641eb6cb2fea7193e61/ci/replay.py#L70). Ruff S603 also flagged line 70. Both tools exited 1. | The helper runs a pinned executable with an argument list and restricted environment. Independently validate the tool origin and host. Its default replay targets the historical source. |
| Terraform | Binary hashes for Terraform, the Google provider, TFLint and its plugin matched the prior developer pins. The [embedded module inventory](../7b20d84/terraform-modules.tsv) was reused. The offline mirror reported an unauthenticated provider. | Confirm publisher identity, modified source and unresolved module versions independently. The offline comparison cannot authenticate the mirror. |
| [Checkov](../7b20d84/terraform.json) | Exit 1. The repeated scan matched every prior result across 25 resources, eight passed checks and six failures with zero skips or parse errors. | Four customer-managed key findings require a decision against the pilot's Google-managed encryption design. Access logging and object versioning require audit, recovery and retention evidence. The platform and security owners must record dispositions and retests. |

Two incomplete Terraform test copies failed because the first omitted the delivery and identity files in `ops` and the second still lacked `config/sites.yaml`. A complete extraction restored the inputs without a code change. Recursive format, backend-disabled initialization with the read-only lock and local mirror, unchanged lock comparison, validation, TFLint and all eight mocked plans passed. No live provider call, infrastructure change or deployed control verification was performed.

## Separate check of this record

Gitleaks with full redaction returned one generic-api-key alert on the staged documentation at [manifest.json](manifest.json) line 40. Recomputing the SHA-256 of [secrets.json](secrets.json) matched that field exactly. This is report metadata added after the measured revision. Keep it separate from the 12 candidate locations and retain it for independent review.

## Recheck without a network

Use a checkout containing this record and the measured Git object. The manifest covers six reports. Four unchanged files come from the earlier packet in the measured revision to avoid duplicating inventories. The two fresh reports and the manifest are stored here. Supply the expected manifest SHA-256 separately. No upload or deployment is involved.

~~~bash
set -euo pipefail
umask 077
revision=ab4b5a2bcf64a5410db54641eb6cb2fea7193e61
packet=$(mktemp -d)
cp ops/evidence/ab4b5a2/{manifest,secrets,source}.json "$packet/"
for report in advisories.json python.cdx.json terraform.json terraform-modules.tsv
do
  git show "$revision:ops/evidence/7b20d84/$report" > "$packet/$report"
done
git archive --format=tar "$revision" analytics clients collectors config ops services \
  simulator terraform pyproject.toml uv.lock |
  python -I ops/evidence/recheck.py "$packet/manifest.json" "$EXPECTED_SHA256"
~~~

Repeat scans in an isolated offline environment on a fresh extraction. Use the [prior scan settings](../7b20d84/README.md#reproduction-and-retained-failures) for static tools only. Use Gitleaks `git --log-opts="--full-history -m $revision" --redact=100` on the repository and `dir --redact=100` on the extraction. Disable caches in the tree. Scan `ci` separately at the same revision. Keep raw reports private. The [37-case index](../../../specs/001-portfolio-operations/security/stage-5-integrated.md) and [verification record](../../release.md#independent-verification-record-for-t045) identify required follow-up. Any changed release input requires fresh evidence.
