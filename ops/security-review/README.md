# Stage 5 security reconciliation

**T045 and T039 remain blocked.** On 21 December 2026 Codex repeated five developer scans on the isolated source export. The results match the [packet](../evidence/7b20d84/README.md), including the failures. The release maintainer still needs a protected source review, authenticated builder and target, independently verified reports and dispositions, and a separate release authority. No deployment exists. The project owner is vjsequi. Independent reviewer, renewed risk decisions and stage acceptance are pending.

## Evidence by revision

| Revision | Scope |
| --- | --- |
| `52735b37c0f2664c18dd86f28244e0b18a15d8e6` | Original 11 Ruff security findings reproduced. Three S607 launches selected dbt through the executable search path in `simulator/demo.py:111`, `live.py:324` and `portfolio.py:223`. The [release record](../release.md#failures-and-retest) also retains the original false inventory acceptance. |
| `9c0a58652103130f167acd0f24d66c28fa30cb01` | Implementation named by the [37-case index](../validation.md#security-case-index). The launcher now selects the running interpreter and a fixed offline dbt entry point. The release comparator recomputes inventory and binds builder and target. Eight Ruff findings remained. |
| `7b20d847eb271fa5419cb16ff5509d2c4a37ee89` | **Only candidate.** Git 2.56.1 exported 140 files, SHA-256 `302fc8b9bee9bdd6a2ba42b847b00d80aeb83c50ce31ee801242fec20e976c9c`. Relative to the implementation, the export adds six operations records. Runtime, locks, Terraform and the separate test tree are unchanged. The tar digest changed. |
| `3c185a920873b1d203d08df3018f22a26e420e86` | Follow-up record containing the detached manifest, six reports, packet checker and its tests. The candidate scan excludes these new files. A separate fully redacted Gitleaks rerun on `ops/evidence/7b20d84/` reproduced 12 generic-key matches. See below. |
| `6a37e3b3b407b1b16291c8ffacbb4cf13b5c85de` | Supplemental comparison and ST-01C fixture. From 22:00:42 UTC the 41 targeted Python checks passed in 9.16 seconds, including the launcher, inventory, recovery and missing-report regressions. Local test results only. |

## Case coverage and gaps

The [comparison](reconcile.py) joins the candidate [test plan](../../specs/001-portfolio-operations/security/security-test-plan.md) to the index. All **37 unique IDs** match their SEC and CTRL numbers. All 47 references resolve to 27 distinct files. Thirty-four rows cite at least one of 23 Python files. ST-01E, ST-07A and ST-10A cite only operational records. Each output row retains its original outstanding check. All independent outcomes are **unrun**. The second archive in the procedure below includes tests and specifications for this lookup only.

| Cases | What the references establish and what remains |
| --- | --- |
| ST-01C | The [original test](../../tests/contract/test_intake.py) checks S02 after S01 suspension. The [supplemental fixture](../../tests/security_review/test_suspension.py) saw a 403 for S01 one simulated microsecond after the policy change, 202 for S02, S03 and W01–W03, then six 503 responses with no new publication on loss of verification. The clock step selects the next request. Actual revocation latency and issued-token behavior remain unmeasured. |
| ST-01E, ST-07A/D, ST-10D | Preserve the [incomplete archive and 61-minute miss](../recovery.md), [load trace correction](../capacity.md) and [alert exercise](../qualification.md). The injected advisory held a fixture. A human tabletop, timed restoration including approval, real cost and independently verified fallback digest are absent. |
| ST-08A/B, ST-09D | Mock roles and local expiry exercises leave effective encryption, access logging, grant boundaries and deletion of every retained copy unverified. The six policy failures below remain open. |
| ST-10A–C | The index predates the SBOM and detailed scans. The packet supplies those developer records. Its substitution and missing-report checks run at the later evidence revision. No authenticated builder, approved source, effective isolation or independently approved exact release artifact is evidenced. |

Aggregate test totals and links alone cannot establish each case's expected and observed behavior, identity, fixture, UTC timeline, duration or restricted evidence reference. Keep the [Stage 6, 7 and 8 records separate](../validation.md#separate-review-records). Follow the [risk register](../../specs/001-portfolio-operations/security/risk-register.md#follow-up-developer-evidence-on-21-december-2026) for ownership. No new risk acceptance is inferred.

## Candidate reruns

The [source report](../evidence/7b20d84/source.json) has eight Ruff 0.17.8 findings. Each matched Bandit 1.9.4 at the same path, line and rule number. All eight remain for application review under RISK-10 before T045 closure. Preserve each location for retest.

| Candidate location | Ruff / Bandit | Developer review |
| --- | --- | --- |
| `clients/dashboard/day.py:126` | S608 / B608 | HTML template. Verify escaping and scoped content. |
| `services/config/release.py:98` | S608 / B608 | Placeholder list for the release insert. Values are bound separately. |
| `services/read/pilot.py:35` | S608 / B608 | Hour or local day selects one of two fixed expressions. Site and time values are bound. |
| `services/read/pilot.py:124` | S608 / B608 | Fixture insert builds placeholders and binds slot values. |
| `simulator/gateways.py:32` | S311 / B311 | Seeded synthetic generation. |
| `simulator/outlook.py:56` | S311 / B311 | Seeded daily sky simulation. |
| `simulator/outlook.py:57` | S311 / B311 | Seeded per-site variation. Keep all three generators out of credential generation. |
| `simulator/site_replay.py:133` | S603 / B603 | Fixed sender under the current interpreter with an empty environment. Confirm process isolation. |

- **Bandit** reproduced four medium and seven low findings across 59 files. The three additional low items are B404 at `analytics/offline.py:4` and `simulator/site_replay.py:7`, plus B603 at `analytics/offline.py:12`. The dbt launcher inherits environment variables. The release maintainer must verify the isolated build environment.
- **ESLint 10.17.0 with eslint-plugin-security 4.2.1** reproduced zero errors and 98 warnings across seven files. Preserve all 97 dynamic-property warnings and one timing warning at `day.js:353`. There are 86 distinct file, rule, line and column combinations. Review allowed keys, scoped data and the public fragment comparison. Repeat revoked-site checks.
- **Checkov 3.4.15** reproduced [eight passes and six failures](../evidence/7b20d84/terraform.json) across 25 resources with zero skips and parse errors. The platform owner must demonstrate replay access audit coverage (CKV_GCP_62, RISK-09) and recovery with timely deletion (CKV_GCP_78, RISK-07/09). The security reviewer must reconcile the pilot's [Google-managed encryption](../../specs/001-portfolio-operations/contracts/operations.md#identity-and-evidence) with CKV_GCP_80 for receipts, CKV_GCP_81 for each raw and replay dataset and CKV_GCP_83 for the topic (RISK-08). No exemption granted.
- **Gitleaks 8.28.0** returned zero [candidate archive and history matches](../evidence/7b20d84/secrets.json) through 62 commits including merge diffs. The later packet's 12 matches are at manifest lines 35 and 44 and ten [module checksum locations](../evidence/7b20d84/README.md#separate-check-of-the-evidence-files). The developer attribution to public verification data awaits independent disposition. No raw matches or ignore rules are included here.
- **Dependencies** remain a dated check. The [21 December PyPI record](../evidence/7b20d84/advisories.json) reports no advisories for 119 pins and the separately listed build helper. No live query was repeated. The Terraform module inventory supplies no current advisory verdict. Recheck upstream tools, binaries and the intended image before reliance.

Keep the hold. After any change, record a new digest, link the original finding, change revision, responsible reviewer and independent retest. Quarantine affected artifacts on a material advisory or lost provenance. Validate any rollback digest and current grants before reuse.

## Extracted files

At `4f646055b4c0014cd28fe1204f48555815861bdf` the comparison checked the archive digest but accepted an extra `.ruff_cache` directory in the extracted tree. The revised check rejects that tree. It requires the same 140 regular files, bytes and 27 directories as the pinned tar, rejects links and unexpected entries, and reads paths relative to open directory handles on Linux. Use a fresh directory and disable the Ruff cache as shown below. Keep all reports outside `candidate/`.

This measures bytes at comparison time. It cannot establish the files present during an earlier scan, authenticate scanner execution or prove build provenance. The hold remains in force.

## Repeat locally

Use a private Bash session in the evidence checkout with Python 3.12, Git 2.56.1, the scanner versions above and a clean, offline environment. Put the project Python first on `PATH`. In the first replay the scanner interpreter lacked pytest. With the project interpreter the procedure reproduced the comparison and all 41 targeted tests passed in 11.16 seconds. Set `ESLINT_CONFIG` to an absolute path for the locally installed plugin's recommended configuration plus the four error rules in [source.json](../evidence/7b20d84/source.json). Keep scanner output private outside the checkout. The byte comparisons use developer values for internal consistency. Independent review needs a trusted manifest pin and separately authenticated scanner origin, versions, execution and scope.

```bash
set -euo pipefail
umask 077
revision=7b20d847eb271fa5419cb16ff5509d2c4a37ee89
pin=0e1dd65fed1aac3c3578e02d83dfc8dd1ffc183fef7cc7b72f56656916579aa0
run=$(mktemp -d)
mkdir "$run/candidate"
git archive --format=tar "$revision" analytics clients collectors config ops services simulator terraform pyproject.toml uv.lock > "$run/source.tar"
python -I ops/evidence/recheck.py ops/evidence/7b20d84/manifest.json "$pin" < "$run/source.tar"
git archive --format=tar "$revision" ops tests specs/001-portfolio-operations/security/security-test-plan.md > "$run/cases.tar"
tar -xf "$run/source.tar" -C "$run/candidate"
gitleaks git --log-opts="--full-history -m $revision" --redact=100 --report-format json --report-path "$run/history.json" .
(
  cd "$run/candidate"
  gitleaks dir --redact=100 --report-format json --report-path "$run/secrets.json" .
  # The three tools with retained failures return 1. Reject other errors.
  files=(analytics clients collectors ops services simulator)
  ruff check "${files[@]}" --no-cache --select S --ignore-noqa --output-format json > "$run/ruff.json" || test $? = 1
  bandit -q -r "${files[@]}" --ignore-nosec -f json -o "$run/bandit.json" || test $? = 1
  eslint -c "${ESLINT_CONFIG:?}" --format json clients/dashboard/*.js > "$run/eslint.json"
  CKV_SKIP_UPDATE_CHECK=true AWS_EC2_METADATA_DISABLED=true checkov -d terraform --framework terraform --skip-download --download-external-modules false -o json > "$run/terraform.json" || test $? = 1
)
python -I ops/security-review/reconcile.py "$run"
python -m pytest -q tests/security_review tests/contract/{test_evidence_packet,test_offline_build,test_provenance,test_controls}.py tests/integration/test_recovery.py
```

A zero comparison exit means the recorded data match, including repeated findings. The script prints the original outstanding checks and **HOLD**. It cannot prove who ran the scanners or when. The [packet verification procedure](../evidence/7b20d84/README.md#verify-the-exact-export) and separate human decisions remain necessary.
