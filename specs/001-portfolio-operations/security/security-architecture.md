# Security architecture

**[Stage 3 review](review.md) · 20 December 2026 · Baseline 70f8b91.** Retain [H3 and ADRs 0003–0006](../architecture.md). The [Stage 3 approval](decision.md) covers these controls for the simulated pilot. Deployment, cloud permissions and test results are outside this decision.

## Trust boundaries

```mermaid
flowchart TD
    subgraph External
        Weather[Public weather providers]
        People[Signed-in operators]
    end
    subgraph Pilot
        Collect[Station and forecast collectors]
        Producers[Six isolated generation identities]
        Intake[Cloud Run intake]
        Topic[Pub/Sub]
        Raw[(BigQuery raw)]
        Archive[(Restricted Cloud Storage archive)]
        Model[dbt and MetricFlow]
        Build[Summary builder]
        Cache[(Firestore)]
        Read[Authorized read service]
        Audit[(Restricted evidence)]
        Policy[Grant service]
    end
    Weather -->|F02| Collect
    Collect --> Intake
    Producers -->|F01| Intake
    Intake --> Topic
    Topic --> Raw
    Topic --> Archive
    Raw --> Model
    Model -->|F06 results| Build
    Topic -->|F07 changes| Build
    Build --> Cache
    Cache --> Read
    Model -->|F06 direct| Read
    People -->|F03 dashboard| Read
    People -->|F05| Tools[Chat and MCP]
    Tools -->|Delegated reads| Read
    Policy -->|F03 current grants| Read
    Rules[Reviewed configuration] -->|F04| Model
    Read -->|F09| Audit
    Intake --> Audit
    Archive -->|F07 isolated replay| Restore[Recovery environment]
    Identity[Identity and secret services] -->|F08| Collect
    Release[Verified software release] -->|F10| Model
```

Arrows represent data or authority. Services use independent identities, including the read service and builder. F08 applies to every workload and F10 to every released component. The pilot has no path to equipment. Development, load tests and isolated recovery use separate projects or equivalent independently verified resource and identity boundaries. No test principal can reach pilot data. Recovery receives only the explicitly authorized retained subset.

| Flow | Source and destination | Identity | Boundary | Control ID | SEC ID |
| --- | --- | --- | --- | --- | --- |
| F02 | Provider → collector → intake | Registered collector by source and purpose | External data enters the pilot | CTRL-02 | SEC-02 |
| F03 | Browser and grant administration → separate access paths | Verified user, owner and read service | Account to site and action | CTRL-03 | SEC-03 |
| F04 | Reviewed settings → decision models | Author, reviewer and configuration publisher | Business change to executable rules | CTRL-04 | SEC-04 |
| F05 | Chat and MCP → read service | Adapter and delegated user | Untrusted content to bounded requests | CTRL-05 | SEC-05 |
| F06 | BigQuery → direct reads or builder → Firestore → read service | Modeler, builder and reader | Analytical facts to disposable summaries | CTRL-06 | SEC-06 |
| F07 | Pub/Sub → storage, refresh workers and isolated recovery | Dedicated subscriptions and recovery operator | Shared capacity and restoration | CTRL-07 | SEC-07 |
| F08 | Identity and secret services → workloads | Environment-specific runtime identity | Privileged resources to narrowly authorized runtime | CTRL-08 | SEC-08 |
| F09 | Service events → evidence and retention processing | Evidence writer, custodian and auditor | Operational data to restricted records | CTRL-09 | SEC-09 |
| F10 | Source and dependencies → build → reviewed artifact | Build identity and separate release authority | External dependencies and automation to runtime | CTRL-10 | SEC-10 |

## Generation intake

**20 December 2026 · [SEC-01](security-requirements.md) · D1 a7cd8dc · Project owner.** One independently authenticated identity per generating site is confirmed. A single portfolio identity or one per technology would let a compromised sender act for multiple sites. Per-site identities increase provisioning work but allow individual revocation.

