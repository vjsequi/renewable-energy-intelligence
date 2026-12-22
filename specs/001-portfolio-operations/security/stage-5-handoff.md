# Replaying the Stage 5 security cases

**22 December 2026 · Developer evidence for [fffec0e](https://github.com/vjsequi/renewable-energy-intelligence/commit/fffec0e9eb4872ad2f46016e628a084b82fa4037) · HOLD.** The [test map](stage-5-handoff.tsv) lists functions, source lines and parameter counts for each [planned case](security-test-plan.md). The [security index](../../../ops/validation.md#security-case-index) lists outstanding checks. The delivery lead ran both selections separately in a clean worktree on the same machine as the full suite. Independent assurance is pending.

| Selection | What it covers | Functions | Distinct passes | JUnit time |
| --- | --- | ---: | ---: | ---: |
| `release` | ST-10A through ST-10D for T045 | 53 | 159 | 57.541 s |
| `all` | All 37 cases plus T039 evidence checks | 117 | 241 | 123.809 s |

Every release instance appears in the larger selection. All 241 names matched the [468-test regression](../../../ops/validation.md#candidate-automation-regression) exactly, with no skips, errors or failures. The selection covers 221 distinct instances across 37 security cases and 20 checks of evidence handling under T039. Shared functions appear on more than one row. Run each function once.

## What changed since integration

The [previous handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/f698ed2a11b046c2637f926e1952746d3606cc2c/specs/001-portfolio-operations/security/stage-5-handoff.md) and [map](https://github.com/vjsequi/renewable-energy-intelligence/blob/f698ed2a11b046c2637f926e1952746d3606cc2c/specs/001-portfolio-operations/security/stage-5-handoff.tsv) retain the 225 checks for the supplier review. The new selection adds 16 [candidate automation checks](https://github.com/vjsequi/renewable-energy-intelligence/blob/fffec0e9eb4872ad2f46016e628a084b82fa4037/tests/build_review/test_candidate.py). All 37 original case IDs remain in scope. Compare results within a revision.

| Focus | Instances in this case | What the reviewer should check |
| --- | ---: | --- |
| ST-04A | 2 | Check the reviewed rule version and counts after [reordering columns](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/tests/integration/test_storage_contract.py#L15). |
| ST-06A | 4 | Compare site revisions and distinguish the two Madrid hours during the autumn clock change. |
| ST-06C | 3 | Block an incompatible power type until refresh succeeds with the expected schema. |
| ST-06D | 5 | Delivery gaps and unsettled intake cannot prove silence. Verify actual queue lag separately. |
| ST-10A | 11 | Check [supplier scopes](../../../ci/README.md#check-supplier-inventories-in-the-linux-wheels), installed ownership, isolated dbt execution and replay. The [file conflicts](../../../ops/dbt-ownership.md#finding) remain open. |
| ST-10B | 60 | Reject changed inputs and self-review. Verify effective access and canonical identities independently. |
| ST-10C | 72 | Check supplier document changes, incomplete records, missing reports and service outages. Authenticate reports and resolve [outstanding findings](../../../DELIVERY.md#release-evidence-and-blockers). |
| ST-10D | 26 | Verify [advisory quarantine](../../../ops/release.md#advisory-exercise-and-retest), then recheck the distinct fallback, owner and [incident clock](../../../ops/validation.md#recovery-order-and-identity-regression). |
| T039 | 20 | Reconcile the evidence files, findings and control references. These checks assess the handoff, without adding security cases. |

The first mapping attempt counted 41 rows because a later evidence table repeats four ST-10 IDs. Use the formal plan before the incident exercise. Check both the SEC and CTRL references for every ID. There are 37 distinct planned cases. The delivery lead verified all 136 map rows against their source lines and a fresh collection of the 468 tests.

## Repeat either selection

Use an isolated, clean Linux checkout of the full revision above with the [locked toolchain](../../../ops/validation.md#integrated-source-regression), no credentials, offline uv, UTC, disabled telemetry and a private home. Use the absolute path to the TSV from this later evidence revision as `map`. Keep it outside the checkout. Set `scratch` to an existing private directory outside the checkout and `scope` to `release` or `all`. Only process the JUnit file generated locally by this run. The commands check the map before using it as pytest input.

~~~bash
set -euo pipefail
umask 077
run=$(mktemp -d "${scratch:?}/rei-cases.XXXXXXXX")
printf 'Local results in %s\n' "$run"
test "$(git rev-parse HEAD)" = fffec0e9eb4872ad2f46016e628a084b82fa4037
test -z "$(git status --porcelain)"
test "$(sha256sum < "$map" | cut -d' ' -f1)" = 85beac2e9482255eb0523e66530de52b50510b12ca78d1f8259110c6ebb25e24
case "$scope" in
  release)
    count=159
    digest=50985258d247ead62da6b36f91c4fe4168f1ef0f33b7415eb111ea2b359849e8
    filter='^ST-10[A-D]$' ;;
  all)
    count=241
    digest=a52c9c1ef794ea5ab8050068372e936a1626f610a303cd44c9c6981dd5fbb88c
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
