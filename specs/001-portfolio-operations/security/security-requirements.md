# Security requirements

[Stage 3 review](review.md) · 20 December 2026 · [Design baseline 70f8b91](https://github.com/vjsequi/renewable-energy-intelligence/tree/70f8b9158aa2bc325479f035278614e845ca365e)

The owner selected the remaining recommendations as working defaults for bulk review. SEC-01 records the earlier explicit decision. Each row states a testable outcome for the six-site pilot. Matching numbers connect requirements, controls and risks. Owners below are proposed duties. The accountable project owner will review the exact revision and remaining exposure separately.

## SEC-01 · Independent generation producers

**Owner decision · 20 December 2026.** The project owner selected one independently authenticated producer identity per generating site. The decision covers original readings, retries and corrections. Each site can be disabled independently. Weather collectors have separate identities.

Reviewed against [D1 at a7cd8dc](https://github.com/vjsequi/renewable-energy-intelligence/tree/a7cd8dcbe2349bee3d506a8ffda0a3aecc46bb00) and [H3](../architecture.md). Only the identity decision is confirmed. Control details, operating assignments, [residual risk](risk-register.md) and Stage 3 acceptance remain open.

| SEC ID | Requirement ID | Actor and asset | Harm | Acceptance criterion | Example | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| SEC-01 | [R1, R3, R11–R14, R39, R43, R51](../spec.md) | Site producer and private simulated generation | A false correction changes totals, warnings and subsequent forecast scores | For six active sites, allow all six matching producer and site pairs and deny all 30 mismatches before publication. Repeat for corrections. A disabled producer cannot publish while the other five retain access. | S01 can correct its own 10:05 output. S01 cannot amend S02. | Project owner reviews the decision. Platform owner proposed for enforcement. |

[Architecture](security-architecture.md) · [Access matrix](access-control-matrix.md) · [Threats](threat-model.md) · [Verification plan](security-test-plan.md)

## Remaining controls for review

| SEC ID | Requirement ID | Actor and asset | Harm | Acceptance criterion | Example | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| SEC-02 | [R2, R22–R29, R32–R38, R52](../spec.md) | Collectors and public weather under provider terms | False solar conclusions, invalid wind candidates or biased forecasts | Every decision traces to an eligible source, variable, time and revision. Flag unusual eligible values. Exclude every invalid or unverifiable input and preserve cutoff evidence. | Accept an eligible sudden drop in sunlight with a flag. Exclude a wrong-height forecast. | Data lead |
| SEC-03 | [R40–R42, R44, R51](../spec.md) | People, grants and private site results | Cross-site disclosure or unauthorized administration | Require verified sign-in with MFA. Zero out-of-scope values, names, counts or evidence on direct or cached reads. Recheck access on every response. | An S01/S02 operator can read their two sites. A manager's token cannot expand that scope. | Access administrator |
| SEC-04 | [R26–R32, R35–R38, R50, R52](../spec.md) | Maintainers and decision configuration | An unreviewed rule suppresses a warning or changes history | Every effective change has an author, approved revision, impact example, effective interval and rollback reference. Reject unreviewed or inconsistent revisions. | Apply a reviewed factor change at its boundary. Deny a direct edit to the live rule. | Data lead |
| SEC-05 | [R5, R31, R40–R42, R44](../spec.md) | Dashboard, chat and MCP users | Excessive tool access, misleading answers or operational action | Only the six typed read queries with delegated scope can return business data. No arbitrary SQL, writes, work authorization or plant commands. | Explain a window using scoped evidence. Refuse a request to schedule the inspection. | Application lead |
| SEC-06 | [R7–R14, R22, R24–R25, R34–R35, R44, R51](../spec.md) | Builder, readers and private snapshots | Stale or mixed data looks current | Under the same scope, inputs, release and clock, both paths agree. Reject obsolete generations, mismatched pages and expired status. No unverified absence claim. | Current through 900 seconds. Expire at the next microsecond even without a new event. | Platform owner |
| SEC-07 | [R7, R9, R23, R45–R46, R48, R51](../spec.md) | Operators and shared service capacity | Ingestion starvation, service loss or unexpected spend | Preserve R7 in normal load. Bound overload. Rehearse 24 hours of replay with no lost accepted readings or double counting. Target recovery within one hour. | Share one fallback per scope. Throttle excess requests before launching more queries. | Platform owner |
| SEC-08 | [R39, R42, R47–R49, R51](../spec.md) | Workload identities, environments and secrets | A leaked credential crosses a boundary | Separate pilot and test access. Use encrypted transport and storage. No static service account keys or secrets in source, artifacts, responses or logs. | Allow a collector to retrieve its own required secret. Deny a test identity at pilot resources. | Platform owner |
| SEC-09 | [R10–R14, R29, R35, R38, R46–R49, R52](../spec.md) | Evidence writers, auditors and recovery operators | Lost accountability, privacy exposure or expired data restored | Link every sensitive change and decision to a restricted record. No raw chat or tokens. Withhold an unauditable new recommendation. Apply expiry to every recoverable copy. | Append a correction with lineage. Deny deletion by a client or restoration of expired inputs. | Evidence custodian |
| SEC-10 | [R39, R44, R48–R50](../spec.md) | Reviewers, build jobs and dependencies | Untrusted packages or artifacts change all answers | Each promoted artifact must trace to reviewed source, pinned inputs, a verified build and completed security checks. Reject mismatches and missing evidence. | Permit the exact reviewed artifact. Block an unverified replacement under the same tag. | Release maintainer |

## Information and obligations

| Class | Allowed use and protection | Responsibility before enabling live use |
| --- | --- | --- |
| Public provider observations and forecasts | Attribute the provider. Keep acquisition evidence, permitted originals, variable conventions, license version and review date. Public access alone gives no redistribution permission. | Data lead verifies rights, permitted processing, quota and expiry per provider. Resolve conflicts with R33 and R47 before onboarding. |
| Private simulation, models, grants and business evidence | Only authorized purposes and environments. Keep permitted facts, revisions and decision evidence for 13 months. Enforce shorter source limits and display the applicable end date. | Evidence custodian inventories tables, derived copies, cache, archive and recovery paths. |
| Restricted identity and audit metadata | Minimize and separate account references from analytical data. Keep technical logs for 30 days under the pilot default. No raw chat, direct personal identifiers or credentials in analytics. | Project owner confirms identity provider and chat processor terms, applicable privacy duties, processing locations, access, deletion and incident contacts. Treat linkable account references as potentially personal. |
| Secrets | Service-managed short-lived credentials by default. Restrict any unavoidable provider key to its collector and managed secret store. | Platform owner documents custody, rotation, revocation and last successful verification. |

No personal dataset or plant integration is planned. Reopen this review before introducing either. Confirm service-specific mandatory log retention and backup deletion behavior before live use. Document any conflict for owner review before enabling that service.
