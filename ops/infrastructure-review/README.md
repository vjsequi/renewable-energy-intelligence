# Madrid pilot infrastructure and cost review

**Stage 5 developer review · 21 December 2026 · simulated inputs only**

Keep the six-site pilot on direct reads. The Terraform foundation passes local
checks, but effective IAM, regional service compatibility, expiry, recovery,
pricing and all six scanner findings remain open. No project, credentials,
live collection, deployed service, paid trial or approval was used. The
[owner](../../specs/001-portfolio-operations/stage-4.md) retains stage decisions.
The platform owner and independent security reviewer still need to supply
evidence for the [risk register](../../specs/001-portfolio-operations/security/risk-register.md).

This review starts at `3c185a920873b1d203d08df3018f22a26e420e86`. Its Terraform
directory, site list, delivery settings, identity file and capacity traces match
[the earlier candidate](../evidence/7b20d84/README.md). That candidate's
manifest covers its original export only. This review changes no deployment
input, decision, finding disposition or dependency.

## What drives the estimate

[C23 and C26](../../specs/001-portfolio-operations/test-plan.md) compare
identical direct and cache workloads. The [six recorded runs](../capacity.json)
each span one **virtual** hour. The [driver](../../tests/load/portfolio.py)
counts dashboard, chat and MCP page reads, corrections, probes and reconnects.
The pilot includes 55 corrections in addition to 72 scheduled reports.
The larger runs include one correction beyond 6,000 reports.

| Sites / viewers | Reports | Reads and direct builds | Cache builds | Reads reused | Reuse |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6 / 10 | 127 | 2,956 | 253 | 2,703 | 91.44% |
| 500 / 500 | 6,001 | 123,564 | 120,009 | 3,555 | 2.88% |
| 500 / 550 | 6,001 | 137,774 | 120,249 | 17,525 | 12.72% |

**Illustrative EUR subtotals.** All prices in [sample.json](sample.json) are
invented inputs for sensitivity testing. No current Madrid SKU, free allowance
or bill has been verified. The cache columns for six sites are hypothetical.
Terraform rejects a pilot cache. Scale runs and finite trials use isolated
synthetic inputs with no supplier calls.

| Workload | Direct | Cache | Interpretation |
| --- | ---: | ---: | --- |
| 6 / 10, pilot month | €5.66 | €0.88 | 32 active hours, continuous intake. Supplier price missing. |
| 6 / 10, one-hour trial | €0.173 | €0.024 | One trace plus attributed storage |
| 500 / 500, one-hour trial | €7.24 | €7.88 | Limited scope reuse |
| 500 / 550, one-hour trial | €8.07 | €7.93 | More shared scopes |
| 6 / 10, sustained month | €124.69 | €16.94 | 720 active hours |
| 500 / 500, sustained month | €5,213.85 | €5,676.30 | 720 active hours |
| 500 / 550, sustained month | €5,812.97 | €5,713.15 | 720 active hours |

At 500 viewers the model saves €0.20 of queries per active hour while adding
€0.85 of Firestore operations and storage. At 550 viewers reuse saves €1.00
against €0.86 added. This reversal depends on grants, polling and query charges.
Measure document fan-out, equivalent scope sharing and actual query jobs before
choosing the scale path. Preserve the same grant, integrity and deadline checks
on both routes. The [local timing results](../capacity.md) establish neither
managed throughput nor a cost advantage.

The 32-hour direct pilot produces 94,592 reads and 53,600 reports. At an
assumed €6/TiB, 94,592 jobs × 10 MiB ÷ 1,048,576 MiB/TiB costs €5.41.
Doubling the per-job input to 20 MiB raises the subtotal to **€11.08**.
The first scenario crosses the €5 planning warning. The second crosses €5,
€8 and €10. The [alerts](../qualification.md) cannot cap spend. The €10
[R48 target](../../specs/001-portfolio-operations/spec.md) remains unproven.

## Reproduce and change the assumptions

