# Terraform for the simulated pilot

The owner selected Terraform on 21 December 2026. This first increment covers the [H3 delivery path](../specs/001-portfolio-operations/contracts/operations.md) for T010 and T044. It is suitable for local review. There is no running cloud environment in this example.

## What to inspect

| Area | Configuration | Protection and limit |
| --- | --- | --- |
| [Identity](main.tf) and [access](access.tf) | Six independent senders from [the site bindings](../ops/identity.yaml) and five service identities | Senders receive no broker or data grants. Only intake publishes. The Pub/Sub service agent can mint tokens on the two export identities. Custom writer roles bind to one table or one bucket. Runtime invocation grants still require reviewed service identities and images. |
| [Transport](delivery.tf) | Regional storage and transit policy for Madrid. Separate receipt and progress topics. BigQuery and Cloud Storage exports plus change and progress subscriptions. | Retain acknowledged messages for 48 hours for the 24-hour recovery window. The monitor consumes progress and the change worker consumes receipts. Joining those signals in a durable monitor remains open. |
| [Storage](storage.tf) | Raw BigQuery table, separate replay dataset and private Avro archive | Expire scratch tables after 48 hours and request deletion of archive objects at seven days. The bucket disables soft deletion. The datasets grant explicit ownership to project owners only. Inherited access needs separate verification. |
| [Cache](storage.tf) | Direct reads for the six-site pilot. Only `test` accepts `enable_summary_cache = true`. | The optional named Firestore database has TTL on summary builds and parts. The request path must check current scope, revision and expiry. TTL is asynchronous. No clients have been connected. |

[Delivery settings](../ops/delivery.yaml) define the export columns and timings. The [publisher](../services/intake/delivery.py) wraps the original bytes, body fingerprint, authorization reference, receipt time and identities in a versioned envelope. Pub/Sub supplies the message ID and publish time separately. The [offline broker](../simulator/delivery.py) models the data field after Avro decoding. The [fixture](../analytics/fixture.py) decodes the warehouse bytes before dbt. The live decoder, worker deployments and physical Avro round trip remain open.

R47 allows 13 months where permitted. The [isolated restore filter](../services/intake/replay.py) uses the earliest original UTC receipt, calendar months with month-end clamping and the earliest verified source cutoff across retries. A complete original history and current permissions are prerequisites. The 400-day raw partition limit is a cleanup safeguard. Calendar expiry, shorter rights, holds, deletion across copies and backup restrictions require separate enforcement and evidence before real ingestion.

## Reproduce the local checks

Use Terraform 1.17.3, the checked-in Google provider 8.12.0 lock, TFLint 0.66.0 and its pinned Google ruleset 0.41.0. Initial tool setup retrieves packages. Run from the repository root in a fresh checkout without cloud credentials or backend configuration.

```bash
terraform -chdir=terraform init -backend=false -input=false -lockfile=readonly
terraform -chdir=terraform fmt -check -recursive
terraform -chdir=terraform validate
(cd terraform && tflint --init && tflint)
terraform -chdir=terraform test
```

All [nine runs](tests/foundation.tftest.hcl) use the mock provider and plan mode. Six check valid inputs and three expect invalid inputs to fail. Starting from empty mock state, the pilot proposes 31 additions. The scale test proposes 34. Neither proposes deletion. No plan is suitable for application. For the transport and replay checks use the [local Python setup](../README.md#run-the-solar-example).

The pilot storage test detects changes to the approved key choice, broker and replay periods and archive deletion settings. The test models the omitted object selector as `ANY`. An explicit selector takes precedence. The export test supplies synthetic topic and role identifiers and checks the configured routes, writers and role assignments. These local checks leave [six infrastructure findings](../ops/infrastructure-review/README.md#six-open-checkov-results) open. Effective IAM, logging, encryption, expiry and recovery require separate evidence.

## Before any live work

- Obtain separate authorization for projects, cost, credentials, permissions and deployment. Use a distinct project and protected, versioned GCS state location per environment. Supply `bucket` and a unique `prefix` privately to the [partial backend](backend.tf). Restrict state readers and use short-lived credentials. Keep state, plans, credentials and variable files out of Git.
- Verify API availability, Madrid support and regional Pub/Sub endpoints. Confirm the Pub/Sub service agent exists. Review effective IAM, specific export permissions, service account attachment rights, organization policy, source terms, usage limits and cost alerts. No project services are enabled here.
- Check artifact provenance, secrets, restricted egress, audit persistence, revocation and expiry before connecting Cloud Run or Scheduler. Qualify loss, retries, ordering, the 60-second deadline, independent replay and recovery in a separately authorized environment. Preserve the [ADR-0004 review condition](../specs/001-portfolio-operations/contracts/events.md#acknowledgment-and-correction-order) if evidence cannot establish reliable order.
