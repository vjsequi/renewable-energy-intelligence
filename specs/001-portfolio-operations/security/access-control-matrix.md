# Access control matrix

## Generation producers

**[SEC-01](security-requirements.md) · D1 a7cd8dc · 20 December 2026.** The project owner confirmed one identity per site. The proposed CTRL-01 permissions below are limited to generation. No matching permission means deny. Record a restricted attempt reference, verified principal reference when known, policy revision, decision, time and reason. Exclude credentials and payloads.

| Principal | Site and environment | Resource | Action | Allow or deny | Reason | Audit event | Test ID |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Each of six independent senders | Own pilot site only, S01, S02, S03, W01, W02 or W03 respectively | Intake | Submit, retry or correct generation | Allow | Active matching binding | Receipt and policy reference | ST-01A |
| Same senders | Every other site | Intake | Submit, retry or correct generation | Deny | Site mismatch | Scope denial | ST-01B |
| Weather collector, test sender or scheduler | Pilot | Generation intake | Submit generation | Deny | Wrong purpose or environment | Scope denial | ST-01B |
| Disabled or unverifiable sender | Any | Intake | Submit any reading | Deny | No verified active permission | Denial or verification outage | ST-01C |
| Site sender | Any | Other identities, Pub/Sub, BigQuery, Firestore, archive, grant administration | Assume another identity or access any of these resources directly | Deny | No bypass of intake | Restricted access denial | ST-01D |

[Verification cases](security-test-plan.md) · [Control design](security-architecture.md)