From the repository root with Python 3.12, run the standard-library model.
Use a private copy of the JSON for alternative rates and quantities. A second
input may supply six equivalent paired traces in the recorded format.

```bash
python -I ops/infrastructure-review/cost.py
python -I ops/infrastructure-review/cost.py --capacity ops/capacity.json \
  --assumptions ops/infrastructure-review/sample.json
python -m pytest -q tests/infrastructure_review
```

The JSON report separates `recorded` counters and their input digest from
`assumptions` and projected `rows`. Each usage quantity multiplies the rate
with the same key. Rates are EUR per named unit. Use `null` or omit an unknown
rate. A positive quantity without a price appears in `missing_rates`, leaves
the charge and `modeled_total_eur` null and contributes nothing to the explicitly
partial `priced_subtotal_eur`. A zero rate is an explicit assumption. Totals
round to six decimal places after summing line items. The pilot's
`weather_month` remains unknown even though the sourcing target is €0.

| Component | Conversion from observations to assumed billing units |
| --- | --- |
| Workload | Repeat a recorded trace once per active hour, including its unusually heavy correction burst. In the simulated pilot's remaining 688 hours, allow 12 reports per site per hour and 300 evidence bytes per report. No idle viewer requests. |
| BigQuery | One on-demand job per projection build, 10 MiB billed per job in the example. Replace both factors for grouped requests, table minimums, rounding, result-cache hits and actual billed bytes. The local 4,096-byte per-site allowance is a budget proxy. |
| Firestore | Two reads per cache request. Each build writes a pointer, build and part. Two documents expire. Allow 2 KiB per build for 24 hours. Physical retention here is independent of permission and freshness deadlines. |
| Cloud Run and logs | One request per successful page or report. Allow 0.02 vCPU-seconds, 0.01 GiB-seconds and 512 technical log bytes per request. Local CPU and elapsed seconds measure the fixture only. Egress uses serialized response bytes. |
| Pub/Sub | 1 KiB modeled per report, once to publish, once for changes, twice at the export rate. Include one two-day retained volume. Check actual envelopes, batching, minimums and additional retained subscription copies separately. |
| Storage | Raw and archive bytes use the modeled message size. Evidence uses observed serialized bytes plus idle reports. Attribute 13 months of raw and evidence storage, seven days of archive, 12 archive object writes per hour. Use GiB-months on a 30-day basis. These are lifetime charges per new cohort, equivalent to steady-state costs under repetition. A trial includes later storage. |

**Before any spend decision**, obtain dated regional unit prices, currency and
tax basis, tiers, minimums, credits, free quota sharing and supplier rights.
Reconcile Cloud Billing by project, service and environment with actual job,
document, CPU, ingress, egress, storage and logging meters. Price the missing
work separately, including progress and acknowledgement traffic, retries,
identity checks, denied requests, background dbt builds, weather processing,
reconciliation, evidence operations, indexes, backups, logs beyond ingestion,
monitoring, secrets, scheduling, build artifacts and recovery. No subtotal
claims to include that work. Establish a separate limit for any authorized
trial, enforce admission and byte limits before execution and retain failed
measurements alongside successes.

## Terraform readiness

The [operations contract](../../specs/001-portfolio-operations/contracts/operations.md)
and [access matrix](../../specs/001-portfolio-operations/security/access-control-matrix.md)
govern the follow-up checks. Each row describes evidence needed before reliance.