```mermaid
flowchart LR
    S1[S01 sender] -->|HTTPS as S01| I[Cloud Run intake]
    S2[S02 sender] -->|HTTPS as S02| I
    Others[Four other isolated senders] -->|Each as its own site| I
    I -->|Check caller, environment, kind and site| P[Producer policy]
    I -->|Authorized submissions only| Q[Pub/Sub]
    I -->|Restricted decision metadata| A[Audit]
```

| Flow | Source and destination | Identity | Boundary | Control ID | SEC ID |
| --- | --- | --- | --- | --- | --- |
| F01 | Six virtual gateways → [generation intake](../contracts/events.md#authenticated-submission) → Pub/Sub | Each producer invokes intake. Intake alone publishes on this path. | The claimed site crosses from the producer into a trusted verification service. | CTRL-01 | SEC-01 |

### Site enforcement

1. **CTRL-01.** Run each site sender under its own attached Google Cloud service account with short-lived identity tokens for the intake audience. Share the simulator code. Isolate runtime permissions and site inputs. Give no sender permission to obtain another sender's credentials. A shared scheduler can trigger a fixed site job without choosing its identity or submitting generation itself.
2. Authenticate the caller and check the active server-side binding of verified principal, environment, generation permission and site before publishing. The body supplies a claim to compare. It cannot grant access. See the [allow and deny cases](access-control-matrix.md). Reject unverifiable authorization and retry transient failures with the same submission ID.
3. Keep the stable site producer ID across credential rotation. Retain the verified principal reference and policy revision with each attempt for audit. Preserve the [original receipt rules](../contracts/events.md#acknowledgment-and-correction-order). Intake performs no duplicate lookup or correction ordering. Weather, replay and scale fixtures cannot act as pilot generators. No sender has a plant control route.
4. On suspension, disable the intake binding as well as preventing future token issuance. Check the current binding even for unexpired tokens. Record the effective cutoff and reconcile attempts already in flight. Measure revocation delay and R7 latency. Confirm identity quotas separately for the 500-site design.

### Producer incident procedure

| Incident | Signal | Triage owner | Containment | Notification | Restore condition |
| --- | --- | --- | --- | --- | --- |
| Suspected site identity misuse | Cross-site denials or unexplained corrections | Platform operator | Suspend the affected binding, preserve receipts and audit references, and identify affected intervals. Keep other sites reporting. | Notify the project owner and affected operators with scope and last verified time. | Review source evidence, reconcile affected results and demonstrate denial for the old principal and isolation of the replacement. Project owner to authorize resumption. |

## Weather integrity

**CTRL-02.** Restrict collectors to approved HTTPS endpoints and documented redirect destinations. Validate the server identity, source registration, station or model, height, variable, units, quality, validity interval and source clocks. Bind a content fingerprint and acquisition time to the retained response and compare with independent delivery evidence. A fingerprint detects later changes but cannot prove a provider reported the truth.

| Condition | Example | Processing |
| --- | --- | --- |
| Valid | Original current station radiation from the assigned primary | Use under [D1 eligibility](../contracts/decisions.md#expected-solar-power). |
| Suspicious but plausible | Verified Xinzo series 780, 810, 15, 805 W/m² at ten-minute intervals | Flag for monitoring, show the flag alongside dependent decisions and keep eligible values in calculations. A transient cloud is possible. |
| Invalid or unverifiable | Invalid quality, conflicting identity, incompatible units or unverified source | Isolate affected items, retain permitted evidence and exclude them. Stop the affected feed if its origin is disputed. No silent source switch. |

For a reproducible pilot alert, flag an absolute change of at least **500 W/m²** between original-valid daylight samples from the same station ten minutes apart. This configurable pilot diagnostic requires source qualification. Reset comparisons on gaps or station changes. Track false alarms during provider qualification. It cannot change R52 or override eligibility. Keep freshness independent. An authentic but outdated sample remains visibly outdated. Apply the 15-minute observation and six-hour forecast limits inclusively. For a run with unknown issue time label the first-seen fallback and uncertainty. A failed retrieval never refreshes its age.

- **Solar.** Keep generation visible. A new measurement explicitly marked invalid interrupts both detectors. A rejected download alone leaves a previously trusted observation usable only within its existing eligibility. If trust in that observation is withdrawn, make the open case pending, reset counts and reassess affected intervals with revision history.
- **Wind.** Use one eligible run per site. Missing required variables give **Unknown** for affected starts. Preserve known breaches and original comparisons. Never issue field authorization.
- **Outlook.** Use [proven availability](../contracts/events.md#observation-and-forecast-revisions) by 16:00 Madrid. Exclude missing site-hours. A later discovery of compromised evidence adds an integrity notice to the original and suspends dependent scores until reviewed. Never replace a frozen run with a later one. Keep latest separate.

## Access and decision changes

**CTRL-03.** Require multi-factor authentication (MFA) through the identity provider. Verify signed tokens, issuer, audience, intended environment and expiry. Resolve each action and site together from current grants. Filter in the authorized fact selection before aggregation, on evidence lookups and again before disclosure. Scope page tokens and conditional versions to the same decision. Use a separate owner-only administration path with fresh authentication and audit. No self-granted business access through an application role. A failed grant check returns no data, even from a previously warm cache.

**CTRL-04.** Version factors, thresholds, station assignments, outage schedules, forecast curves, metric definitions and eligibility rules. Require reviewed changes with a before-and-after example and effective interval. The project owner authorizes changes to business meaning after the requirement is reviewed. Give only a controlled publisher write access to active configuration. Reject concurrent or overlapping versions. Roll back by publishing a reviewed revision and preserving previous results. Rerun dependent assessments under the [D1 change rules](../contracts/decisions.md#changes-during-an-investigation).

**CTRL-05.** Maintain the [six allowed read queries](../contracts/reads.md#request-contract). Verify the calling adapter and the actual user separately. Treat chat, fetched text and tool output as data. Validate request shape, permissions and time bounds at the service. Supply only authorized structured results for answers. Preserve source, coverage, revision and uncertainty. Deny unsupported writes, free-form queries and equipment commands. Disable an adapter when end-user delegation or approved processing terms cannot be established.

## Serving and recovery

**CTRL-06.** The [direct and cached paths](../contracts/operations.md#trigger-and-publication-sequence) share an input manifest, release and evaluation clock. Scope cached generations to action, authorized sites, grant revision and filters. Check membership and page completeness before switching the pointer. Reject obsolete workers and time-expired responses. Recovery rebuilds from verified BigQuery inputs. The 15-second viewer check never extends a freshness deadline. Where proof of receipt is incomplete, show a delay and record any R7 or R9 miss. If normal delivery cannot prove order or absence, reopen ADR-0004.

**CTRL-07.** Separate ingest and read concurrency. Enforce the D1 request bounds, per-caller quotas, job byte limits, capped retries and one shared fallback per scope with four concurrent fallback builds initially. Reject excess work before warehouse execution. Preserve accepted obligations. Monitor receipt to availability, backlog, refusals and spend. Use €5, €8 and €10 pilot alerts. Alerts cannot guarantee a cap. Require reviewed workload limits and separately authorized pricing before cloud trials. Restore from independently retained receipts or archive into isolation. Reconcile original times, input identities, access, totals, frozen estimates and warning history before promotion. Measure the [one-hour objective](../contracts/operations.md#controls-and-operations) from interruption, including validation.

## Data protection and software delivery

**CTRL-08.** Use managed identity, least-privilege IAM, private data stores, authenticated service ingress and encrypted transport. Restrict outbound access to necessary services and reviewed providers. Separate pilot, test and build identities. Prefer short-lived credentials. Keep unavoidable keys in Secret Manager, limit access by secret and version, audit retrieval and rehearse replacement. Use Google-managed encryption at rest for the current data classes. Reassess key custody and service perimeters if regulated data or contractual key control enters scope. Customer-managed keys add availability dependencies, rotation work and cost.

**CTRL-09.** Write minimal audit records separately from business facts. Record protected subject reference, action, scope reference, policy and release version, decision, time, reason, request reference and input lineage. Audit administrative changes, sensitive reads, denials, corrections, publication, replay and secret access. Separate append, review and expiry rights. Compare receipt membership and decision records with independently retained evidence. Withhold an unrecorded new recommendation. Apply [retention and privacy limits](security-requirements.md#information-and-obligations) to caches, logs, exports and recovery copies. Block expired data on restore and prove deletion or inaccessibility under the applicable terms.

**CTRL-10.** Require protected review of code, infrastructure, build workflows and dependency locks. Inventory direct and transitive dependencies, base images, build actions and their origins. Pin versions and immutable identifiers, verify provenance and run dependency, source, secret and infrastructure checks. Isolate untrusted changes from secrets and release rights. A separate release authority verifies source revision, builder identity, artifact digest and review evidence. Block promotion on mismatches, missing mandatory checks or unresolved release-blocking findings. Preserve failing results and retest a reviewed fix. Keep a last verified artifact for rollback.

## Pilot tradeoffs

Keep the common read service because central enforcement makes channel comparisons testable. Its outage affects all clients, so bound recovery and exercise loss of service. Direct queries remain the six-site baseline. Firestore adds failure and permission checks and must demonstrate value under isolated scale tests. Prefer service-native identity, logging and monitoring for the pilot. Evaluate additional managed perimeter or security products against evidence, rights and price before adopting them.

## Incident response

The [producer procedure](security-architecture.md#producer-incident-procedure) also applies to suspicious authenticated corrections. On detection open a restricted timeline with UTC times, revision, affected scope, evidence references and last trusted decision. Preserve failures and originals. Page the assigned responder and notify the project owner promptly of suspected compromise. The owner coordinates affected-user notices and any applicable provider or privacy reporting. Keep confidential details out of broad notices. Record the incident lead, decision timeline and any notice deadlines under the applicable agreements. If the evidence service itself fails, use a separately protected incident record and reconcile it on recovery.

| Signal | Proposed triage role | Containment and communication | Restore criteria |
| --- | --- | --- | --- |
| Stale feed, disputed origin or forecast correction | Data lead | Show affected time and site, isolate disputed inputs and notify operators of uncertain assessments. | Routine expiry recovers automatically with eligible evidence. After compromise verify origin, scope, corrected history and affected decisions. |
| Access leak, grant change or credential exposure | Access administrator | Revoke the affected binding, invalidate sessions and summaries, preserve access references and notify the owner. | Confirm old access fails across clients and storage, current grants work and affected data has been identified. |
| Unexpected rule, artifact or evidence change | Release maintainer and evidence custodian | Stop promotion and new affected recommendations. Quarantine the revision and identify decisions using it. | Reconcile provenance, restore a verified version in isolation and reproduce known decisions before returning to service. |
| Backlog, stale cache, missing archive or cost surge | Platform owner | Limit optional work, preserve intake, show delays and notify users of the last verified time. | Prove complete replay, correct scope, current deadlines and stable capacity. Report recovery time and every missed target. |

For a declared compromise the project owner explicitly authorizes resumption after a second reviewer checks the evidence. Routine retries and freshness transitions remain automatic. Reassess the relevant risk after an incident or a material design change.

## Reference scope

Use the following editions as design references for the [project checklist](../checklists/security.md). This is a mapping of intended checks. No system has been audited or certified.

| Reference | Application to this design |
| --- | --- |
| NIST CSF 2.0 | Govern and identify through the risk and role records. Protect and detect through scoped access, integrity checks and alerts. Respond and recover through the incident procedures. |
| NIST SSDF 1.1 | Verify trusted inputs, protected build and release permissions, retained findings and remediation under CTRL-10. |
| OWASP ASVS 5.0.0 and API Security Top 10 2023 | Check authentication, session, authorization, validation and logging. Prioritize API1, API2, API4, API5 and API10 for site objects, delegation, bounded use, functions and providers. |
| Google Cloud Well-Architected security pillar, repository skill 1.0.3 | Identity per workload, least privilege, managed key custody, verifiable supply chain and monitored recovery. Record the documentation edition used during target review. |
| CIS Google Cloud Platform Foundation Benchmark 3.0.0, comparison baseline | Check IAM grants and account keys, audit coverage, public storage exposure and project separation. Verify applicable recommendations against the actual target before deployment. No benchmark results are claimed. |
| IEC 62443 | Outside the pilot. Physical equipment, field networks and command paths are absent. Review separately before any industrial integration. |
