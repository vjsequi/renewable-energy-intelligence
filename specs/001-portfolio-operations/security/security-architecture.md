# Security architecture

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

### Proposed enforcement

1. **CTRL-01.** Run each site sender under its own attached Google Cloud service account with short-lived identity tokens for the intake audience. Share the simulator code. Isolate runtime permissions and site inputs. Give no sender permission to obtain another sender's credentials. A shared scheduler can trigger a fixed site job without choosing its identity or submitting generation itself.
2. Authenticate the caller and check the active server-side binding of verified principal, environment, generation permission and site before publishing. The body supplies a claim to compare. It cannot grant access. See the [allow and deny cases](access-control-matrix.md). Reject unverifiable authorization and retry transient failures with the same submission ID.
3. Keep the stable site producer ID across credential rotation. Retain the verified principal reference and policy revision with each attempt for audit. Preserve the [original receipt rules](../contracts/events.md#acknowledgment-and-correction-order). Intake performs no duplicate lookup or correction ordering. Weather, replay and scale fixtures cannot act as pilot generators. No sender has a plant control route.
4. On suspension, disable the intake binding as well as preventing future token issuance. Check the current binding even for unexpired tokens. Record the effective cutoff and reconcile attempts already in flight. Measure revocation delay and R7 latency. Confirm identity quotas separately for the 500-site design.

### Proposed incident procedure

| Incident | Signal | Triage owner | Containment | Notification | Restore condition |
| --- | --- | --- | --- | --- | --- |
| Suspected site identity misuse | Cross-site denials or unexplained corrections | Platform operator | Suspend the affected binding, preserve receipts and audit references, and identify affected intervals. Keep other sites reporting. | Notify the project owner and affected operators with scope and last verified time. | Review source evidence, reconcile affected results and demonstrate denial for the old principal and isolation of the replacement. Project owner to authorize resumption. |