| Area | Configured or exercised locally | Remaining evidence |
| --- | --- | --- |
| Project and state | [Variables](../../terraform/variables.tf) permit test and pilot only. The [GCS backend](../../terraform/backend.tf) is partial. | Distinct projects, restricted versioned state buckets and prefixes, verified APIs, service agent, organization policies and independent plan review. A project ID syntax check cannot prove isolation. |
| Regional compatibility | [Settings](../delivery.yaml) select Madrid `europe-southwest1`. Both [topics](../../terraform/delivery.tf) restrict persistence and transit. Raw and replay datasets, replay bucket and optional test Firestore share the region. | Verify regional Pub/Sub endpoints and successful metadata-preserving BigQuery and Avro exports with transit enforcement. Check Firestore Native named database and TTL support in test, Cloud Run, Scheduler, logging destinations, keys, data residency and private egress. A provider region alone cannot pin client traffic. No automatic regional failover is demonstrated. |
| Identities | [Accounts](../../terraform/main.tf) separate six site senders and five workloads. [Bindings](../../terraform/access.tf) grant only intake publication, separate monitor and changes consumption, one table writer and one archive creator. The Pub/Sub agent can mint tokens on the two export accounts. | Prove effective inherited, owner and impersonation rights, service-account attachment and denial of direct sender access and all foreign-site pairs. Test each destination writer against the other store. Review `projectOwners` access on both datasets. Configure authenticated invocation, separate model, reader, audit, expiry and recovery duties only after authorization. No path to plant control. |
| Retention | [Storage](../../terraform/storage.tf) sets a 400-day raw partition backstop, 48-hour replay table defaults and BigQuery time travel, seven-day archive lifecycle with soft delete disabled and optional cache TTL on builds and parts. | Enforce earliest original receipt plus 13 calendar months or shorter source rights. A 400-day partition rule can run late. A retry or restore cannot reset expiry. Enforce 30-day technical log limits. Inventory derivatives, tokens, caches, audit, time travel, fail-safe and backups. Verify denial at expiry and disposal in each store. Reject incompatible source terms before ingestion. |
| Recovery | Topics and acknowledged subscriptions retain 48 hours for a 24-hour replay. [C24](../recovery.md) recovered 1,730 attempts into 1,728 slots and 432.25 MWh. An omitted archive attempt held reconciliation. | Restore into isolation, compare the independently closed intake with all delivery paths, check original versions, rights and grants, rebuild summaries and verify coverage and histories before a reviewed switch. Retain the last verified pointer for rollback. Time detection through reviewed resumption against one hour. The 55/61-minute examples classify simulated times only. |

The archive batches for up to 60 seconds with a 120-second acknowledgement
deadline. Keep it outside R7's 60-second serving path. Verify warehouse visibility,
monitor progress and rendered results independently. A missing close means
**Delayed**. If order or proven silence cannot meet R7 and R9, revisit ADR-0004.
The [delivery foundation](../../terraform/README.md) does not provision the full
application, protected evidence writer, scheduled workers or distributed monitor.

## Six open Checkov results

[Checkov 3.4.15](../evidence/7b20d84/terraform.json) reproduced eight passes and
six failures across 25 scanned resources with zero skips or parsing errors.
No rule was suppressed. The four key findings compare a scanner expectation
to CTRL-08's Google-managed encryption choice. They do not establish plaintext
storage. The security reviewer must confirm applicability and effective key
custody, reopening the decision if classification or supplier obligations change.

| Finding | Target | Verification still due |
| --- | --- | --- |
| CKV_GCP_83 | `google_pubsub_topic.events` | Check effective encryption and policy on both topics. One declaration generated one finding. |
| CKV_GCP_81 | `google_bigquery_dataset.zone["raw"]` | Check raw dataset defaults and actual table encryption. |
| CKV_GCP_81 | `google_bigquery_dataset.zone["replay"]` | Check isolated restore defaults and recreated tables separately. |
| CKV_GCP_80 | `google_bigquery_table.receipts` | Confirm effective table key and export compatibility. |
| CKV_GCP_62 | `google_storage_bucket.archive` | No bucket logging destination. Platform owner to show protected read, write, delete and denial evidence, including restricted audit access and compliant retention. Remediate missing coverage and retest. |
| CKV_GCP_78 | `google_storage_bucket.archive` | Versioning absent. Prove create-only rights, deny overwrite and delete, detect loss and recover from retained receipts. Assess any additional copies against noncurrent-version expiry and rights before changing policy. |

### What the resource count covers

The [retained Checkov report](../evidence/7b20d84/terraform.json) counts 25 resources. Compare the eight Terraform files at [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e) with the report by path, line range and resource address.

