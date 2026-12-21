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
