# Access control matrix

[Approved Stage 3 scope](decision.md) · Baseline 70f8b91 · 20 December 2026 · [Read contract](../contracts/reads.md#scope-by-role)

These are target permissions. No grants have been made. Apply each row within its own environment. Deny by default. Check action and site together for each grant before combining roles. Apply current grants to earlier results, previous pages, aggregates, corrections and evidence. An authenticated identity without a matching grant receives no business data.

## Generation producers

**[SEC-01](security-requirements.md) · D1 a7cd8dc · 20 December 2026.** The project owner confirmed one identity per site. The approved CTRL-01 permissions below are limited to generation. No matching permission means deny. Record a restricted attempt reference, verified principal reference when known, policy revision, decision, time and reason. Exclude credentials and payloads.

| Principal | Site and environment | Resource | Action | Allow or deny | Reason | Audit event | Test ID |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Each of six independent senders | Own pilot site only, S01, S02, S03, W01, W02 or W03 respectively | Intake | Submit, retry or correct generation | Allow | Active matching binding | Receipt and policy reference | ST-01A |
| Same senders | Every other site | Intake | Submit, retry or correct generation | Deny | Site mismatch | Scope denial | ST-01B |
| Weather collector, test sender or scheduler | Pilot | Generation intake | Submit generation | Deny | Wrong purpose or environment | Scope denial | ST-01B |
| Disabled or unverifiable sender | Any | Intake | Submit any reading | Deny | No verified active permission | Denial or verification outage | ST-01C |
| Site sender | Any | Other identities, Pub/Sub, BigQuery, Firestore, archive, grant administration | Assume another identity or access any of these resources directly | Deny | No bypass of intake | Restricted access denial | ST-01D |

[Verification cases](security-test-plan.md) · [Control design](security-architecture.md)

## Human access

| Principal | Allowed within current scope | Denied | Restricted audit event | Verification |
| --- | --- | --- | --- | --- |
| Solar operator | Assigned solar generation, energy, investigations and evidence | Wind planning, portfolio accuracy, other sites | Read scope, revision or denial | ST-03A, ST-03B |
| Wind planner | Assigned wind generation, energy, comparison and history | Solar investigation, other sites, work authorization | Comparison, refresh or denial | ST-03A, ST-05B |
| Portfolio manager | Six read queries for assigned scope, all six pilot sites for the full grant | Permissions administration, data mutation, equipment control | Query, result revision and scope | ST-03A, ST-05B |
| Permissions owner | Manage scoped grants on the separate admin path with fresh MFA and recorded reason | Business access by virtue of administration, unreviewed privilege expansion | Prior and new grant versions and authorizer | ST-03B, ST-03C |
| Configuration author and reviewer | Propose or review a version and its impact | Self-approval or direct live writes | Reviewer, change, reason, release and rollback reference | ST-04A, ST-04B |
| Incident responder and recovery operator | Time-bound incident scope, isolation and replay into recovery only | Unilateral promotion, unrestricted raw exports, extending retention | Incident ID, grant expiry, inputs and restoration decision | ST-01E, ST-07D, ST-09D |
| Independent auditor | Authorized sanitized evidence for the assigned review | Modifying results, operational credentials or unrelated accounts | Evidence access and scope | ST-09A, ST-09B |

A person can hold multiple approved roles. Apply separation of duties to each sensitive action. The requester cannot independently approve their own access expansion, rule release, post-incident restoration or assurance result. If no independent reviewer is available, hold the affected change. Existing verified service may continue when safe.

## Workload access

| Identity | Minimum allowed action | Prohibited action | Audit signal | Verification |
| --- | --- | --- | --- | --- |
| Observation or forecast collector | Fetch approved source, submit only its registered kind and location via intake | Generate power, supply another source or alter grants | Source, run and collection result | ST-01B, ST-02B |
| Intake | Verify active producer binding, publish accepted envelopes and send progress and audit events | Read business history or grant permissions | Attempt, producer, decision and publication reference | ST-01A, ST-01C |
| Dedicated delivery identities | Read assigned subscription and append only to designated raw dataset or archive | Read the other destination, change previous receipts or promote a replay | Delivery identity, batch and destination | ST-07D, ST-09B |
| Model runner | Read approved raw and reference inputs, write versioned derived models | Rewrite source receipts or grant business access | Input and model release | ST-04A, ST-09B |
| Configuration publisher | Activate reviewed revisions within effective dates | Authorize changes, rewrite past evidence or alter permissions | Release manifest and approval reference | ST-04B, ST-04C |
| Summary builder and monitor | Read approved results and change signals, write pending work, immutable cache parts and conditional pointer | Read secrets, administer grants or rewrite facts | Publication, deadline, rejection or backlog | ST-06A, ST-06B, ST-06D |
| Read service | Resolve grants, read authorized summaries or bounded analytical results, request evidence append | Read unrestricted raw inputs, grant access or edit stored decisions | Scoped request and evidence reference | ST-03C, ST-06C |
| Dashboard, chat and MCP adapters | Call approved read service under the verified user | Direct database access, independent broad service scope, arbitrary execution | Query type and user scope without raw text | ST-05A, ST-05B, ST-05C |
| Evidence writer | Append minimal authorized events to restricted evidence | Modify or erase prior events | Append failure or reconciliation difference | ST-09A, ST-09C |
| Expiry worker | Enforce reviewed expiry manifest in each storage tier | Change retention policy or restore expired content | Deletion count, exceptions and completion time | ST-09D |
| Build worker | Resolve approved pinned inputs, run isolated checks and publish candidate artifacts | Retrieve pilot secrets, approve or promote its own build | Build identity, provenance and scan records | ST-10A, ST-10B |
| Release identity | Promote the approved digest to its authorized environment after review | Modify source or substitute unreviewed artifacts | Digest, approver, environment and result | ST-10B, ST-10C |
| Scale-test identities | Generate and read synthetic fixtures in the isolated test environment | Pilot topics, secrets, data and live provider calls | Environment denial or network attempt | ST-08B, ST-07A |

## Enforcement evidence

Verify effective IAM bindings, inherited permissions and service-account delegation as well as application policy. Check the [architecture](security-architecture.md) against each allowed, denied and failed operation. Record a scoped event for administrative changes, policy lookup failures and unexpected cross-environment attempts. A successful interface check alone cannot establish storage isolation. Exclude all access to plant control across all rows.
