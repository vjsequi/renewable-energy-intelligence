# Rebuilding halo and checking its build dependencies

**T045 · ST-10A and ST-10C · 22 December 2026 · HOLD.** The delivery lead reproduced the wheel bytes for the [source-only halo 0.0.31 pin](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/uv.lock#L785) at [937b9ff](https://github.com/vjsequi/renewable-energy-intelligence/commit/937b9ffc2dc85bd961f1033fe5a4d442b181c08a). The [21 December advisory results](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/ops/evidence/7b20d84/advisories.json#L602) list setuptools 84.2.1 as the build tool. Its wheel bundles 12 more distributions. Eleven exact versions lack separate entries in those results. This is a coverage gap. No new advisory lookup or independent review took place.

## Why the two cached wheels differed

The [original comparison](../../../ops/toolchain-checks.md#reproduce-both-full-installations) found equal installed contents but different wheel hashes. The two cached ZIPs and all 15 trial outputs differed only in the date and time fields of the local and central ZIP headers. To check this, compare copies in memory after masking those four bytes in each header. Keep the original hashes and compare the unmodified wheels for reproducibility.

| Trial on Linux | Observation |
| --- | --- |
| Original cached wheels | SHA-256 `aeebb3a9e514fa827cbd326789d206d6e1495d17880df9a9c2f9bcc4bde3d647` and `e5c7a2ccd84ca75122a8b22b0814ca2cd15c0ba411704ed854032975e627e5e4` |
| Different input timestamps, no fixed clock | The two wheels differed in each of three runs. |
| Same inputs with `SOURCE_DATE_EPOCH=1797937194` | All six builds produced 11,335 bytes with SHA-256 `395ab209a27b76bd207618fb8d06d53ad50eccf02e1a7557aa60dc96721eba6b`. |
| Advance that setting by two seconds | All three builds produced SHA-256 `4fbfe656e437ea4bdd2dec38e358c288142eedc61160f349610937c090a82a28`. All ten member names, contents and modes still matched. |

**Recommendation.** Record the reviewed source commit time with the build inputs. Set it explicitly for this build and pin the resulting wheel separately. The lock covers the original source archive, whose bytes were unavailable here. The local wheel digest applies only to this experiment. Keep the two original [dbt ownership conflicts](../../../ops/dbt-ownership.md#finding) open.

## Reproduce the comparison

1. Work in a disposable offline environment with no credentials or release rights. Use the [Linux CPython 3.12.14 pin](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/ci/replay.py#L27), zlib 1.3.2, UTC, C locale and umask 077. Use new private source, backend, output, home and temporary directories for every build. Leave the caches untouched.
2. Check the saved setuptools wheel against [its digest](https://github.com/vjsequi/renewable-energy-intelligence/blob/937b9ffc2dc85bd961f1033fe5a4d442b181c08a/ops/evidence/7b20d84/advisories.json#L609). Select only the root distribution's RECORD for the outer check. An initial search found 13 records and stopped. The corrected check verified all 347 hashed members and the empty self row. Reject duplicate, nonregular or unsafe entries. Review the build code and copy the verified files to the backend directory.
3. From each expanded halo source tree omit generated `build/` and `halo.egg-info/`. Reject links. Compare the remaining 13 regular files in mode 0600. Map their relative POSIX names to lowercase SHA-256 hex strings. Hash `json.dumps(mapping, sort_keys=True, separators=(",", ":")).encode()` without a newline. Both inputs gave `02398b81667953f80a3a7ba3fabca10f5c71539222e454a7c4e5325bdf40b512`.
4. Set modification times on the disposable source copies to Unix seconds 1609459200 and 1704067200 respectively. From each source directory start a clean `python -I -S -B` process with an empty search path for executables. Deny socket and child process operations. Prepend the private backend directory to `sys.path`. Call `setuptools.build_meta.__legacy__.build_wheel` with the absolute output directory. Run once without `SOURCE_DATE_EPOCH` and once with it set to the commit time from `git show -s --format=%ct 937b9ffc2dc85bd961f1033fe5a4d442b181c08a`. Repeat the first input with that time plus two seconds.
5. Check each wheel's complete membership, Unix modes, nine SHA-256 and size claims, and empty RECORD self row before comparing raw files. The two caches and all trial processes shared a host. The Python audit hook limited process actions in this exercise. Host isolation remains unverified.

## Build tool inventory

Read each embedded METADATA and RECORD under `setuptools/_vendor/` as data. Normalize distribution names by lowercasing and replacing each run of dots, underscores or hyphens with one hyphen. Compare exact versions to the saved 119 application pins. A dash indicates an absent name. The last column counts distinct module files still loaded at the end of the measured build.

| Embedded distribution | In tool | In application audit | Files verified by nested hash and size | Loaded paths |
| --- | ---: | ---: | ---: | ---: |
| autocommand | 2.2.2 | — | 12 | 0 |
| backports-tarfile | 1.2.0 | — | 11 | 0 |
| importlib-metadata | 8.7.1 | 8.9.0 | 20 | 0 |
| jaraco-context | 6.1.0 | — | 8 | 1 |
| jaraco-functools | 4.4.0 | — | 9 | 1 |
| jaraco-text | 4.0.0 | — | 13 | 1 |
| more-itertools | 10.8.0 | 10.8.0 | 12 | 3 |
| packaging | 26.3 | 26.4 | 30 | 15 |
| platformdirs | 4.4.0 | 4.16.0 | 14 | 0 |
| tomli | 2.4.0 | — | 10 | 0 |
| wheel | 0.46.3 | — | 20 | 2 |
| zipp | 3.23.0 | 4.1.2 | 13 | 0 |

The 172 verified files, 12 RECORD self rows and one empty `.lock` account for all 185 embedded files. The nested wheel 0.46.3 RECORD also names `bin/wheel`, which is absent from the outer archive. Keep the discrepancy open for supplier review. The outer RECORD covers all files present.

**Observation retest.** The first probe returned zero paths because the build changed `sys.argv`. Save the absolute backend root before invoking the build. Immediately afterward, collect distinct `__file__` paths in `sys.modules` under that root and match embedded paths to their RECORD owners. Five corrected builds each showed 116 helper files, including 23 paths from six embedded distributions. Five of those six versions lack exact matches. An additional `importlib.metadata` comparison reproduced every table row. A zero count cannot exclude earlier use or establish what the original builder loaded.

## Repository regression

The delivery lead ran 152 tests on [1ee6cee](https://github.com/vjsequi/renewable-energy-intelligence/commit/1ee6ceed9b7cd95af3b4f1f77f03c881ecb611f5) with the evidence edits. All passed with no skips. Their names match a subset of the 443 tests at [937b9ff](../../../ops/validation.md#warehouse-column-regression). The wheel experiments ran separately.

Use the [offline environment](../../../ops/validation.md#integrated-source-regression) and Bash with a fresh private scratch directory outside the checkout. This focused selection has its own count and digest.

~~~bash
python -I -B -m pytest -q -rs -p no:cacheprovider --basetemp="${scratch:?}/tmp" \
  --junitxml="$scratch/result.xml" tests/build_review tests/security_review \
  tests/contract/test_{release_reports,release_rehearsal,provenance,evidence_packet,offline_build}.py
~~~

Apply the [JUnit comparison](stage-5-handoff.md#repeat-either-selection) to this result with count 152 and sorted test name digest `85e2649a7f1031255c7728316de9491cfb7e75292f07b5db87ccb5ac548e5946`. Keep both original handoff selections intact.

**Next evidence.** The release maintainer must authenticate the source archive and tool, explain the absent launcher and include the complete build inventory in the review. The independent verifier must repeat the build and assess current advisory coverage for the exact inputs, including embedded copies. The existing [application SBOM](../../../ops/evidence/7b20d84/python.cdx.json), [developer case map](stage-5-handoff.md) and [release hold](../../../ops/release.md#independent-verification-record-for-t045) remain in place.
