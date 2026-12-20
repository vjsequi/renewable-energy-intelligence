# Portfolio security checklist

Start with the exact revision and record the reviewer, evidence and decision for
each stage. Leave unchecked until verified. A check mark cannot grant approval.

- [ ] 1. Link [security requirements](../security/security-requirements.md) to business outcomes, privacy duties, data integrity and measurable criteria.
- [ ] 2. Compare [architecture](../security/security-architecture.md) options and mark trust boundaries and environment separation.
- [x] 3. Review the [threat model](../security/threat-model.md), [access matrix](../security/access-control-matrix.md) and [risks](../security/risk-register.md). Agree on controls and criteria. The [owner approved Stage 3 and accepted RISK-01 through RISK-10](../security/decision.md) at `372b8a4` on 20 December 2026 for the simulated pilot.
- [ ] 4. Link each control to allowed, denied and failure cases in the [test plan](../security/security-test-plan.md). [D1 mapping](../test-plan.md#security-coverage) prepared for owner review.
- [ ] 5. Retain secure coding, dependency, build and regression evidence for the implementation revision.
- [ ] 6. Obtain independent [assurance](../security/security-assurance-report.md), passing criteria, documented remediation and owner acceptance of remaining risk before QA.
- [ ] 7. Repeat site isolation, provenance, replay and integrity checks independently across interfaces.
- [ ] 8. Demonstrate the decision and limitations to the business owner and record operational risk acceptance. Release requires separate authorization.

## Reference selection

Use NIST CSF 2.0 for governance and NIST SSDF for development. Select applicable
OWASP ASVS controls and API Security Top 10 scenarios. For GCP designs compare
Google Cloud Well-Architected security guidance and the CIS Google Cloud Foundations
Benchmark. Consider IEC 62443 only for industrial integration. Record versions,
scope and justified exclusions. Referencing guidance does not establish compliance.
