# Replaying the Stage 5 security cases

**22 December 2026 · Developer evidence for [b5791fe](https://github.com/vjsequi/renewable-energy-intelligence/commit/b5791fe5b1489d655c844719aeae4627bf9576c6) · HOLD.** The [test map](stage-5-b5791fe.tsv) lists functions, source lines and parameter counts for each [planned case](security-test-plan.md). The [security index](../../../ops/validation.md#security-case-index) lists outstanding checks. The delivery lead ran both selections separately in a clean worktree on the same machine as the full suite. Independent assurance is pending.

| Selection | What it covers | Functions | Distinct passes | JUnit time |
| --- | --- | ---: | ---: | ---: |
| `release` | ST-10A through ST-10D for T045 | 43 | 134 | 66.409 s |
| `all` | All 37 cases plus T039 evidence checks | 103 | 212 | 127.754 s |

Every release instance appears in the larger selection. All 212 names matched the [439-test regression](../../../ops/validation.md#advisory-quarantine-regression) exactly, with no skips, errors or failures. The selection covers 192 distinct instances across 37 security cases and 20 checks of evidence handling under T039. Shared functions appear on more than one row. Run each function once.

## What changed since integration

The [merged index](stage-5-integrated.md) still describes its original revision. The new map includes all 81 original instances, 54 earlier checks outside that selection and all 77 later additions. The [previous handoff](https://github.com/vjsequi/renewable-energy-intelligence/blob/de664d52594543d143537745a1b6dca5132278bc/specs/001-portfolio-operations/security/stage-5-handoff.md) and [its map](stage-5-f9e5ee7.tsv) retain the 200 earlier results. The rollback drill changed and the current map adds 12 advisory checks. The [previous comparison](../../../ops/validation.md#offline-dbt-runtime-regression) identifies changes to 16 of the original 81 instances.

| Focus | Instances in this case | What the reviewer should check |
| --- | ---: | --- |
| ST-06D | 5 | Delivery gaps and unsettled intake cannot prove silence. Verify actual queue lag separately. |
| ST-10A | 8 | Check installed ownership, isolated dbt execution and replay. The [file conflicts](../../../ops/dbt-ownership.md#finding) remain open. |
| ST-10B | 52 | Reject changed inputs and self-review. Verify effective access and canonical identities independently. |
| ST-10C | 58 | Check incomplete records, missing reports and service outages. Authenticate reports and resolve [outstanding findings](../../../DELIVERY.md#release-evidence-and-blockers). |
| ST-10D | 26 | Verify [advisory quarantine](../../../ops/release.md#advisory-exercise-and-retest), then recheck the distinct fallback, owner and [incident clock](../../../ops/validation.md#recovery-order-and-identity-regression). |
| T039 | 20 | Reconcile the evidence files, findings and control references. These checks assess the handoff, without adding security cases. |

The first mapping attempt counted 41 rows because a later evidence table repeats four ST-10 IDs. Use the formal plan before the incident exercise. Check both the SEC and CTRL references for every ID. There are 37 distinct planned cases. The delivery lead verified all 122 map rows against their source lines and a fresh collection of the 439 tests.

## Repeat either selection

Use an isolated, clean Linux checkout of the full revision above with the [locked toolchain](../../../ops/validation.md#integrated-source-regression), no credentials, offline uv, UTC, disabled telemetry and a private home. Use the absolute path to the TSV from this later evidence revision as `map`. Keep it outside the checkout. Set `scratch` to an existing private directory outside the checkout and `scope` to `release` or `all`. Only process the JUnit file generated locally by this run. The commands check the map before using it as pytest input.

~~~bash
set -euo pipefail
umask 077
run=$(mktemp -d "${scratch:?}/rei-cases.XXXXXXXX")
printf 'Local results in %s\n' "$run"
test "$(git rev-parse HEAD)" = b5791fe5b1489d655c844719aeae4627bf9576c6
test -z "$(git status --porcelain)"
test "$(sha256sum < "$map" | cut -d' ' -f1)" = 80e7e30cfc37ed8453d00d3af13e730a7ad35588b0a3ee32b56e5caa8013ac04
case "$scope" in
  release)
    count=134
    digest=83b00aab4cb259b12f5549338be4febc8a39e211114549003dbab80ee347704b
    filter='^ST-10[A-D]$' ;;
  all)
    count=212
    digest=bc6a71e884493b50bd090f37824733b41a84fa0490a62f26bd75a7c2d878383c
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
