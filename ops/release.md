# Candidate verification

Run `python -m ops.verify_release` from the repository root for the exact locked package inventory. No CI actions or base images are used by the local exercise. Build a candidate in isolation from reviewed source and the pinned lock. Record hashes for the artifact, inventory and lock, source SHA, builder, target and signed or independently authenticated evidence for all required scans. Never use a candidate's own assertions as the trusted pin or reviewer list.

An independent release authority must validate the evidence, its binding to this candidate and the reviewed target before using the comparison in `verify_release.verify`. It cannot grant permission or deploy. A failed, absent or unverifiable report blocks promotion. Quarantine affected digests on subsequent advisories. Record the original findings, affected inventory, reviewed replacement or prior known-good digest, independent retest and separate human decision. Verify current grants and holds again on restoration.

## Comparing reports offline

For each verification, including recovery, pass `reports=` to `verify` or `Candidate.verify`. Supply a dictionary of nonblank bytes keyed by `source`, `dependency`, `secrets`, `infrastructure` and `provenance`. Use the exact reviewed bytes. Reformatting a report changes its digest. The trusted candidate pin and the authenticated review must each contain a `report_digests` map with these five SHA-256 values in lowercase hexadecimal. The review's `checks` must cover exactly these keys, all marked `passed`. Supply eligible reviewer identities as a separate collection of complete strings. A single string is invalid.

The independent verifier must confirm each report's origin, scope, time, findings and relationship to the same candidate before authenticating the record. Digest comparison alone cannot establish any of those facts. Keep report contents in the restricted evidence store. Retrieve them afresh when rechecking a held candidate. A missing comparison input denies verification and leaves the hold in place. Each recovery decision records `missing_checks` using only fixed check names and flags an unavailable verification service separately. An empty list alone cannot indicate success. A present report can still fail. The [synthetic exercises](../tests/contract/test_release_reports.py) use placeholder bytes only. The historical developer manifests remain on hold and cannot substitute for reviews.

## Reviewing a held candidate

Use authenticated, canonical identities for the builder, every roster entry, the reviewer and any required owner decision. Provide printable, nonempty strings without surrounding whitespace. The [offline comparison](verify_release.py) checks exact values. The identity provider must resolve aliases before comparison. After compromise the owner must be distinct from both builder and reviewer.

Keep the earliest outstanding hold for the recovery clock. Record late holds immediately, including compromise, even if their timestamps precede other events. The comparator denies a review earlier than any recorded hold or verification attempt for that candidate. It marks the event `out_of_order` and excludes it from successful recovery timing. A new complete review at the latest recorded instant or later can pass. A late recovery still counts as a missed target. Check `outcome` separately from `within_hour`.

