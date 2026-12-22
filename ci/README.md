# Offline replay of the simulated pilot

**Stage 5 · T045 and T039 remain open · HOLD.** This developer exercise reproduces
the 140-file source tar for `isolated-test` at
[`7b20d847eb271fa5419cb16ff5509d2c4a37ee89`](https://github.com/vjsequi/renewable-energy-intelligence/commit/7b20d847eb271fa5419cb16ff5509d2c4a37ee89).
The [historical packet](../ops/evidence/7b20d84/README.md) was added in
`3c185a920873b1d203d08df3018f22a26e420e86`. The replay recipe comes later.
No image, installed runtime, later change or deployed service is covered.

## Run locally

Use a private, independently reviewed checkout containing the recipe, checker,
packet and complete local Git objects for the candidate. Verify the tools and
checkout before executing them. Keep the Git configuration and binaries outside
untrusted write access. Use an isolated machine with no secrets or outbound access.
The recorded Linux amd64 executable hashes in [replay.py](replay.py) pin Git
2.56.1, uv 0.13.9 and Python 3.12.14. These local measurements do not authenticate
the tool suppliers, interpreter, libraries or host. A different tool build needs a
separately reviewed set of pins and new measurements.

Run from the repository root in Bash. Supply the manifest SHA-256 from the
reviewer's own record. The value in the table below only reproduces a developer
comparison. Keep all outputs private, outside the checkout.

```bash
set -euo pipefail
umask 077
pin="${EXPECTED_MANIFEST_SHA256:?supply the expected manifest digest}"
work="$(mktemp -d)"
for pass in first second
do
  python -I -S ci/replay.py build "$work/$pass" --manifest-sha256 "$pin"
  python -I -S ci/replay.py verify "$work/$pass" --manifest-sha256 "$pin"
done
diff -rq "$work/first" "$work/second"
```

A zero exit means the bytes matched. **Release remains on hold even on success.**
Missing inputs, unexpected reports, altered content or a different pin fail the
check. Keep failed runs separate. Use a fresh destination every time. For a
detached check use the same `verify` command with the received directory and a
trusted Python 3.12 interpreter. It only needs the reviewed script, checker and
packet. It checks the recorded build pins without executing Git or uv.

- **Source.** Build reads the fixed Git object and the manifest path list. It
  disables lazy fetching, replacement objects, global Git settings and terminal
  prompts. Child processes receive an explicit environment with a temporary home.
  The pinned [checker](../ops/evidence/recheck.py) verifies the archive, revision,
  locks, inventory and six report hashes before any project input goes to uv.
- **Dependencies.** Only `pyproject.toml` and `uv.lock` are copied from the verified
  archive. Frozen offline uv export includes the analytics group and uses no
  package cache, install or Python download. Remove the generated serial number
  and timestamp only. Compare the entire normalized CycloneDX 1.5 document and
  reconcile 534 distribution URLs and SHA-256 values for 11 direct and 108
  transitive Python dependencies. The [Terraform inventory](../ops/evidence/7b20d84/terraform-modules.tsv)
  and build helper checks remain historical evidence.
- **Evidence.** `review.json` binds the source, target, recipe, checker, tools,
  locks, inventory, artifact and original reports. It records no authenticated
  builder, scan refresh or approval. The six Checkov failures, source findings
  and evidence-file scanner matches in the packet still need independent review.

## Developer results on 21 December 2026

Two fresh local builds and both detached checks matched. All three output files
were byte-identical across the two directories.

| Input or output | SHA-256 |
| --- | --- |
| [Historical manifest](../ops/evidence/7b20d84/manifest.json) | `0e1dd65fed1aac3c3578e02d83dfc8dd1ffc183fef7cc7b72f56656916579aa0` |
| Replay script | `da19503500438619c68ad762057d7af4eb5e12f4cfa69f5be0648c54e70f3452` |
| `source.tar` | `302fc8b9bee9bdd6a2ba42b847b00d80aeb83c50ce31ee801242fec20e976c9c` |
| `python.cdx.json` | `1cb32e3a2279cfe4d9fbdc49095ff6f9ed885d723b76133d9ab7bfcfed1c4f1d` |
| `review.json` | `b632c6d25566fe880c9ad140a9eef40a0f94c305befe9b947c25849151852271` |

Run `python -m pytest -q -rs tests/build_review/test_replay.py` in the locked test environment.
Require all 12 checks for this replay. A skip on a different platform means
the build evidence is missing. The first run failed with the CLI absent. The
missing-report regression then exposed an unhelpful interpreter flag in the failure
message. The retest identifies packet verification and preserves the hold.
All 12 checks passed on the pinned builder. The broader run below passed 36
checks including the existing [advisory and incident drill](../tests/integration/test_recovery.py).

```bash
python -m pytest -q -rs tests/build_review/test_replay.py tests/contract/test_evidence_packet.py \
  tests/contract/test_provenance.py tests/contract/test_offline_build.py \
  tests/integration/test_recovery.py
```

Separate checks on the new helper retained Bandit 1.9.4 B404 and B603 (low)
and Ruff 0.17.8 S603. The subprocess calls use fixed argument lists, checked
executables or the current trusted interpreter, and no shell. A substituted Git
executable was rejected before launch. The release maintainer must independently
review process isolation, binary origins and the findings. No suppression or
waiver applies. Gitleaks 8.28.0 reported no matches with full redaction on
`ci/` and `tests/build_review/`. These results apply to the replay change only.

```bash
bandit -r ci --ignore-nosec
ruff check ci --select S --ignore-noqa
gitleaks dir --redact=100 ci
gitleaks dir --redact=100 tests/build_review
```

## Compare installed environments separately

Use an external trusted Python 3.12 interpreter on Linux after two offline uv
installs at the same absolute path. Move each completed tree aside before the
next install. Set `installed` to their parent directory and keep both trees
inactive and read-only during comparison.

```bash
python -I -S ci/installed.py "$installed/first" "$installed/second"
python -m pytest -q tests/build_review/test_installed.py
```

The comparator requires distinct roots, the pinned lock, Python 3.12.14 metadata,
118 Linux package names and versions, the expected uv files and a complete set
of installed `RECORD` paths. It rejects unclaimed files, unexpected links, special
files, empty directories and differences. It never follows links or opens paths
from a `RECORD`. The fingerprint is SHA-256 over compact ASCII JSON rows sorted
by relative path. Each row contains the path, full POSIX mode and file SHA-256,
raw link destination or null for a directory. The root is `.`. Timestamps,
owners and extended attributes are outside this comparison.

The first comparator accepted matching empty directories and ambiguous paths
containing `missing/../`. Both examples now fail. All 19 fixture checks passed.

### Check the installed package records

For T045 also run the strict check on the same pair of inactive environments.
Two identical installations can contain the same incorrect bytes. The default
comparison still measures repeatability and leaves `recordHashesVerified` false.

~~~bash
python -I -S ci/installed.py --check-records "$installed/first" "$installed/second"
~~~

The strict mode compares each distribution's unpadded URL-safe SHA-256 and byte
count to the file measured during the tree walk. It never follows a path from
a record. Count all owners of shared files. Require each distribution's own
metadata and one unhashed self row. Missing, ambiguous or malformed rows fail
the check. The JSON summary reports counts per installation when the two trees
match. Any disagreement exits nonzero. Preserve both the output and exit status.

**HOLD.** The [merged installations](../ops/evidence/ab4b5a2/README.md) reproduced
three discrepant claims over two dbt paths in each tree. Keep this failure
visible for independent review. A local RECORD and its payload can change
together. A clean comparison cannot authenticate the wheels, interpreter
targets, tool origin, runtime behavior or release authority. Keep the installed
tree fingerprint separate from the source tar digest.

### Check the isolated dbt trial explicitly

Keep the default checks on the original installations. For the [separate
directories experiment](../ops/dbt-ownership.md#separate-directories-trial)
use two private, inactive trees at the tested layout.

~~~bash
python -I -S ci/installed.py --check-records --split-dbt "$trial/first" "$trial/second"
~~~

This mode requires every Linux pin in its designated root. The ordinary
site directory holds 115 packages, the adapters directory holds dbt-adapters
and dbt-bigquery, and the DuckDB directory holds dbt-duckdb. The check reads
the path file as bytes, validates both target locks, disallows extra path
files and checks the known Google namespace file against its developer digest
when present. It checks package directory names and file ownership in each
root. Executable launchers can only be claimed from the main site directory.
It never starts either target interpreter.

A successful result reports `layout` as `split-dbt` with `promotion` still
`HOLD`. The check compares installed records. It cannot authenticate the
packages, verify dependency resolution at runtime, approve the path list or
authorize a release. Preserve any failed dependency checks for independent
review. Never retry a failed default check with a different layout to get a pass.

### Verify a metadata relocation against its inputs

For the [metadata placement trial](../ops/dbt-ownership.md), keep both original
three-root installations and both output copies offline and inactive. The
command below requires all four trees. Use an external Python interpreter.

~~~bash
python -I -S ci/installed.py --check-records --split-dbt \
  "$source/first" "$source/second" --relocated "$copies/first" "$copies/second"
~~~

The comparator verifies the original pair first. It predicts the output by
moving only the three adapter `.dist-info` directories to `site-packages`
and prefixing their installed `dbt/` paths with the original relative layer.
No recorded payload hashes, sizes or code may change. Both copies must match the prediction
by path, mode, bytes and link target. A matching change to both copies and
their own records still fails if it differs from the originals.

The top-level digest describes the inputs. The `relocated` object contains
the output digest and the number of prefixed paths. The command only reads
files and always retains `HOLD`. A complete inventory can coexist with broken
imports. Check dependencies and imports separately on isolated functional
copies. This test cannot authenticate the input archives or approve a layout.

## Least-privilege CI proposal

No hosted job, access grant, publication or signing identity is enabled here.
Apply [CTRL-10](../specs/001-portfolio-operations/contracts/operations.md#build-and-release-evidence)
and [ST-10A through ST-10D](../specs/001-portfolio-operations/security/security-test-plan.md)
before considering any promotion.

1. **Review and isolate.** Require protected independent review of the exact
   source, infrastructure, workflow and locks. Pin future actions by full commit
   and runner images by verified digest. Use an ephemeral worker with default
   permissions denied. If checkout requires it, grant only `contents: read` to an
   isolated fetch step and discard credentials before build. Never run untrusted
   changes in a privileged event or share writable caches across trust levels.
   Deny build access to tokens, OIDC, pilot data, cloud metadata, signing keys,
   deployment, package writes and repository writes. Enforce isolation outside
   the script and demonstrate the denials.
2. **Authenticate separately.** An independently controlled verifier must check
   the actual builder, workflow identity, reviewed commit, material digests,
   target, SBOM, artifact digest and complete current scan results. Require signed
   provenance from that trusted service or equivalent independent authentication.
   Verify the signature and issuer, builder and workflow identity against trust
   policy held outside the candidate. Retain the protected evidence, finding
   dispositions and independent retests. A worker cannot designate its own
   verifier or issue its own trusted approval.
3. **Keep release separate.** A separate human authority must verify the exact
   target and digest under [the release procedure](../ops/release.md). Missing,
   unverifiable or disputed evidence blocks promotion. On a new advisory,
   quarantine affected digests, preserve prior evidence and repeat review and
   verification on a fix or known-good rollback. Follow the [recovery drill](../ops/recovery.md)
   for current grants, holds and owner approval after compromise. Independent
   assurance and human stage acceptance remain pending.
