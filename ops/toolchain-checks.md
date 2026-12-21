# Stage 5 toolchain verification

**T045 · ST-10A and ST-10C · 21 December 2026 · Hold.** A separate technical reviewer checked the saved release inputs. The delivery lead compared two installed Python environments and reproduced a file collision in disposable environments. Both reviewers used the same platform. These checks establish local consistency and identify differences. They confer no release authority.

The [source](https://github.com/vjsequi/renewable-energy-intelligence/commit/7b20d847eb271fa5419cb16ff5509d2c4a37ee89) is the isolated-test tar. The [original packet](https://github.com/vjsequi/renewable-energy-intelligence/tree/3c185a920873b1d203d08df3018f22a26e420e86/ops/evidence/7b20d84) followed in a separate revision. Its [manifest](evidence/7b20d84/manifest.json), six reports and both dependency locks remain unchanged. The [combined test record](validation.md#combined-workstream-regression) concerns later work. Neither the historical archive nor its SBOM represents a packaged runtime.

## Terraform and Google provider

The verification worker used a separate checkout at [8ea5bc8](https://github.com/vjsequi/renewable-energy-intelligence/commit/8ea5bc8e2938db97d73685bd62ddc0335a40f987) from 22:25 to 22:28 UTC. The delivery lead checked the ZIP members and the lock comparison again.

1. With a new private GnuPG 2.4.7 home, disable network retrieval, Dirmngr and agent startup. Import the supplied public key only. Verify both saved checksum lists against their detached signatures. Check the machine-readable signature status, full primary and signing fingerprints and exit codes. Both verifications returned 0 with `GOODSIG` and `VALIDSIG` for the signing subkey in the manifest. The primary fingerprint matches the [earlier record](evidence/7b20d84/README.md#reproduction-and-retained-failures). The expiry notice applied to a different subkey ending in `B0B441097685B676`. Trust remained undefined. Publisher identity and current revocation status require a separately trusted source.
2. Compare every signed Google provider 8.12.0 checksum with the [provider lock](../terraform/.terraform.lock.hcl). **The 12 zh entries represent 11 platform ZIPs and one provider manifest JSON.** The [original wording](https://github.com/vjsequi/renewable-energy-intelligence/blob/3c185a920873b1d203d08df3018f22a26e420e86/ops/evidence/7b20d84/README.md#L55) counted all 12 as ZIPs. Only Linux amd64 ZIP bytes were available for Terraform 1.17.3 and provider 8.12.0. Both archives and their executable members matched the manifest. The provider package hash `h1` also matched on two independent calculations using sorted member names and checksums.
3. Read embedded Go build information without executing either binary. The local Go tool rejected the requested commands. The first static comparison could not resolve three-field module replacements. Following the replacement entries reconciled all 260 Terraform and 85 provider rows in the [inventory](evidence/7b20d84/terraform-modules.tsv). Eleven unknown versions correspond to the Terraform development main and ten local replacements. These, both Go standard libraries and the provider main account for 14 absent embedded checksums.
4. The provider reports revision `5d2ae61997230ec12262ca575657308dbcbfa70b` and `vcs.modified=true`. This explains the build label. The signed archive comparison cannot identify the source changes used by the publisher. The release maintainer must reconcile that provenance and the unresolved component versions before relying on this toolchain.

## Python package files

The saved setuptools 84.2.1 build-helper wheel is outside the project lock. Its 876,263 bytes matched the SHA-256 in the [advisory record](evidence/7b20d84/advisories.json), and all 347 hashed wheel entries matched. The saved PyPI metadata was unsigned. Historical use of this helper by the builder is unverified.

For both Linux CPython 3.12.14 environments, compare normalized distribution names and versions from installed metadata with the 118 applicable pins. Parse each installed `RECORD` as CSV. For every hashed row check the file size and unpadded URL-safe Base64 SHA-256, including generated entry points. Keep each distribution's claim when several packages name the same path. Exclude the 118 self-referential records from the hash count.

| Observation | Development environment | Clean candidate retest environment |
| --- | ---: | ---: |
| Pinned distributions | 118 | 118 |
| Hashed rows | 13,491 | 13,491 |
| Rows with a size or digest mismatch | 3 | 3 |
| Paths with competing digests | 2 | 2 |
| Installed `dbt/__init__.py` | 341 bytes | 341 bytes |
| Installed `dbt/adapters/__init__.py` | 76 bytes | 252 bytes |

The initial size check failed on the adapter initializer. The complete comparison located all three differing claims in each environment. Both the BigQuery and DuckDB adapters claim a 76-byte top-level initializer where dbt Core supplied 341 bytes. The nested adapter initializer matches DuckDB in development and dbt-adapters in the clean retest. A third shared file, `dbt/include/__init__.py`, has identical claims. Separately, 27 installed launchers differed only in the interpreter path on their first line.

## Reproduce the installation-order difference

Use an isolated Linux test directory, an already populated offline cache for the locked wheels, Python 3.12.14 and uv 0.13.9. Run from the verified repository root. These four-package fixtures deliberately omit dependencies. They test file ownership without importing any of the installed packages.

```bash
set -euo pipefail
umask 077
work=$(mktemp -d)
export UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never
python -I -S - "$work" <<'PY'
import pathlib, sys, tomllib
root = pathlib.Path(sys.argv[1])
for package in tomllib.loads(pathlib.Path("uv.lock").read_text())["package"]:
    name = package["name"]
    if name in {"dbt-duckdb", "dbt-bigquery", "dbt-adapters", "dbt-core"}:
        wheel, = [w for w in package["wheels"] if w["url"].endswith("py3-none-any.whl")]
        path = root / (name + ".txt")
        path.write_text(f"{name}=={package['version']} --hash={wheel['hash']}\n")
PY
for pass in forward reverse repeat
do
  dir="$work/$pass"
  uv venv --offline --no-config --python 3.12.14 "$dir"
  packages=(dbt-duckdb dbt-bigquery dbt-adapters dbt-core)
  if [[ "$pass" == forward ]]; then
    packages=(dbt-core dbt-adapters dbt-bigquery dbt-duckdb)
  fi
  for pkg in "${packages[@]}"
  do
    uv pip install --offline --no-config --python "$dir/bin/python" \
      --no-deps --no-build --link-mode copy --require-hashes -r "$work/$pkg.txt"
  done
  (cd "$dir/lib/python3.12/site-packages/dbt" && \
    sha256sum __init__.py adapters/__init__.py include/__init__.py) > "$dir.sha256"
done
diff -u "$work/reverse.sha256" "$work/repeat.sha256"
cat "$work/forward.sha256" "$work/reverse.sha256"
```

| File | Forward SHA-256 prefix | Reverse and repeat SHA-256 prefix |
| --- | --- | --- |
| `dbt/__init__.py` | `a8415eab` | `c6c35447` |
| `dbt/adapters/__init__.py` | `a8415eab` | `de7a07b2` |
| `dbt/include/__init__.py` | `a8415eab` | `a8415eab` |

The reverse order repeated exactly for these files. Across the three fixtures and two full environments the executable statements were identical after excluding comments and the module docstring. All three initializers import and call `pkgutil.extend_path`. This explains the observed differences without establishing runtime byte reproducibility. No installed package was patched and no mismatch was waived.

**Decision for the release maintainer.** Preserve the source-tar result separately. For a future packaged runtime, fix the build path and installation sequence, retain approved wheel inputs, compare complete installed trees across isolated builds, and independently disposition each shared path. Hold on unexpected ownership, differing executable statements or disputed files. A matching lock or source export alone cannot establish the digest of the installed runtime.

## Reproduce both full installations

**Stage 5 developer check · 21 December 2026.** The earlier four-wheel exercise showed that ordering mattered. This run built the entire Linux analytics and test environment twice, using the historical lock and two existing offline caches. Fix the absolute install path before each build because console scripts include the path to Python. Install all other pins first, then the four dbt packages in the tested sequence. This is a procedure for a disposable environment. It does not modify shared installations.

Run in Bash from the [build worker revision](https://github.com/vjsequi/renewable-energy-intelligence/tree/0f0da4368bcf5cee1451986ecba7e198fca69593) using the reviewed Linux tools. Set `CACHE_ONE` and `CACHE_TWO` to separate, trusted, prepopulated uv caches. Isolate the builder from secrets, network access and release rights. Use CPython 3.12.14, uv 0.13.9 and a temporary directory on a filesystem that supports Unix modes. No uploads or cloud resources are involved.

```bash
set -euo pipefail
umask 077
export UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never
: "${CACHE_ONE:?first offline cache}" "${CACHE_TWO:?second offline cache}"
test -d "$CACHE_ONE"
test -d "$CACHE_TWO"
sha256sum --check <<'PINS'
00eea8c3d5f80b55d7768dc5ea638c6a8c64ab6476ea465d28f5d1b0b6ff49e9  pyproject.toml
10e4ef45e44e493b0be3a591e2be59a1211141d0c1a77485a182ddd2e4858d1b  uv.lock
PINS
if [[ "$CACHE_ONE" -ef "$CACHE_TWO" ]]; then exit 1; fi
work=$(mktemp -d)
export UV_CACHE_DIR="$CACHE_ONE"
printf '%s\n' 'setuptools==84.2.1' > "$work/build.txt"
packages=(dbt-duckdb dbt-bigquery dbt-adapters dbt-core)
uv export --offline --no-config --frozen --group analytics --no-emit-project \
  --no-header --no-annotate --no-emit-package dbt-duckdb --no-emit-package dbt-bigquery \
  --no-emit-package dbt-adapters --no-emit-package dbt-core > "$work/base.txt"
python -I -S - "$work" "${packages[@]}" <<'PY'
import pathlib, sys, tomllib
pins = {p["name"]: p for p in tomllib.loads(pathlib.Path("uv.lock").read_text())["package"]}
for name in sys.argv[2:]:
    pin = pins[name]
    hashes = [f["hash"] for f in [pin["sdist"], *pin["wheels"]]]
    row = " ".join([name + "==" + pin["version"], *("--hash=" + h for h in hashes)])
    (pathlib.Path(sys.argv[1]) / (name + ".txt")).write_text(row + "\n")
PY
for pass in first second
do
  if [[ "$pass" == second ]]; then export UV_CACHE_DIR="$CACHE_TWO"; fi
  uv venv --offline --no-config --python 3.12.14 "$work/env"
  options=(--offline --no-config --python "$work/env/bin/python" --no-deps --require-hashes --link-mode copy)
  uv pip install "${options[@]}" --build-constraints "$work/build.txt" -r "$work/base.txt"
  for pkg in "${packages[@]}"
  do
    uv pip install "${options[@]}" --no-build -r "$work/$pkg.txt"
  done
  uv pip check --offline --no-config --python "$work/env/bin/python"
  mv "$work/env" "$work/$pass"
done
python -I -S ci/installed.py "$work/first" "$work/second"
```

The initial binary-only attempt failed on source-only halo 0.0.31. For the base group we then used the original setuptools constraint and the cached build inputs. The two cached halo wheel files had different archive hashes and timestamps. All ten member names, contents and modes matched. The four final installations each required a wheel. Both complete builds passed `uv pip check` for 118 packages.

The [comparison](https://github.com/vjsequi/renewable-energy-intelligence/blob/0f0da4368bcf5cee1451986ecba7e198fca69593/ci/installed.py) matched 13,618 regular files, 1,690 directories including the root and four symbolic links. It covers relative paths, modes, file bytes and link targets. The original pair produced tree fingerprint `2f74b5eb47ca3f6c463aaa141949d91ff1fa04ebc047d2d3cc37662b0eef3ee2` in either order. A different absolute build path changes the fingerprint. Compare the pair within a run. The interpreter behind the symlink, OS libraries, file owners and timestamps are outside this measurement.

A separate CSV and digest check of all 13,491 hashed rows per installation retained three conflicting claims per tree across the same two dbt paths. Both builds selected the 341-byte top-level initializer and the 252-byte adapter initializer. No mismatched claim was suppressed. The original candidate passed 271 Python tests in 202.45 seconds using a copy of the second tree restored to the build path. No distribution, lock or historical evidence was replaced.

**Remaining decision.** The procedure reproduced the installed bytes on this host. A release maintainer still needs to authenticate the inputs and builder, resolve shared-file ownership, verify the packaged runtime on an independently controlled builder and record the exact artifact and target. The comparison returns `HOLD` even on success.

## Offline dbt process isolation

**T045 · ST-10B follow-up.** A non-author technical reviewer compared the retained [source observations](evidence/7b20d84/source.json) with the [historical code](https://github.com/vjsequi/renewable-energy-intelligence/tree/7b20d847eb271fa5419cb16ff5509d2c4a37ee89). All eight Ruff results overlap the 11 Bandit findings. The HTML template, bound SQL parameters, two fixed grouping expressions and seeded simulation explain the flagged query and randomness sites. The 97 JavaScript dynamic lookups rely on scoped payloads and the timing warning concerns a public URL fragment. Offline snapshots retain their original visibility. These explanations remain subject to independent disposition.

The [original launcher](https://github.com/vjsequi/renewable-energy-intelligence/blob/7b20d847eb271fa5419cb16ff5509d2c4a37ee89/analytics/offline.py#L26) fixed the command, profile and target while copying the parent environment. The first regression failed when three synthetic parent values reached the child configuration. The separate [launcher change](https://github.com/vjsequi/renewable-energy-intelligence/blob/a44c975594fbed4ceaffd124e8e2fc824d829636/analytics/offline.py) passes eight named settings on Linux and gives each invocation a temporary home. Twenty-five targeted tests passed after the change, including [success and failure checks](https://github.com/vjsequi/renewable-energy-intelligence/blob/a44c975594fbed4ceaffd124e8e2fc824d829636/tests/contract/test_offline_build.py) and real offline dbt builds against synthetic solar data.

A separate reviewer used a byte-identical launcher copy and a synthetic dbt entry point in real Linux child processes. On success and forced exit 27, the child received the eight settings plus interpreter-added `LC_CTYPE`. Synthetic account, proxy, search path and unrelated values were absent. Each private home had mode 0700 and was removed on both paths. The failure propagated. The parent environment stayed unchanged. Build and log paths are separate. Windows behavior, cleanup after abrupt termination, OS permissions, network denial and protection of credentials outside the environment remain unverified.

The [working revision a44c975](https://github.com/vjsequi/renewable-energy-intelligence/commit/a44c975594fbed4ceaffd124e8e2fc824d829636) exported with the original packet's path list produced SHA-256 `7155d1c13c0eb0b37b71687308323af46071755d4bf9227bb9aa0b8def6bf68a`. It includes later operations records. A local rerun matched the eight Ruff observations and 11 Bandit observations, with B603 moving from launcher line 12 to 28. Redacted Gitleaks reproduced the 12 [evidence-file matches](evidence/7b20d84/README.md#separate-check-of-the-evidence-files) at the same locations. This partial rescan leaves all dispositions open. The working revision has no authenticated release record and does not replace the historical candidate.
