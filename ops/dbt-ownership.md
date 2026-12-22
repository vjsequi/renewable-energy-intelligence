# dbt package ownership in the isolated pilot

**22 December 2026 · T045 and T039 · Developer experiment · HOLD.** The delivery lead examined the two [original installations](validation.md#installed-package-records) and two disposable builds with separate package directories. The inputs were the existing Linux CPython 3.12.14 toolchain, uv 0.13.9, the two offline caches and the [locked project at 3faa513](https://github.com/vjsequi/renewable-energy-intelligence/tree/3faa51361ca34e6b8909cbaceef96941948a030c). The lock and application code match [ab4b5a2](evidence/ab4b5a2/README.md). The original and trial environments stayed separate. The release decision, package versions, launcher and existing checks remain unchanged.

## Finding

The installed files disagree because several distributions install different bytes at the same path. The conflicts occur during installation. Reordering installation cannot satisfy all claims in a single directory.

| File under site-packages | Owners and lengths in each expanded cache | Bytes in the original installations |
| --- | --- | --- |
| `dbt/__init__.py` | dbt-core 1.11.17 supplies 341 bytes. dbt-duckdb 1.12.0 and dbt-bigquery 1.11.3 each supply the same 76 bytes. | 341, matching Core |
| `dbt/adapters/__init__.py` | dbt-adapters 1.25.0 supplies 252 bytes. dbt-duckdb supplies 76. | 252, matching dbt-adapters |
| `dbt/include/__init__.py` | Core, dbt-adapters and dbt-duckdb supply identical 76-byte files. | 76, matching all three |

For each of the 24 permutations of these four packages, select the last owner's bytes for each shared path, then count owner claims with a different SHA-256 or length. In this model 16 orders produce two mismatches and eight produce three. The [fixed order](toolchain-checks.md#reproduce-both-full-installations) produced three in each measured installation, exactly as predicted. The delivery lead then ran 24 fresh four-package installations. All 24 matched the prediction, including the exact winning bytes for every file with a shared path. The executable statements agree across the eight source files after ignoring comments and module docstrings. Each extends a package namespace. Different file ownership still prevents a clean check.

To repeat the order test, use the [four hashed requirement files](toolchain-checks.md#reproduce-both-full-installations). For each permutation create a fresh offline virtual environment. Install one package at a time in that order with `--no-config --offline --no-deps --require-hashes --no-build --link-mode copy`. No dependencies or dbt code need to run for this test. Compare the SHA-256 of every payload at its relative path against every owner in the source records. Keep all 583 hashed claims per order. Only the original pair and the separate directories trial include the complete dependency set.

## Reconcile the inputs before installation

Use the pinned lock SHA-256 `10e4ef45e44e493b0be3a591e2be59a1211141d0c1a77485a182ddd2e4858d1b` and the 118 Linux pins. Keep both private caches inactive during inspection. Run outside the environments with no network access. Treat record paths as dictionary keys and derive the enumerated files from the directories. Never execute the cached code while checking it.

1. In each uv cache, match one expanded wheel directory per name and version under `wheels-v8/pypi`. Require both the locked wheel filename and hexadecimal SHA-256 to appear in the associated local cache metadata. Check that each directory link resolves directly inside that cache's `archive-v0`. An initial filename-only pass missed six wheels with shortened cache names. The metadata comparison identified all 117 registry wheels. Original registry ZIP bytes were unavailable, so these metadata matches cannot authenticate those downloads.
2. For the remaining Linux pin, halo 0.0.31, compare the ten cached locally built wheel members with the expanded files. The [earlier build](toolchain-checks.md#reproduce-both-full-installations) explains the different local ZIP digests. Do not transfer the source distribution hash to a wheel.
3. Verify distribution names and versions from METADATA. Walk without following links inside each expanded directory. Require unique safe paths, a single empty hash and size on the self row of each RECORD and exact file coverage. Compare each claimed unpadded URL-safe SHA-256 and size against the file. Keep all owners of the same relative path.

Both caches matched **13,228 hashed rows and 118 self rows** each with zero disagreements. The four dbt packages contributed 174 rows for dbt-adapters, 97 for dbt-bigquery, 244 for dbt-core and 68 for dbt-duckdb. No cache payload file shared a device and inode pair across caches. The caches still share one host and trust boundary.

To reproduce the local inventory digest, use a JSON object keyed by normalized distribution name. Each value is an array of version, locked wheel hash including `sha256:` (or `local` for halo), relative RECORD path and an object mapping every relative file path including RECORD to an array of lowercase SHA-256 hex and integer byte count. Encode with Python `json.dumps(table, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()` without a trailing newline. Both gave `027e0258ec3f8441715fe00d0c7b218cca4c350766c4478ba454e4f4ae893970`. This fingerprint describes expanded files only.

In each original installation 13,226 claims kept their relative path and declared file digest. Two scripts moved to `bin`. Ruff stayed identical and only the first interpreter line of `daff.py` changed. The installer added 118 INSTALLER files, 118 REQUESTED files, 26 entry points and one halo build record. That accounts for all 13,491 hashed claims, including the three mismatches recorded above.

## Separate directories trial

The goal was to preserve every locked payload while testing the current isolated child process. The trial used three import roots. Core loads first. The generic adapters package and BigQuery share the second root because they have disjoint file sets. DuckDB occupies the third. No package was patched. The trial used no global site configuration, credential, hosted job or live service.

Use two disposable builds at the same path following the [offline procedure](toolchain-checks.md#reproduce-both-full-installations) through the base install for each pass. Replace only the four-package loop with the following Bash steps. Keep the original RECORDs unchanged. Review the exact directory list before starting any interpreter in the new environment.

~~~bash
site="$work/env/lib/python3.12/site-packages"
uv pip install "${options[@]}" --no-build -r "$work/dbt-core.txt"
uv pip install "${options[@]}" --no-build --target "$site/_rei_layers/adapters" \
  -r "$work/dbt-adapters.txt" -r "$work/dbt-bigquery.txt"
uv pip install "${options[@]}" --no-build --target "$site/_rei_layers/duckdb" \
  -r "$work/dbt-duckdb.txt"
test ! -e "$site/rei-adapters.pth"
printf '%s\n' _rei_layers/adapters _rei_layers/duckdb > "$site/rei-adapters.pth"
~~~

Record each dependency check exit and preserve each directory separately even on failure. Keep the failure in force for release. Inspect the inactive pair before any functional run.

- Verify that the new path file contains just those two lines in order, including the final newline. Its SHA-256 was `45c611c498550365d7848aa3e13e3300d773c95ffbd1cffbd5656cf34151b0ad`. Require two empty target locks. Use the [file walk](https://github.com/vjsequi/renewable-energy-intelligence/blob/3faa51361ca34e6b8909cbaceef96941948a030c/ci/installed.py) on the entire tree. Count distribution records relative to each of the three roots and reject ambiguous paths, duplicate owners of a physical path, missing pins and unclaimed files outside the known scaffolding. Compare all dbt claims to the original cache entries.
- The separate developer comparison matched 13,491 hashed claims in each build with **zero mismatches**. The result excludes the 118 self rows. Both trees contained 13,626 regular files and matched by path, mode, file digest and link destination. The [path-dependent digest](../ci/README.md#compare-installed-environments-separately) was `ac64d949b790f3cb5e08ba5cb10f4ef99d1c0cf544e1fa0ada190820ad5c4e37`.
- **Two checks failed.** In both builds `uv pip check` examined 115 packages and reported Core's dependency on dbt-adapters missing. The existing [strict checker](../ci/README.md#check-the-installed-package-records) also rejected the pair because its single-root distribution inventory differed. Preserve both checks. The three-root calculation is diagnostic only.
- For functional tests use a separate copy at the original installation path. Under `python -I`, `importlib.metadata.distributions()` saw all 118 name and version pairs exactly once. Using Python packaging, check Requires-Python and each Requires-Dist active with the empty extra against the installed version. All 245 active base requirements matched. This excludes optional extras. The interpreter loaded dbt, dbt.adapters and dbt.adapters.duckdb from the first, second and third roots respectively. The unchanged offline launcher, metrics and solar suites passed ten tests. No cloud adapter connection was attempted.

### Second calculation on all four inactive trees

Use `importlib.metadata.distributions(path=roots)` from an external Python 3.12 interpreter with `-I -S`. Supply the standard site directory alone for each original installation and the three explicit directories for each trial. Match the normalized names and versions to the 118 Linux pins exactly once. Read the file entries from the installed metadata. Verify that each resolved path is a regular file under the same environment without symlink traversal. Check every entry's size and URL-safe SHA-256, counting self rows separately. This second developer calculation found 13,491 hashed entries and 118 self rows per environment. It reproduced the same three original conflicts per environment and zero conflicts in either trial. This was a local calculation by the same delivery lead.

## Package discovery retest

**22 December 2026 · [15be47b](https://github.com/vjsequi/renewable-energy-intelligence/commit/15be47bbc261f25e9f711f98e07043d0ace1bffb) · Developer evidence · HOLD.** On the same inactive pair, the [explicit three-root check](../ci/README.md#check-the-isolated-dbt-trial-explicitly) matched all 118 pins and 13,491 hashed file claims per tree. Both reproduced the trial digest above. The default single-root check still rejects the trial. On the original pair it still reports three mismatches on two paths per tree. Neither installation became the release candidate.

### Compare the inventories offline

1. Keep the inactive pair for file checks only. From an external Linux CPython 3.12.14 installation, run the comparator below. For each trial use its site directory as `site`. Run uv 0.13.9 once with all three paths, then once per individual path. Capture stdout, stderr and exit status separately.

~~~bash
python -I -S ci/installed.py --check-records --split-dbt "$trial/first" "$trial/second"
uv pip freeze --strict --offline --no-python-downloads --no-config --no-cache \
  --python "$(command -v python)" --path "$site" \
  --path "$site/_rei_layers/adapters" --path "$site/_rei_layers/duckdb"
~~~

2. Compare normalized names and versions against the Linux pins. On each trial the three lists had 115, two and one entry respectively. Combined output matched all 118 pins. Every freeze command exited zero. The 21 warnings in each combined run exactly matched the warnings from the individual runs, including multiplicity. One dependency went from the base to adapters, 16 from adapters to the base, three from DuckDB to the base and one from DuckDB to adapters. Parsing each reported requirement with `packaging.requirements.Requirement` showed a matching distribution version in another directory. This checks versions only. Retain the warnings even on exit zero.
3. After static inspection, make disposable copies of both environments preserving symlinks. Make a third copy of the first that omits only `rei-adapters.pth`. Keep all copies offline with a private home and no credentials. Run `uv pip check --offline --no-config --no-cache --no-python-downloads --python "$copy/bin/python"` on each. All three checks exited one, saw 115 packages and reported Core's missing dbt-adapters dependency.
4. For a second tool, use the external interpreter's bundled `ensurepip/_bundled/pip-25.0.1-py3-none-any.whl` as `wheel`. The local SHA-256 was `777083f2a18ee8a892a0e23f768ad78205d2e3425b6223b0c3ba8a49b2d80f30`. All 437 hashed entries matched the wheel's own RECORD. This checks internal consistency only. Run pip directly from that wheel on each disposable copy. Set `scratch` to an empty private directory and capture each command's status separately.

~~~bash
trial_pip() {
  env -i PATH=/usr/bin:/bin HOME="$scratch" TMPDIR="$scratch" \
    PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_INDEX=1 PIP_CONFIG_FILE=/dev/null \
    "$copy/bin/python" -I -B -c \
    'import sys,runpy;sys.path.insert(0, sys.argv.pop(1));runpy.run_module("pip",run_name="__main__")' \
    "$wheel" --disable-pip-version-check --isolated --no-cache-dir "$@"
}
trial_pip list --format=json --no-index
trial_pip check
~~~

On both complete copies pip listed exactly the 118 locked names and versions and returned zero for `check`. Without the path file, pip lost exactly dbt-adapters, dbt-bigquery and dbt-duckdb. Its check exited one with the same missing dependency as uv. The interpreter at the original trial path also reproduced 118 packages and 245 active base requirements. Optional extras, publisher identity and advisories need separate evidence.

The control shows that interpreter discovery depends on the path file. Giving uv all three paths explains its inventory discrepancy but does not make its standard dependency check pass. These are two tools used by the same delivery lead. See the [regression results](validation.md#package-discovery-regression).

## Metadata placement trial

**22 December 2026 · [dd92a57](https://github.com/vjsequi/renewable-energy-intelligence/commit/dd92a57f8074439588721ea8a07800b77764af0f) · Offline developer evidence · HOLD.** Keeping the three adapter metadata directories in the standard site directory let uv and pip discover all 118 packages. The Python code remained in separate directories to avoid the original overwrites. The trial changed only disposable copies. No registry wheel, cache, source installation, lock, shared launcher or release configuration changed.

### Reproduce the comparison

1. Follow the [separate directories trial](#separate-directories-trial) with two distinct offline caches and the same absolute install path for both passes. Save the original trees separately. Both fresh installations reproduced the uv failure with 115 packages. Verify the original pair with `--check-records --split-dbt`. Stop if any claim fails. Keep these inputs inactive.
2. Copy each private tree to a new destination with `shutil.copytree(source, destination, symlinks=True)`. Use fresh, private directories without hard links to the inputs. Within each copy only, move the three directories below from their indicated layer into the top-level site directory. Refuse any existing destination or unexpected path. Leave both layer directories and their code in place.
3. For each moved installed `RECORD`, prefix each plain path beginning with `dbt/` with its old relative layer including the trailing slash. Preserve all remaining bytes, including every hash, size, line ending and row order. Other rows must name files inside the distribution's own metadata directory and stay byte-identical. Reject unexpected formats. Preserve the original records separately. Never regenerate a hash from the output to make a discrepancy disappear.

| Moved directory | Prefix for the code paths | Paths prefixed | Rows unchanged |
| --- | --- | ---: | ---: |
| `dbt_adapters-1.25.0.dist-info` | `_rei_layers/adapters/` | 171 | 6 |
| `dbt_bigquery-1.11.3.dist-info` | `_rei_layers/adapters/` | 94 | 6 |
| `dbt_duckdb-1.12.0.dist-info` | `_rei_layers/duckdb/` | 65 | 6 |

Run the [four-tree comparison](../ci/README.md#verify-a-metadata-relocation-against-its-inputs) from an external interpreter. It derives the expected output from the verified inputs. Both copies matched the prediction for all 13,626 regular files, 1,698 directories and four links. Swapping the two outputs returned the same result. The two digests below include absolute install paths in generated scripts. A rebuild in another location must repeat the comparison.

| Pair | Tree SHA-256 |
| --- | --- |
| Fresh split inputs | `2be4edbc4d8de9401d977fb016a6de6e94b5331563ab671994a7d8dcc169aaf5` |
| Copies with relocated metadata | `28dd7001399d55481e94a4748bd3f714930caa625c9cc2e6c8733e6ba6270914` |

A second calculation used the [standard library procedure](#second-calculation-on-all-four-inactive-trees) with the top-level site directory alone. Each copy had exactly 118 pins, 13,491 matching hashed claims, 118 self rows and no repeated file path. The original flat pair still had its three disputed claims per tree. The flat checker rejects the copies' extra scaffolding. The earlier split checker expects metadata in the layers and also rejects the copies. Retain those outcomes. Only the four-tree check verifies this specific transformation.

### Test discovery and imports separately

Use separate functional copies after static comparison. Repeat the [offline pip and uv commands](#compare-the-inventories-offline) with each copy's interpreter. For `uv pip freeze --strict` pass only that interpreter and the offline, no-cache, no-config and no-download options. Omit all `--path` overrides. Repeat the Python checks with `-I -B` in a private home. Check that each module location belongs to the expected distribution. Use `importlib.util.find_spec` for BigQuery without starting the adapter.

| Input | uv and pip inventories and dependency checks | Python check |
| --- | --- | --- |
| Both functional copies | Each tool reported all 118 pins and passed. The uv freeze produced no warnings. | All 245 active base requirements matched. Core loaded from the site directory, adapters from the second root and DuckDB from the third. BigQuery resolved to its own recorded path in the second root. |
| First copy without `rei-adapters.pth` only | Both tools still passed with 118 pins. | All 245 metadata checks still passed, then Python could not import `dbt.adapters`. The four-tree comparator also rejected the copy. |

A complete package list alone cannot demonstrate a working installation. The release maintainer must retain the static path check and functional import test together. Require an independent rebuild with authenticated inputs, protected import paths and the exact packaged runtime before adoption. Rebuild from clean inputs after dependency changes. In-place upgrade and uninstall behavior has not been qualified. See the [regression record](validation.md#metadata-placement-regression).

### Check the requested extras

**22 December 2026 · Developer check at [4c0b14b](https://github.com/vjsequi/renewable-energy-intelligence/commit/4c0b14b26b36df2e43649928739eb6692ca88ad1).** Both inactive copies with relocated metadata satisfied all 11 direct requirements, 245 base package requirements and 12 more declarations selected by extras. A package list alone misses constraints. For example, `google-auth` requires `cryptography` both directly and through `pyopenssl`. The 268 declarations therefore give 267 distinct package pairs.

| Requested extra | Additional declarations checked |
| --- | --- |
| `google-api-core[grpc]` | grpcio, grpcio-status |
| `google-auth[pyopenssl]` | cryptography |
| `google-auth[requests]` | requests |
| `google-cloud-bigquery[pandas]` | db-dtypes, grpcio, pandas, pandas-gbq, pyarrow |
| `googleapis-common-protos[grpc]` | grpcio |
| `mashumaro[msgpack]` | msgpack |
| `pyjwt[crypto]` | cryptography |

To repeat this comparison on Linux x86-64, use an external CPython 3.12.14 with `packaging` 26.4 in isolated mode (`-I -B`). Keep the trial trees off the import path. Run the [four-tree check](../ci/README.md#verify-a-metadata-relocation-against-its-inputs) before and after.

1. Read each copy separately with `importlib.metadata.distributions(path=[site])` using its top-level site directory. Canonicalize names with `packaging.utils.canonicalize_name`. Require one copy of each of the 118 Linux pins and check `Requires-Python`.
2. Start with the project dependencies and the dev and analytics groups in `pyproject.toml`. For each requested package, evaluate `packaging.requirements.Requirement` markers with the empty extra, then once per distinct requested extra. Require every requested extra in `Provides-Extra`. Follow active requirements recursively, including further extras. Reject direct URLs and missing or incompatible versions. Check each declaration before combining results. Count a declaration once by owner and row index, even when its marker matches more than one extra.
3. Separately traverse `uv.lock` from `rei-portfolio` with both groups. Follow `dependencies`, the root's `dev-dependencies` and each requested `optional-dependencies` list. Evaluate platform markers. Compare the reachable pins, the 13 requests for extras (requester, dependency, extra), the seven selected extras, the 12 additional declarations above and all 267 active package pairs. The SHA-256 for sorted unique pairs was `2cd769bb6f1aab7b2164f69d5d7b30afe44536408f47f322386654699bf5afae`. Encode each as canonical parent, tab, canonical dependency and LF in UTF-8. Include the project root.
4. Include inactive marker branches for the full lock comparison. Resolve CycloneDX references to names. All 271 pairs matched the [inventory](evidence/7b20d84/python.cdx.json). Linux omits the `tzdata` dependencies of agate, astral and pandas and the `colorama` dependency of pytest. Keep `colorama` because dbt-common, halo and log-symbols require it. Both fresh [offline exports](../ci/replay.py) of the unchanged project and lock inputs matched the retained normalized SBOM SHA-256 `1cb32e3a2279cfe4d9fbdc49095ff6f9ed885d723b76133d9ab7bfcfed1c4f1d`.

**Failure controls.** In memory only, replace one extra's version constraint at a time with `!=` followed by the installed version. Preserve the marker and name. All 12 substitutions per copy passed the base checks and preserved the package pairs. The extended comparison rejected every one. Removing just the `google-auth[pyopenssl]` declaration for `cryptography` also preserved all 267 pairs. Comparing the selected declarations against the lock detected the omission. Neither exercise changes the original file conflicts or establishes the origin of the installed bytes.

## Decision and next evidence

Keep the original environment and its failed results available. The trial shows that separate roots can avoid overwriting files. The delivery lead recommends evaluating the metadata placement trial with the independent verifier because it preserves the payloads and supports both package tools. Keep the current installation unchanged pending that review. Before adoption, independently verify the archive inputs, path resolution, inventory, actual builder and exact target artifact. A path file can change import precedence, so any additional path, executable line or unreviewed write access must block reliance. Keep [T045 and the T039 handoff](../DELIVERY.md#release-evidence-and-blockers) open.
