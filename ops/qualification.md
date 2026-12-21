# Source, cost and retention qualification

**21 December 2026 · Stage 5 developer checks.** [Run record](validation.md) · [Business rules](../specs/001-portfolio-operations/contracts/operations.md) · [Terraform foundation](../terraform/README.md)

```bash
pytest -q tests/integration/test_retention.py tests/contract/test_source_inputs.py \
  tests/contract/test_workloads.py tests/contract/test_controls.py tests/contract/test_replay.py
```

## Weather inputs

[Scheduled checks](qualification.py) take the state actually available at each UTC instant. For each site's seven Madrid dates, count the five-minute periods whose midpoint solar elevation exceeds zero. Check the effective primary station and original valid measurements up to 15 minutes old. Solar needs radiation. Wind needs both speed and gust. Require the caller to validate source provenance and supply the as-of forecast usability for the entire next local date plus all required wind planning periods and variables. A missing check consumes its slot. Later information cannot repair the historical qualification record.

- C75 passed exactly 420/700 observations and 160/168 forecasts. Dropping one success on either feed independently failed its target. The thresholds are 60% and 95% before rounding. A missing day or zero denominator cannot qualify a site.
- For each of the six sites, the weeks starting 24 March and 20 October 2026 had 167 and 169 hourly checks respectively. The [test](../tests/integration/test_retention.py) counted four consecutive failures for a missed check, missing variable, old reading and future reading. One absent forecast reduced its own numerator. A 600 W/m² change over ten minutes generated a flag at each solar site without invalidating the observations.
- These are simulated coverage checks. The output always leaves source authorization false. Before live use, record the supplier, terms revision, permissions for derivatives and retention, attribution, locations, licensing cost and actual availability. Retain every attempted check, failure, age, original quality, missing horizon, longest outage, usable daylight sequence and investigated flag. Requalify each affected site after changing a source or location. Do not average sites together.

## Regional compatibility and cost

The checked configuration selects Madrid (`europe-southwest1`). The [mocked plans](../terraform/tests/foundation.tftest.hcl) exercise configuration, retention and scope rules. Confirm current service and endpoint availability, residency, organization policy, effective IAM, export identities, encryption and network paths independently. The six-site pilot defaults to direct reads. The optional Firestore setting belongs to the test environment.

| Monthly planning scenario | Six sites, ten active viewers | 500 sites, 500 active viewers |
| --- | ---: | ---: |
| Five-minute generation reports per 30 days | 51,840 | 4,320,000 |
| Dashboard polls per active hour at 15 seconds | 2,400 | 120,000 |
| Dashboard polls per 30 days at continuous use | 1,728,000 | 86,400,000 |

These are request counts before paging, retries, probes and other channels. For a cost estimate multiply measured units by separately reviewed regional unit prices, applying minimums and tiers. Itemize billed query bytes, reads and writes by store, CPU and memory time, message volume, retained GB-months, logging and network transfer. Include supplier charges. Compare the same [workload](capacity.md) on both routes. Price the pilot, a finite trial and sustained capacity separately. The **€10 monthly pilot target** is a planning assumption. Current prices, actual billed usage and the monthly estimate remain unverified.

The integer-cent alert test emitted €5 exactly at 500 cents and both €8 and €10 on a jump from 500 to 1,200 cents. Later increases above €10 emitted no additional threshold. These alerts cannot cap spend. No billing integration, provider access or paid trial ran.

## Retention and access

C79 and ST-09D used separate writer, reviewer and expiry identities with a SQLite journal and isolated restore. Five **metadata records** represented source, archive, derivative, cache and backup copies under a five-minute supplier limit. After restoring the original seven-row backup at each boundary, only two records remained at five minutes, one at 30 days and none at 13 calendar months. An unauthorized client write failed. The [receipt replay checks](../tests/contract/test_replay.py) also enforce earliest expiry across retries and deny unknown rights. [Workload controls](../tests/contract/test_controls.py) simulate TLS, rotation, revoked versions, identity outage and denied access by unrelated senders.

A journal exercise cannot prove physical deletion from cloud storage. Before resumption, inventory originals, all derivatives, caches, page references, logs, backups and isolated restores against the current rights manifest. Apply the earliest deadline, deny access immediately, verify actual deletion per store and document irreproducible intervals. Rebuild from permitted inputs only. The 400-day warehouse backstop and seven-day archive lifecycle in [delivery settings](delivery.yaml) cannot enforce all shorter limits alone. A reviewer still needs effective IAM, actual key rotation, retention, backup suppression and disposal evidence.