| Terraform file | Managed blocks | Static count | Passed rows | Failed rows |
| --- | ---: | ---: | ---: | ---: |
| `access.tf` | 7 | 8 | 3 | 0 |
| `delivery.tf` | 4 | 5 | 0 | 1 |
| `main.tf` | 2 | 6 | 0 | 0 |
| `storage.tf` | 5 | 6 | 5 | 5 |
| Four remaining files | 0 | 0 | 0 | 0 |

Expanding only the literal `for_each` collections at lines 20, 72, 37 and 3 respectively accounts for the increase from 18 to 25. Count indirect and conditional declarations once. Checkov 3.4.15 counts distinct graph path and resource pairs. Its report omits the full list, so this arithmetic cannot confirm exact membership or the deployed instance count.

The 14 result rows cover eight addresses from seven blocks. Eleven blocks have no direct result, including both service accounts, four IAM blocks, three subscriptions and two conditional Firestore blocks. An absent row establishes neither a skipped scan nor a successful check. Keep the [pilot assertions](../../tests/infrastructure_review/pilot_review.tftest.hcl) as separate evidence. The [pilot identity retest](#pilot-identity-retest) covers extra accounts and subscriber grants.

### Developer checks

Use a fresh checkout, a preinstalled TFLint Google ruleset 0.41.0 and an offline
Terraform provider mirror containing the locked Google 8.12.0 package. Set
`TF_CLI_CONFIG_FILE` to that private mirror configuration without direct
fallback. No cloud credentials or backend configuration are needed.

```bash
export CHECKPOINT_DISABLE=1 CKV_SKIP_UPDATE_CHECK=true AWS_EC2_METADATA_DISABLED=true
terraform -chdir=terraform init -backend=false -input=false -lockfile=readonly
terraform -chdir=terraform fmt -check -recursive
terraform -chdir=terraform validate
(cd terraform && tflint)
terraform -chdir=terraform test
checkov -d terraform --framework terraform --skip-download --download-external-modules false -o json
```

In the original run, Terraform 1.17.3 formatting and validation, TFLint 0.66.0 and all eight
[mock plans](../../terraform/tests/foundation.tftest.hcl) passed. Checkov exited
1 with the six failures above. Mirror initialization reported an unauthenticated
package. SHA-256 values of Terraform, the installed provider, TFLint, the Google
ruleset, provider lock and retained scan matched the [earlier developer
manifest](../evidence/7b20d84/manifest.json). This consistency check does not
authenticate a new release. Independent verification and dispositions remain open.

All 11 initial model checks failed before the CLI existed. Follow-up tests
exposed missing trace provenance in the output and allowed zero job count or
size. After correcting both, all 15 [focused tests](../../tests/infrastructure_review/test_cost.py)
passed offline. T045 and the dependent T039 handoff remain open.

## Export and retention retest

**22 December 2026 · [9903650](https://github.com/vjsequi/renewable-energy-intelligence/commit/99036501c7b0a39b2fa9c9b54531a5b794688430) · T045 and T039 · Developer evidence · HOLD.** The previous tests checked the archive writer's permissions and the destination binding separately. An export could read the progress topic instead of the receipts topic while every assertion still passed. A seven-day deletion rule could also match an unrelated prefix and leave all receipt objects outside the rule.

The delivery lead changed only the [mock tests](https://github.com/vjsequi/renewable-energy-intelligence/blob/99036501c7b0a39b2fa9c9b54531a5b794688430/terraform/tests/foundation.tftest.hcl) and their instructions. All nine runs passed on the unchanged resource configuration. The six valid mock plans proposed 31 additions each except the cache experiment with 34. No changes to existing objects or deletions appeared. The three invalid cases passed by rejecting their inputs. A failed variable check can still produce partial plan data. Use each test's verdict, never a resource count alone.

### Reproduce the eleven counterexamples

Use private copies of [cc4e5f7](https://github.com/vjsequi/renewable-energy-intelligence/commit/cc4e5f723b2aa1bf04723aba9ded4a5b8ba6fbb6) containing the tracked `terraform` directory, `ops/delivery.yaml`, `ops/identity.yaml` and `config/sites.yaml`. Follow the [offline procedure](#developer-checks) above. Use a fresh copy for each individual change below, retaining the mock provider, plan mode and original lock. Run `terraform -chdir=terraform test -no-color`. Repeat with only `terraform/tests/foundation.tftest.hcl` replaced by the file at `9903650`. Never apply these fixtures.

| Single change in a disposable input | Expected failing run |
| --- | --- |
| Point the archive subscription to the progress topic. | `restricted_destinations` |
| Use the warehouse account as the archive subscription writer. | `restricted_destinations` |
| Set the archive subscription destination to `rei-synthetic-test-unused`. | `restricted_destinations` |
| Replace the archive binding's role reference with `projects/rei-synthetic-test/roles/unassigned`. | `restricted_destinations` |
| Repeat the previous substitution on the receipt table binding alone. | `restricted_destinations` |
| Set `retention_seconds` to 259200 in the delivery settings. | `pilot_storage_contract` |
| Set dataset `max_time_travel_hours` to 72. | `pilot_storage_contract` |
| Add `matches_prefix = ["unrelated/"]` to the archive lifecycle condition. | `pilot_storage_contract` |
| Set the condition's `with_state` to `ARCHIVED`. | `pilot_storage_contract` |
| Enable versioning on the archive bucket. | `pilot_storage_contract` |
| Set the topics' `kms_key_name` to `projects/rei-synthetic-test/locations/europe-southwest1/keyRings/fixture/cryptoKeys/unused`. | `pilot_storage_contract` |

All eleven inputs passed the old suite. Each produced one assertion failure in the expected run with the revised tests. The first revision still missed `ARCHIVED` because the provider leaves an omitted selector unknown during planning. A test-only default of `ANY` supplies that missing value. The explicit selector took precedence on retest. This demonstrates how the mock evaluates the rule. Verify the deployed selector and actual object expiry separately.

### Compare the scanner and plan results

Terraform 1.17.3 format and validation, TFLint 0.66.0 with Google 0.41.0 and the nine mock runs passed. Checkov 3.4.15 still exited 1 on this revision. The [comparison](../security-review/reconcile.py) matched the [retained report](../evidence/7b20d84/terraform.json) by check, resource, rule, source location and multiplicity. There were eight passes, six failures, no skips and no parse errors across 25 resources. No rules were suppressed.

Repeating the same static scan on five of the eleven fixtures showed why both kinds of checks matter. Compare rule and resource pairs on these modified files because the line numbers can change.

| Fixture | Checkov result | Implication |
| --- | --- | --- |
| Progress topic sent to the archive, unrelated prefix, or archived objects only, tested separately | Each retained the same eight passes and six failures. | A stable scan can miss lost receipts or delayed deletion. Retain routing tests and [membership reconciliation](../recovery.md). |
| Bucket versioning enabled | Nine passes, five failures. CKV_GCP_78 passed. | Any noncurrent copies would also need expiry, recovery and source-rights verification. |
| Synthetic topic key reference | Nine passes, five failures. CKV_GCP_83 passed. | The rule checks for a key name. The fixture supplied a string and no actual key. A change in custody requires review against [CTRL-08](../../specs/001-portfolio-operations/contracts/operations.md#identity-and-evidence). |

CKV_GCP_80, CKV_GCP_81 and CKV_GCP_83 in this local scanner inspect KMS key references. The platform owner must demonstrate actual encryption separately. CKV_GCP_62 checks a bucket logging destination. The code declares none. Before reliance, require protected read, write, deletion and denial records, separate reviewer access, appropriate expiry and proof of delivery. The independent security reviewer owns applicability and retest. Keep every finding open. The release maintainer must supply evidence for the exact build.

The [cost model](cost.py) reproduced the 32-hour pilot subtotals of €5.66 direct and €0.88 for a hypothetical cache. No resource settings or cost assumptions changed. Additional logging, key management or retained versions would require revised estimates. Weather charges and the total remain unknown.

## Pilot access and recovery supplement

**22 December 2026 · ST-07D, ST-08A/B, ST-09D and ST-10A/C · Developer retest at [a55de2c](https://github.com/vjsequi/renewable-energy-intelligence/commit/a55de2cbc420debf0fc904c2bf3f1c7d90d3764e).** The nine original mock tests accepted 16 isolated configuration errors. Several checks exercised only the test environment. A pilot archive writer could gain object deletion rights in a modified plan without a test failure. The frozen configuration itself grants only bucket metadata access and object creation.

The infrastructure lead added a [pilot plan](../../tests/infrastructure_review/pilot_review.tftest.hcl) outside the frozen export. Each modified copy now fails exactly one intended assertion. The unchanged configuration passes all ten mock runs including the supplement. The mock supplies distinct computed identities and a zero placeholder for omitted whole-table expiry. Explicit expiry still failed. No resource, IAM or retention changes were made.

| Change one input at a time in an isolated copy | Expected pilot failure |
| --- | --- |
| Add object delete to the pilot archive writer, substitute the object admin role or change the service agent to project number 987654321000. | Writer permissions or delegated binding |
| Switch daily partitions to monthly, shorten the pilot backstop to 30 days, add a one-day raw dataset default or set table expiry to 1830297600000 ms. | Raw receipt retention |
| Set the default event-based hold, change bucket deletion policy to DELETE or enable force destroy in the pilot. | Bucket protection |
| Set pilot archive subscription TTL to 2678400s, send progress to the archive, send receipts to the monitor, disable archive metadata, use the warehouse writer on the archive or send receipts to the replay dataset. | Subscription lifetime, route, metadata or export identity |

The delivery lead also [replayed a lost original](../../tests/infrastructure_review/test_pilot_recovery.py) with a duplicate retry keeping the count constant. Archive-only loss and loss across all three exports both failed reconciliation against independently confirmed IDs. After restoring the original fixture bytes, the first source limit withheld both attempts at exactly four hours. The unaffected generation reading remained eligible. Three isolated changes reproduced the failure modes. Trusting warehouse membership missed common loss. Using the later deadline or accepting an attempt at expiry broke both examples. The caller still has to establish complete membership before calling the [eligibility filter](../../services/intake/replay.py).

### Repeat the supplement

Use a private scratch directory in `scratch`, an isolated offline Python environment and the [offline mirror](#developer-checks) with a previously initialized, backend-disabled Terraform data directory in `TF_DATA_DIR`. Run from the evidence checkout with no cloud credentials. The extra plan and its comparator run only in the temporary copy. The original nine-run result and the frozen T039 selection remain unchanged.

~~~bash
set -euo pipefail
umask 077
revision=a55de2cbc420debf0fc904c2bf3f1c7d90d3764e
review=87c046860e9bacb8fec3fb98d0a16f3a14bc1b45
trial=$(mktemp -d "${scratch:?}/pilot-review.XXXXXXXX")
git archive "$revision" | tar -x -C "$trial"
git show "$review:tests/infrastructure_review/pilot_review.tftest.hcl" > "$trial/terraform/tests/pilot_review.tftest.hcl"
git show "$review:tests/infrastructure_review/test_pilot_recovery.py" > "$trial/tests/infrastructure_review/test_pilot_recovery.py"
git show "$review:ops/infrastructure-review/check_pilot_plan.py" > "$trial/check_pilot_plan.py"
cd "$trial"
export CHECKPOINT_DISABLE=1 TF_INPUT=0
terraform -chdir=terraform fmt -check -recursive
terraform -chdir=terraform test -no-color
terraform -chdir=terraform test -filter=tests/pilot_review.tftest.hcl -json -verbose |
    python -I -S -B check_pilot_plan.py
python -I -B -m pytest -q -p no:cacheprovider tests/infrastructure_review/test_pilot_recovery.py \
    tests/contract/test_replay.py tests/integration/test_recovery.py
~~~

Terraform 1.17.3 formatting passed. The repeat produced ten passing Terraform runs and ten passing Python cases. The first scratch archive comparison included local owner and umask metadata. Checking the 51 files under `terraform`, `ops` and `config` by relative path, content and executable bit confirmed the same inputs. Check the original tar digest separately with the [frozen manifest](../evidence/a55de2c/README.md#compare-offline).

### Pilot identity retest

**22 December 2026 · ST-01B, ST-08B and ST-10A · Developer evidence.** With the Terraform inputs from a55de2c, the [earlier supplement](https://github.com/vjsequi/renewable-energy-intelligence/blob/95bd9897102135119ddf02e8a6bc698e674df455/tests/infrastructure_review/pilot_review.tftest.hcl) passed all ten mock plans on **each** of the nine changes below. The tests checked identities one at a time. An extra account could satisfy every naming rule.

Repeat the [supplement](#repeat-the-supplement) in a fresh directory for each change. For the earlier run use the earlier test file and omit the separate inventory check. Both versions use the same nine foundation plans. Change only the named inputs in the scratch export. Keep verbose output private and use `pipefail` so a failed Terraform process cannot produce a passing comparison.

| Change in the synthetic pilot | Planned resources | First rejection at [87c0468](https://github.com/vjsequi/renewable-energy-intelligence/commit/87c046860e9bacb8fec3fb98d0a16f3a14bc1b45) |
| --- | ---: | --- |
| Add `diagnostics` to the workload set in `main.tf` | 32 | Workload membership |
| Add `S04 = "sender-s04"` to the pilot sender resource keys, or omit S03 | 32 or 30 | Sender membership |
| Change the pilot sender project to `rei-synthetic-test`, reuse the intake account ID for W01, or swap S01 and S02 in `ops/identity.yaml` | 31 each | Sender project or site binding |
| Add a pilot-only `diagnostics` consumer for receipts in `delivery.tf` with a unique subscription suffix in `ops/delivery.yaml`. Repeat with the new grant filtered out of `access.tf` | 33 or 32 | Subscriber scope |
| Declare a separate `google_service_account.diagnostics` with account ID `rei-pilot-diagnostics` | 32 | Full plan inventory |

The [pilot assertions](../../tests/infrastructure_review/pilot_review.tftest.hcl) now require six named senders, the five reviewed workloads and the two consumer subscriptions and grants. Each of the first eight trials failed only the pilot run. The separate account still passed all ten plans. The [inventory check](check_pilot_plan.py) rejected it because the new address falls outside the reviewed 31. Conversely, the three changes with 31 resources passed address comparison on the old plan streams. Keep both checks together.

The clean retest passed formatting, validation, TFLint, ten mock plans, the inventory check and ten Python recovery cases. The mirror reported an unauthenticated installation. The tool, provider, ruleset and lock digests matched the [retained inputs](../evidence/a55de2c/manifest.json). The 31 expected creates describe a fresh synthetic plan. Checkov's [25-resource static count](#what-the-resource-count-covers) uses a different basis. No permissions changed. These tests cannot show inherited grants, enforce runtime isolation or close the six findings.

### Outstanding storage evidence

- **CKV_GCP_62** remains open. The module has no bucket logging destination. The platform owner should first establish whether existing restricted audit collection can capture successful and denied object operations. Test create, read, overwrite and delete against unique synthetic objects, correlate identity, outcome, time and object generation, verify reviewer-only access and check expiry without copying payloads. If coverage is absent, design a separate restricted destination and retest. The local application journal cannot supply those records.
- **CKV_GCP_78** remains open. The platform owner should prove effective create-only access including inherited grants, denied overwrite and deletion, loss detection, and repair from authorized receipts inside the replay window. A seven-day lifecycle rule cannot prove physical deletion or compliance with shorter source limits. Verify all copies and restored data against the expiry manifest before considering additional versions. Enabling versioning without a verified expiry path could extend retention. Cloud tests require separate authorization. The independent security reviewer owns both dispositions.
