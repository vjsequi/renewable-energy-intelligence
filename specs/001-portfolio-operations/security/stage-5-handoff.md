# Replaying the Stage 5 security cases

**22 December 2026 · Developer evidence for [937b9ff](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a) · HOLD.** The [test map](stage-5-handoff.tsv) lists functions, source lines and parameter counts for each [planned case](security-test-plan.md). The [security index](../../../ops/validation.md#security-case-index) lists outstanding checks. The delivery lead ran both selections separately in a clean worktree on the same machine as the full suite. Independent assurance is pending.

| Selection | What it covers | Functions | Distinct passes | JUnit time |
| --- | --- | ---: | ---: | ---: |
| `release` | ST-10A through ST-10D for T045 | 43 | 134 | 59.854 s |
| `all` | All 37 cases plus T039 evidence checks | 107 | 216 | 146.078 s |

Every release instance appears in the larger selection. All 216 names matched the [443-test regression](../../../ops/validation.md#warehouse-column-regression) exactly, with no skips, errors or failures. The selection covers 196 distinct instances across 37 security cases and 20 checks of evidence handling under T039. Shared functions appear on more than one row. Run each function once.

## What changed since integration

The [previous handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/29ffd6040b2bc01fd92aa029c84dcb99c1ee6f1f/specs/001-portfolio-operations/security/stage-5-handoff.md) and [its map](https://github.com/vjsequi/renewable-energy-intelligence/blob/29ffd6040b2bc01fd92aa029c84dcb99c1ee6f1f/specs/001-portfolio-operations/security/stage-5-b5791fe.tsv) retain the 212 earlier results. All 212 instances remain in this selection. Four [warehouse checks](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/tests/integration/test_storage_contract.py) cover settings, snapshot refresh and hourly totals. The [merged index](stage-5-integrated.md) and [earlier comparison](../../../ops/validation.md#offline-dbt-runtime-regression) describe the original 81 instances and subsequent changes.

| Focus | Instances in this case | What the reviewer should check |
| --- | ---: | --- |
| ST-04A | 2 | Check the reviewed rule version and counts after [reordering columns](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/tests/integration/test_storage_contract.py#L15). |
| ST-06A | 4 | Compare site revisions and distinguish the two Madrid hours during the autumn clock change. |
| ST-06C | 3 | Block an incompatible power type until refresh succeeds with the expected schema. |
| ST-06D | 5 | Delivery gaps and unsettled intake cannot prove silence. Verify actual queue lag separately. |
| ST-10A | 8 | Check installed ownership, isolated dbt execution and replay. The [file conflicts](../../../ops/dbt-ownership.md#finding) remain open. |
| ST-10B | 52 | Reject changed inputs and self-review. Verify effective access and canonical identities independently. |
| ST-10C | 58 | Check incomplete records, missing reports and service outages. Authenticate reports and resolve [outstanding findings](../../../DELIVERY.md#release-evidence-and-blockers). |
| ST-10D | 26 | Verify [advisory quarantine](../../../ops/release.md#advisory-exercise-and-retest), then recheck the distinct fallback, owner and [incident clock](../../../ops/validation.md#recovery-order-and-identity-regression). |
| T039 | 20 | Reconcile the evidence files, findings and control references. These checks assess the handoff, without adding security cases. |

The first mapping attempt counted 41 rows because a later evidence table repeats four ST-10 IDs. Use the formal plan before the incident exercise. Check both the SEC and CTRL references for every ID. There are 37 distinct planned cases. The delivery lead verified all 126 map rows against their source lines and a fresh collection of the 443 tests.

## Repeat either selection

Use an isolated, clean Linux checkout of the full revision above with the [locked toolchain](../../../ops/validation.md#integrated-source-regression), no credentials, offline uv, UTC, disabled telemetry and a private home. Use the absolute path to the TSV from this later evidence revision as `map`. Keep it outside the checkout. Set `scratch` to an existing private directory outside the checkout and `scope` to `release` or `all`. Only process the JUnit file generated locally by this run. The commands check the map before using it as pytest input.

~~~bash
set -euo pipefail
umask 077
run=$(mktemp -d "${scratch:?}/rei-cases.XXXXXXXX")
printf 'Local results in %s\n' "$run"
test "$(git rev-parse HEAD)" = 937b9ffc2dc85bd961f1033fe5a4d442b181c08a
test -z "$(git status --porcelain)"
test "$(sha256sum < "$map" | cut -d' ' -f1)" = 5f0c6bf68decd958deb23dddc111a9dc90b45f9f424aa351e21641a6fa4f95de
case "$scope" in
  release)
    count=134
    digest=83b00aab4cb259b12f5549338be4febc8a39e211114549003dbab80ee347704b
    filter='^ST-10[A-D]$' ;;
  all)
    count=216
    digest=494761786b9a6cd4f2530a39d68e77e34dbe2e871fa5fce7674f25f386961642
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
