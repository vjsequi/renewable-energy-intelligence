# Replaying the Stage 5 security cases

**22 December 2026 · Developer evidence for [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e) · HOLD.** The [map](stage-5-handoff.tsv) references the selected implementation. Use the [candidate packet](../../../ops/evidence/a55de2c/README.md) with the [security case index](../../../ops/validation.md#security-case-index). The delivery lead ran both sets separately on the same machine as the full suite. Independent assessment and risk decisions remain pending.

| Selection | What it covers | Functions | Distinct passes | JUnit time |
| --- | --- | ---: | ---: | ---: |
| `release` | ST-10A through ST-10D for T045 | 56 | 169 | 112.677 s |
| `all` | All 37 cases plus T039 evidence checks | 123 | 265 | 196.701 s |

Every release instance appears in the larger selection. All 265 identifiers matched the [492-test regression](../../../ops/validation.md#journal-and-advisory-retest) with no skips, errors or failures. This includes 245 distinct instances across the 37 security cases and 20 evidence-handling checks. Shared functions appear in multiple cases. Run each function once.

## Protected build regression

**27 December 2026 · T039 developer retest.** The original 265 test IDs
matched on [the PR 9 merge](https://github.com/vjsequi/renewable-energy-intelligence/commit/d0ec5c49a293c3bcd0ff15b0ffd96f666cdd792b).
All 473 files matched the complete checkout before and after the isolated
run. The full Git export had SHA-256
`371f77c2c969f13d88686d7cb8dd08f0a8272d25fdd235e640e146e7589e8c08`.
The smaller source tar used by the build has a [separate digest](security-test-plan.md#st-10b--protected-build-evidence).

For [554a9d0](https://github.com/vjsequi/renewable-energy-intelligence/commit/554a9d02ad4d1740d2d4c3f9775c8e9bce84f917), tree `dc226e41e3d2c7410b86c9302be0dd37c5f5685d`,
the combined run passed all 519 build and security review tests plus the
same handoff selection. There were 115 shared IDs and 669 distinct passes.
No cases failed, skipped or errored. The sorted ID digest was
`acaa013972905e8869c3e66d8a35324a68d040a2d434aa817c21225c1c84b460`
using the encoding below. To reproduce, keep the full handoff selection
and run the two review directories once, omitting selectors from those
directories in the argument file.

~~~bash
awk -F '\t' '$1 ~ /^(ST-|T039$)/ && $2 !~ /^tests\/(build_review|security_review)\// {print $2}' "$map" |
  LC_ALL=C sort -u > "$scratch/other.txt"
python3 -I -B -m pytest -p no:cacheprovider -o tmp_path_retention_policy=failed \
  -q -rs --junitxml="$scratch/combined.xml" tests/build_review tests/security_review @"$scratch/other.txt"
~~~

The historical case map, original findings and candidate selection stay
unchanged. This is a regression comparison for development. Independent
assurance, QA and owner decisions remain open.

## What changed since integration

The [previous handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/b478206f951de7fb5343d09a43e9f941849a9cb4/specs/001-portfolio-operations/security/stage-5-handoff.md) and [map](https://github.com/vjsequi/renewable-energy-intelligence/blob/b478206f951de7fb5343d09a43e9f941849a9cb4/specs/001-portfolio-operations/security/stage-5-handoff.tsv) retain 241 results at `fffec0e`. This revision adds 14 journal and 10 advisory or review-clock checks. The case list stays fixed. Compare within a revision.

| Focus | Instances in this case | What the reviewer should check |
| --- | ---: | --- |
| ST-04A | 2 | Check the reviewed rule version and counts after [reordering columns](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/tests/integration/test_storage_contract.py#L15). |
| ST-06A | 4 | Compare site revisions and distinguish the two Madrid hours during the autumn clock change. |
| ST-06C | 3 | Block an incompatible power type until refresh succeeds with the expected schema. |
| ST-06D | 5 | Delivery gaps and unsettled intake cannot prove silence. Verify actual queue lag separately. |
| ST-09B | 15 | Check [restore denials](../../../tests/contract/test_evidence_denial.py) against the unchanged originals, configured release and expiry. |
| ST-10A | 11 | Check [supplier scopes](../../../ci/README.md#check-supplier-inventories-in-the-linux-wheels), installed ownership, isolated dbt execution and replay. The [file conflicts](../../../ops/dbt-ownership.md#finding) remain open. |
| ST-10B | 60 | Reject changed inputs and self-review. Verify effective access and canonical identities independently. |
| ST-10C | 72 | Check supplier document changes, incomplete records, missing reports and service outages. Authenticate reports and resolve [outstanding findings](../../../DELIVERY.md#release-evidence-and-blockers). |
| ST-10D | 36 | Exercise [advisory and clock failures](../../../tests/contract/test_release_rehearsal.py). Missing hold time must quarantine the old record. A denied review must preserve the recovery clock. |
| T039 | 20 | Reconcile the evidence files, findings and control references. These checks assess the handoff, without adding security cases. |

The first mapping attempt counted 41 rows because a later evidence table repeats four ST-10 IDs. Use the formal plan before the incident exercise. Check both the SEC and CTRL references for every ID. There are 37 distinct planned cases. The delivery lead verified all 142 map rows against their source lines and a fresh collection of the 492 tests.

## Repeat either selection

**Use a disposable clone for the frozen tests.** The [checkout retest](../../../ops/validation.md#handoff-checkout-regression) found that two denial tests at a55de2c write ignored Python bytecode even when all identifiers pass. Preserve the original result, record the failed checkout comparison separately and keep that clone out of the build and review process. Use a fresh clone for the [pinned build](../../../ops/evidence/a55de2c/README.md#compare-offline). The correction at 6faeb1f applies only to the working branch.

Use an isolated, clean Linux checkout of the full revision above with the [locked toolchain](../../../ops/validation.md#integrated-source-regression), no credentials, offline uv, UTC, disabled telemetry and a private home. Use the absolute path to the TSV from this later evidence revision as `map`. Keep it outside the checkout. Set `scratch` to an existing private directory outside the checkout and `scope` to `release` or `all`. Only process the JUnit file generated locally by this run. The commands check the map before using it as pytest input.

~~~bash
set -euo pipefail
umask 077
run=$(mktemp -d "${scratch:?}/rei-cases.XXXXXXXX")
printf 'Local results in %s\n' "$run"
test "$(git rev-parse HEAD)" = a55de2cbc420debf0fc904c2bf3f1c7d90d3764e
test -z "$(git status --porcelain)"
test "$(sha256sum < "$map" | cut -d' ' -f1)" = 6966bd011067c888163ce993e8588b9ffd87da1b19103a9967eb5f8d11709900
case "$scope" in
  release)
    count=169
    digest=b9fa91ea2e2dd71fd3e14d765548f5171ffd0ec3f3bed44a5a5422d79d99eaff
    filter='^ST-10[A-D]$' ;;
  all)
    count=265
    digest=128a8d070ef67709e13f22affe88cfff6e3e56282b5aa5bcad927165d6ab2dcc
    filter='^(ST-|T039$)' ;;
  *) exit 2 ;;
esac
awk -F '\t' -v pattern="$filter" '$1 ~ pattern {print $2}' "$map" | LC_ALL=C sort -u > "$run/cases.txt"
python -I -B -m pytest -q -rs -p no:cacheprovider --basetemp="$run/tmp" \
  --junitxml="$run/result.xml" @"$run/cases.txt"
test -z "$(git status --porcelain)"
python -I -S - "$run/result.xml" "$count" "$digest" <<'PY'
import hashlib, sys, xml.etree.ElementTree as ET

report, expected_count, expected_digest = sys.argv[1:]
root = ET.parse(report).getroot()
if root.tag != "testsuites" or len(root) != 1 or root[0].tag != "testsuite":
    raise SystemExit("Unexpected report structure")
suite = root[0]
if suite.get("tests") != expected_count or any(
    suite.get(k) != "0" for k in ("errors", "failures", "skipped")
):
    raise SystemExit("Incomplete run")
ids = []
for case in suite.findall("testcase"):
    if any(case.find(k) is not None for k in ("error", "failure", "skipped")):
        raise SystemExit("Nonpassing test")
    ids.append(case.attrib["classname"].replace(".", "/") + ".py::" + case.attrib["name"])
if len(set(ids)) != len(ids) or len(ids) != int(expected_count):
    raise SystemExit("Missing or repeated test")
raw = "".join(name + "\n" for name in sorted(ids)).encode()
if hashlib.sha256(raw).hexdigest() != expected_digest:
    raise SystemExit("Test selection differs")
print(len(ids), "developer test results matched")
PY
~~~

The identifier digest covers the sorted module paths and complete test names, including parameters. Elapsed times and machine names can differ. Eight altered local reports were rejected, covering an extra suite, a failure, a skip, an error, an omission, a duplicate, a changed name and a changed module. The duplicate and both renamed entries preserved the total count.

A matching selection cannot authenticate the builder, clock, reviewer or candidate. Keep [T045 verification](../../../ops/release.md#independent-verification-record-for-t045) and the [three subsequent reviews](../../../ops/validation.md#separate-review-records) separate. Rebuild the map and repeat the relevant tests when a reviewed input changes.