The [synthetic retest](validation.md#recovery-order-and-identity-regression) covers one in-memory candidate. Use an independently authenticated event history and clock for actual decisions. This helper cannot establish report freshness, survive a restart on its own or authorize resumption.

## Selected Stage 5 source

The [T045 developer packet](evidence/a55de2c/README.md) links [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e) to its held source archive, redacted checks and reproduction procedure. Use its exact revision and [separate verification record](#independent-verification-record-for-t045). The [retest](validation.md#journal-and-advisory-retest) blocks reuse of old reports for affected or unresolved advisories even if a clock value cannot be parsed. An untimed hold remains quarantined on that instance and timing is unknown. A malformed review time records a denial without advancing the event clock. Preserve authenticated incident state outside the process before operational use.

The [dependency comparison](evidence/a55de2c/README.md#dependency-coverage-at-the-frozen-revision) distinguishes the Python snapshot from native libraries and build inputs. Check both local OpenSSL versions independently. Keep the [two storage findings](infrastructure-review/README.md#outstanding-storage-evidence) open pending effective controls and recovery evidence. The pilot mock supplement is outside the frozen source.

The [developer source review](security-review/README.md#frozen-source-retest) explains the playback menu warning, links the pinned retest and records an unresolved sender wait. Keep the original scanner results available to the independent verifier.

## Earlier candidate reviews

The [advisory retest](validation.md#advisory-quarantine-regression) covers [b5791fe](https://github.com/vjsequi/renewable-energy-intelligence/commit/b5791fe5b1489d655c844719aeae4627bf9576c6). The [prior developer retest](validation.md#recovery-order-and-identity-regression) covers [f9e5ee7](https://github.com/vjsequi/renewable-energy-intelligence/commit/f9e5ee780e412fc09ae4734dae166d7d1f608360). The merged packet below remains tied to its own revision. A deployable build still needs separate qualification.

**22 December 2026 · T045 held.** The [merged source packet](evidence/ab4b5a2/README.md) binds [ab4b5a2](https://github.com/vjsequi/renewable-energy-intelligence/commit/ab4b5a2bcf64a5410db54641eb6cb2fea7193e61) to an exact 161-file export. Use its assembly and verification instructions. The historical pins in `ci/replay.py` and `ops/security-review/reconcile.py` apply to the older packet. The merged revision needs its own [independent verification record](#independent-verification-record-for-t045). No deployment artifact was published and no promotion was authorized.

### Candidate automation

**22 December 2026 · T045 · HOLD.** Use the [source build instructions](../ci/README.md#build-and-test-a-candidate) to repeat the [developer measurements](validation.md#candidate-automation-regression) for [fffec0e](https://github.com/vjsequi/renewable-energy-intelligence/commit/fffec0e9eb4872ad2f46016e628a084b82fa4037). [GitHub run 51085565320](https://github.com/vjsequi/renewable-energy-intelligence/actions/runs/51085565320) skipped the job. Keep raw findings and complete current reports for the independent verifier. The job cannot approve a release, authenticate its own host or grant a stage transition. A later source or evidence edit requires new measurements for that revision.

### Supplier inventory retest

Use the [six supplier documents](../ci/README.md#check-supplier-inventories-in-the-linux-wheels) from the Linux comparison at [3b5fa5e](https://github.com/vjsequi/renewable-energy-intelligence/commit/3b5fa5e57bddd9e99cda5c6885f81254c7a4062a) to scope further dependency review. The [retest](validation.md#supplier-inventory-regression) matches the supplier documents to their installed RECORD entries. Keep the underlying source, release artifact, tool inventory and current advisory evidence separately verified.

### Warehouse query retest

At [937b9ff](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a) the delivery lead repeated the [offline source comparison](validation.md#warehouse-column-regression) against the [prior measurement](validation.md#advisory-quarantine-regression). The original settings write and snapshot refresh bound values but relied on physical column order. The [release write](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/services/config/release.py) now binds named settings to named columns. The [snapshot and energy reads](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/services/read/pilot.py) use a fixed projection, check types before copying and select hourly grouping through a bound flag. No scanner rules were suppressed.

Bandit reported eight findings, down from eleven. Ruff S reported five, down from eight. The same three B608/S608 locations disappeared from each scan. Both scans still exited 1. The remaining locations, including the HTML template warning, matched the prior measurement. The [earlier inventory](security-review/README.md) describes those review areas. These are developer results. The application reviewer must verify all dispositions and repeat the checks against the actual build.

## Prior candidate review

The [supplemental offline checks](toolchain-checks.md) reconcile the signed provider list and the build-helper wheel. Two installations with identical Linux pins yielded different dbt initializer bytes. The [fixed-order procedure](toolchain-checks.md#reproduce-both-full-installations) reproduced the installed tree locally while preserving the conflicting file claims. The [separate launcher fix](toolchain-checks.md#offline-dbt-process-isolation) limits inherited settings. Keep the source digest separate from any installed artifact. No release decision follows from local consistency.

The [source archive at 7b20d84](evidence/7b20d84/README.md) has a [detached manifest](evidence/7b20d84/manifest.json), Python and Terraform inventories and sanitized scan reports. The earlier measurements below remain historical. Use the independent digest procedure in the packet to verify the exact archive. Checkov retained six failed controls. GitHub reported unprotected branches and an unsigned commit. Build authentication, independent review and the final authority decision are missing. The hold remains in force. The packet does not contain a release approval.

## Developer measurements on 21 December 2026

**Hold for T045.** [Source 9c0a586](https://github.com/vjsequi/renewable-energy-intelligence/commit/9c0a58652103130f167acd0f24d66c28fa30cb01) was measured in the local Linux development environment using Git 2.56.1. The source archive includes the runtime project and Terraform. It excludes tests, examples and the subsequent evaluation notes. It is an unsigned reproducibility input. There is no authenticated release builder, signed deployable image or deployment target. The only environment exercised was the isolated test fixture.

```bash
revision=9c0a58652103130f167acd0f24d66c28fa30cb01
git archive --format=tar "$revision" analytics clients collectors config ops services simulator terraform pyproject.toml uv.lock | sha256sum
git show "$revision:uv.lock" | sha256sum
git show "$revision:terraform/.terraform.lock.hcl" | sha256sum
# From a checkout of this revision
python -m ops.verify_release | sha256sum
uv lock --check --offline
uv pip check --offline
```

| Input | SHA-256 |
| --- | --- |
| Source tar | `5ddd8679d542e946ea110f6497324d5ce9b875391acdd62a714443429d16e78f` |
| Python lock | `10e4ef45e44e493b0be3a591e2be59a1211141d0c1a77485a182ddd2e4858d1b` |
| Terraform lock | `eed49f8986ec77bed909ea4f64304bb38e66168f62d259d316699d2dfc852390` |
| Sorted locked Python inventory, LF endings | `911419f687b52c156f32dbc331c44e3ccc0ffb40761dbe4408629821735fa5d3` |

The inventory check examined registry, file origin and hash format for 119 external Python packages. Offline installation compatibility passed for 118 packages. The only difference was the platform-specific `tzdata==2026.6` pin for Windows or Emscripten. Both lists matched the earlier six-month simulation environment. The lock check does not attest installed bytes or establish advisory status.

### Failures and retest

- In the starting revision `52735b37c0f2664c18dd86f28244e0b18a15d8e6`, the standalone comparator accepted two matching false inventory claims. [Regression](../tests/contract/test_provenance.py) reproduced that failure. It now recomputes the lock inventory and requires nonempty builder and target identities matching the trusted pin, an eligible independent reviewer and all five passed checks. A substituted inventory, changed target, malformed checks and absent records were denied. The trusted authority still has to authenticate all inputs.
- The initial optional Ruff security rules reported 11 items. Three dbt launches selected an executable through the shell environment's search path. The [shared launcher](../analytics/offline.py) now uses the running Python interpreter in isolated mode, a fixed entry point and explicit offline target. The module invocation tried during development issued a double-import warning, so the final launcher uses dbt's CLI entry point directly. [Regression](../tests/contract/test_offline_build.py) verifies the command and environment against changed defaults.
- The repeat `ruff check analytics clients collectors ops services simulator --select S` retained **eight findings**. Four S608 matches involve a [page template](../clients/dashboard/day.py), bound placeholders in [release writes](../services/config/release.py) and [fixture reads and inserts](../services/read/pilot.py) with a fixed choice of grouping expression. Three S311 results refer to deterministic synthetic output in [gateways](../simulator/gateways.py) and the [outlook](../simulator/outlook.py). The S603 match starts a [fixed local sender](../simulator/site_replay.py) using the running interpreter and an empty child environment. The developer found no user-supplied executable, SQL text or security-sensitive random choice at these sites. Independent disposition remains open. No rule was suppressed.
- A limited local pattern check across 386 tracked paths found no private key headers or matching GitHub or AWS token patterns. This did not examine full history, arbitrary credentials or the eventual build environment. Terraform formatting, validation, eight mock plans and TFLint passed. Full dependency advisory, secret, application and infrastructure scans and authenticated provenance remain outstanding.

Before considering promotion the release maintainer must supply an immutable build, its exact resolved inventory, independently verified builder and destination, full scan reports, dispositions and independent retests. Compare each against the trusted pin. Rebuild and remeasure on any change. An empty evidence record was denied for the measured archive. No review or human authorization was issued by this exercise.

## Independent verification record for T045

**21 December 2026 · Formal verification pending · Hold.** The delivery manager proposes this offline route for the isolated pilot. The [build contract](../specs/001-portfolio-operations/contracts/operations.md#build-and-release-evidence) requires protected review. The branch settings observed for the [developer packet](evidence/7b20d84/README.md) do not provide that protection. A protected, independently retained review of an exact input is a possible alternative. Its adequacy still requires independent confirmation. A branch name, branch ownership or a second local agent cannot establish that control.

Use a separate authenticated record for each candidate. Keep sensitive details and signatures in a restricted evidence store. Return only protected references, verified identities or roles, times in UTC, immutable digests, results and unresolved decisions to the project. All rows below are pending.

| Responsible role | What to verify and record | When to hold |
| --- | --- | --- |
| Source reviewer independent of the author | Review the full source ID and tree, path selection, locks, Terraform, build recipe and workflow at their own revisions. Retain a protected record outside mutable candidate refs. Check the build input against that record. | Review can be rewritten or bypassed, an input is omitted or altered, or the actor cannot be authenticated. |
| Isolated builder and release maintainer | Identify the actual worker and tool origins. Record build time, target, resolved inventory, artifact type and digest. Demonstrate denial of pilot secrets, release rights and access to the reviewer’s evidence. | Build isolation, identity, dependency integrity or effective rights cannot be established. |
| Independent evidence verifier | Rebuild from the approved input in a clean environment. Authenticate the builder and compare the artifact, inventory and complete current source, dependency, secret and infrastructure reports. Record scanner versions, scope, advisory timestamp, exits, original findings, dispositions, fixes and independent retests per [risk](../specs/001-portfolio-operations/security/risk-register.md). | Results are missing, stale for the decision, disputed, changed or still blocking. A locally matching checksum does not authenticate the evidence. |
| Separate release authority | Independently obtain the intended target and digest. Check all bindings and decisions against trusted inputs. Keep the verification result distinct from any future authorization to release. | A different artifact, target or reviewer is substituted, an active hold exists, or independent verification is absent. |

The historical measurement covers a **source tar for isolated-test**. It cannot cover a later branch, executable image or pilot environment. Keep the original result and reopen all affected checks whenever a reviewed input changes. Do not send secrets, authorize a deployment or grant privileges as part of this exercise.

### Advisory exercise and retest

When an advisory arrives, call `candidate.check_advisory(name, version, at)` for each candidate and each affected Python version. Use independently resolved versions. The [offline exercise](validation.md#advisory-quarantine-regression) covers the pilot's numeric releases and `.postN` versions. It normalizes Python package names and treats trailing zero release components as equivalent. It does not fetch advisories or resolve version ranges.

The check compares the artifact to the pinned digest and derives both the lock hash and inventory from one read of the lockfile. Retain the finding reference in the protected incident record. The local event contains the pinned digest and a fixed reason. Keep the full advisory and raw reports out of logs.

| Result | Action |
| --- | --- |
| `affected` | Quarantine the pinned candidate. Verify a reviewed fix or recheck a separate known-good rollback. |
| `unknown` | Retain the hold. Resolve missing or inconsistent inputs, invalid names or unsupported versions and obtain an independent retest. |
| `no_match` | Continue checking other advisories. This result clears no holds and grants no approval. |

An affected or uncertain result blocks reuse of this candidate's old reports, even after files are restored. A subsequent review needs fresh authenticated evidence. Keep the original finding and decision history. The standalone `verify` function has no incident history. The release authority must check persistent holds before any resumption, including after a restart. A generic timed hold alone does not perform the advisory check.

The [earlier recovery drill](../tests/integration/test_recovery.py) reused the same synthetic candidate after review. The [additional drill](../tests/contract/test_release_rehearsal.py) identifies two distinct digests sharing one disputed dependency, preserves both holds and rechecks a third, unaffected digest. It refuses the wrong review, a missing owner and stale grants. Its 23-minute interval is synthetic. The fallback uses its earlier fixture review. A real incident still requires independent verification of the known-good digest, current permissions, source rights, holds, settings, recoverability and the owner’s decision after compromise. The offline comparator cannot establish the freshness or authenticity of an approval.

### Separate technical rebuild of the historical candidate

On 21 December 2026 a verification worker with no implementation role used a fresh detached checkout at [8ea5bc8](https://github.com/vjsequi/renewable-energy-intelligence/commit/8ea5bc8e2938db97d73685bd62ddc0335a40f987), a private temporary home, Git 2.56.1, isolated CPython 3.12.14 and offline uv 0.13.9. The worker independently serialized the source tar in Python from the Git tree and blobs. It matched the Git export byte for byte. The verification used no output from the build worker as an input.

| Check | Observed result |
| --- | --- |
| [Candidate](https://github.com/vjsequi/renewable-energy-intelligence/commit/7b20d847eb271fa5419cb16ff5509d2c4a37ee89) | Tree `95fb434904285c132e0c9be13eef491c97266bac`. The 921,600-byte source tar matched 140 files, 27 directories, modes, timestamps and the source identifier. SHA-256 `302fc8b9bee9bdd6a2ba42b847b00d80aeb83c50ce31ee801242fec20e976c9c`. |
| [Packet](https://github.com/vjsequi/renewable-energy-intelligence/blob/3c185a920873b1d203d08df3018f22a26e420e86/ops/evidence/7b20d84/manifest.json) | Manifest SHA-256 `0e1dd65fed1aac3c3578e02d83dfc8dd1ffc183fef7cc7b72f56656916579aa0`. Both locks and all six report hashes matched. |
| Dependency graph | 11 direct and 108 transitive Python dependencies, 271 edges and 534 distribution URLs and hashes. The normalized offline CycloneDX export matched SHA-256 `1cb32e3a2279cfe4d9fbdc49095ff6f9ed885d723b76133d9ab7bfcfed1c4f1d`. |

**Failed reproduction and resolution.** Sorting the rendered pin lines produced `12251a85b70aa4d29b80bd0116d19f391a9d1a7bceea10a486f73a0ba21818e6`. At row 30 this puts `google-auth-oauthlib` before `google-auth`. Follow [inventory_digest](verify_release.py) exactly. Exclude the virtual project, sort the 119 pairs by package name and version first, then write each as UTF-8 `name==version` with a final LF on every line. This reproduced `911419f687b52c156f32dbc331c44e3ccc0ffb40761dbe4408629821735fa5d3`. The delivery lead repeated both orderings and obtained both digests. No dependency or approved pin changed.

**Infrastructure inventory limits.** The [embedded module list](evidence/7b20d84/terraform-modules.tsv) covers 260 Terraform and 85 provider entries. Fourteen lack embedded digests. These comprise 11 Terraform entries with unknown versions, two Go standard libraries and the provider entry on line 305 whose embedded version ends in `+dirty`. This label alone cannot establish that the distributed binary was changed. Preserve the earlier [developer signature and package checks](evidence/7b20d84/README.md#reproduction-and-retained-failures). The release maintainer must separately reconcile the upstream build and its composition, repeat origin checks and retain a dated advisory assessment. The [Python advisory result](evidence/7b20d84/advisories.json) supplies only a date and covers no Terraform components.

The worker and developer shared a platform and Git object store. The cross-check supports reproducibility only. Identity, external trust anchors, source review, actual builder permissions, installed bytes, current scan dispositions and separate release verification remain outstanding. The release hold continues.
