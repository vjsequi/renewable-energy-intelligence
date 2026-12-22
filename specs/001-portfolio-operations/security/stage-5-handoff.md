# Replaying the Stage 5 security cases

**22 December 2026 · Developer evidence for [f9e5ee7](https://github.com/vjsequi/renewable-energy-intelligence/commit/f9e5ee780e412fc09ae4734dae166d7d1f608360) · HOLD.** Use the [test map](stage-5-f9e5ee7.tsv) to find the test function, source line and number of parameterized instances for each [planned case](security-test-plan.md). The [security index](../../../ops/validation.md#security-case-index) lists what remains unverified. The delivery lead ran both selections in separate clean worktrees on the same machine. Neither run provides independent assurance.

| Selection | What it covers | Functions | Distinct passes | JUnit time |
| --- | --- | ---: | ---: | ---: |
| `release` | ST-10A through ST-10D for T045 | 40 | 122 | 66.334 s |
| `all` | All 37 cases plus T039 evidence checks | 100 | 200 | 115.952 s |

Every release instance appears in the larger selection. All 200 names matched the [427-test regression](../../../ops/validation.md#recovery-order-and-identity-regression) exactly, with no skips, errors or failures. The selection covers 180 distinct instances across 37 security cases and 20 checks of evidence handling under T039. Shared functions appear on more than one row. Run each function once.

## What changed since integration

The [merged index](stage-5-integrated.md) still describes its original revision. The new map includes all 81 of its instances. It adds all 65 subsequent instances and 54 earlier checks that were outside that selection. The [previous comparison](../../../ops/validation.md#offline-dbt-runtime-regression) identifies changes to 16 of the original 81 instances.

| Focus | Instances in this case | What the reviewer should check |
| --- | ---: | --- |
| ST-06D | 5 | Delivery gaps and unsettled intake cannot prove silence. Verify actual queue lag separately. |
| ST-10A | 8 | Check installed ownership, isolated dbt execution and replay. The [file conflicts](../../../ops/dbt-ownership.md#finding) remain open. |
| ST-10B | 52 | Reject changed inputs and self-review. Verify effective access and canonical identities independently. |
| ST-10C | 58 | Check incomplete records, missing reports and service outages. Authenticate reports and resolve [outstanding findings](../../../DELIVERY.md#release-evidence-and-blockers). |
| ST-10D | 14 | Recheck the reviewed fallback, owner and clock. Retain [failed attempts](../../../ops/validation.md#recovery-order-and-identity-regression). |
| T039 | 20 | Reconcile the evidence files, findings and control references. These checks assess the handoff, without adding security cases. |

The first mapping attempt counted 41 rows because a later evidence table repeats four ST-10 IDs. Use the formal plan before the incident exercise. Check both the SEC and CTRL references for every ID. There are 37 distinct planned cases. The delivery lead verified all 119 map rows against their source lines and a fresh collection of the 427 tests.

## Repeat either selection

Use an isolated, clean Linux checkout of the full revision above with the [locked toolchain](../../../ops/validation.md#integrated-source-regression), no credentials, offline uv, UTC, disabled telemetry and a private home. Use the absolute path to the TSV from this later evidence revision as `map`. Keep it outside the checkout. Set `scratch` to an existing private directory outside the checkout and `scope` to `release` or `all`. Only process the JUnit file generated locally by this run. The commands check the map before using it as pytest input.

~~~bash
set -euo pipefail
umask 077
run=$(mktemp -d "${scratch:?}/rei-cases.XXXXXXXX")
printf 'Local results in %s\n' "$run"
test "$(git rev-parse HEAD)" = f9e5ee780e412fc09ae4734dae166d7d1f608360
test -z "$(git status --porcelain)"
test "$(sha256sum < "$map" | cut -d' ' -f1)" = c7340a92347a016941affc9666f2e2f53f77e191741febbc2b178446f267f063
case "$scope" in
  release)
    count=122
    digest=4e4bfd53505f483a0ec0f59b5bbf262711d278bb124b224ac8955d8e530c1111
    filter='^ST-10[A-D]$' ;;
  all)
    count=200
    digest=ad3cd69910ace6d86804f3fae283dfb6caeae4b7b47727d6ed8d3c3fd40c9c92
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
