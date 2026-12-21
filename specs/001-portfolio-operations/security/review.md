# Stage 3 · Cybersecurity review for the project owner

**[Approved by the project owner on 20 December 2026](decision.md) · Reviewed revision `372b8a4`.** The owner accepted RISK-01 through RISK-10 for the simulated pilot. This package covers the six fictional plants, public weather inputs, simulated generation, three read-only interfaces and isolated scale tests. The earlier [site identity decision](https://github.com/vjsequi/renewable-energy-intelligence/commit/70f8b9158aa2bc325479f035278614e845ca365e) remains in force.

**Decision.** Keep [H3](../architecture.md) and its lightweight intake. Give priority to preventing credible but incorrect operating decisions, unauthorized access and silent use of expired results. No analytics identity can command equipment. Wind windows never authorize field work.

## Three decisions to check first

1. **Solar.** At 800 W/m² a 10 MW plant with factor 0.85 expects 6.8 MW. Three readings of 5.44 MW trigger investigation. A change to 0.80 would give 6.4 MW expected and a 15% deficit, below the opening threshold. Require review of both the factor and its effective time. Keep trusted but unusual sunlight in the calculation and flag it. Exclude evidence of disputed origin. Continue showing valid generation.
2. **Wind.** A verified gust of 13 m/s exceeds the fictional 12 m/s limit. If another required input is unverifiable, show **Unknown** and retain the known excess. A chatbot can explain the result. It cannot issue a work order.
3. **Tomorrow.** Keep a 100 MWh estimate frozen at 16:00 Madrid even if a newer run appears at 16:01. If the original inputs are later compromised, flag the historical estimate and suspend affected accuracy scores until review. Never silently replace the original.

## Approved pilot controls

| ID | Approved design | What remains possible |
| --- | --- | --- |
| SEC-01 | Independent identity per site, checked on every report, retry and correction. Suspend one site without revoking the other five. | An authorized site can still send believable false values. |
| SEC-02 | Verify source and variable. Flag plausible outliers. Exclude invalid or unverifiable data. Keep freshness separate. | A trusted public feed can be wrong. Calibrate the provisional 500 W/m² change over ten minutes during source qualification. |
| SEC-03 | MFA, current role and site checks before aggregation and disclosure, including cached pages and evidence. | Information a user already saw cannot be recalled. |
| SEC-04 | Version and independently review decision settings, changes in meaning and rollback. | A reviewed assumption can still be wrong. |
| SEC-05 | Limit dashboard, chat and MCP to the same six authorized reads. Require the actual user, preserve evidence and disallow writes. | Generated wording may mislead even when access is correct. |
| SEC-06 | Verify the scope, input revision, page set and deadlines on both serving paths. Signal uncertainty. | Delayed delivery can still miss a deadline. Prove receipt order and absence. |
| SEC-07 | Isolate ingestion, limit work, monitor spend and rehearse isolated recovery. | An outage can exceed one hour. €10 is a demo planning target. Alerts cannot cap charges. |
| SEC-08 | Separate environments and identities. Use short-lived credentials, managed encryption and restricted secrets. | Privileged access and identity service failures can affect several services. |
| SEC-09 | Restrict audit evidence, minimize identifiers, omit raw chat and enforce expiry on restoration. | Shorter provider terms may limit reproduction. Confirm applicable retention duties. |
| SEC-10 | Verify the reviewed source, dependencies, checks and exact release artifact. Separate build and release rights. | A trusted dependency can be found unsafe later. |

**Two settings with different purposes.** The configurable pilot 500 W/m² change compares consecutive ten-minute daylight readings at one station and only raises a monitoring flag. The agreed frozen-meter rule still needs six identical five-minute generation readings and a radiation range of at least 200 W/m² over those same 30 minutes. The weather flag cannot open or clear a meter warning by itself.

## Follow-up and evidence

- **Risk review.** Revisit the [register](risk-register.md) on the specified triggers and at Stage 6 with independent evidence.
- **Operating authority.** Proposed owners are roles. Assign named people, including a separate reviewer for sensitive changes. The project owner authorizes resumption after a declared compromise following independent verification. Routine freshness recovery stays automatic.
- **Design reconciliation.** The [D1 mapping](security-test-plan.md#mapping-to-d1) links 37 planned security checks to [cases and proposed work](../test-plan.md#security-coverage). Verify the weather flag, compromised forecast behavior, rule releases, credential rotation and build provenance during implementation and assurance.
- **Verification.** See [development evidence](stage-5.md) for isolated checks. Independent assurance is pending. Measure the 60-second delivery path, revocation lag, 24-hour replay and restoration time. Confirm rights, retention and costs before live use. Independent Stage 6 assurance remains required before QA.

[Security requirements](security-requirements.md) · [Trust boundaries and incidents](security-architecture.md) · [Access matrix](access-control-matrix.md) · [Threat model](threat-model.md) · [Risk register](risk-register.md) · [Security tests](security-test-plan.md)

This package uses [D1 a7cd8dc](https://github.com/vjsequi/renewable-energy-intelligence/blob/a7cd8dcbe2349bee3d506a8ffda0a3aecc46bb00/specs/001-portfolio-operations/review.md) and the subsequent identity decision as its design inputs. GitHub issues #1–#4 contain earlier business proposals and [issue #5](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523) records H3 acceptance. The [stage checklist](../checklists/security.md) records the Stage 3 decision. These controls authorize no implementation, access change, spending, deployment or release.
