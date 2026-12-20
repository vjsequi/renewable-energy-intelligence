# Risk and remediation register

## Generation identity

**20 December 2026 · D1 a7cd8dc.** The project owner confirmed [SEC-01 · independent site identities](security-requirements.md). The following assessment is provisional. No residual risk has been accepted.

| Risk ID | Threat or finding | Likelihood and impact | Mitigation | Owner | Due date | Retest evidence |
| --- | --- | --- | --- | --- | --- | --- |
| RISK-01 | [TH-01A through TH-01D](threat-model.md) | Medium likelihood because shared simulator code and policy changes can misassign site scope. Critical impact because a valid-looking correction can change the investigation, energy history and scores. | [CTRL-01](security-architecture.md) isolates senders and verifies the active site binding. Keep original receipts and audit decisions. | Proposed platform owner | Review before Stage 3 acceptance | [ST-01A through ST-01E](security-test-plan.md) planned, unrun |

| Risk ID | Residual exposure | Accountable owner | Decision and rationale | Revision | Date | Review by |
| --- | --- | --- | --- | --- | --- | --- |
| RISK-01 | A compromised sender can still submit credible false data for its own site. Common software or authorization outages can affect multiple sites. Revocation timing is unmeasured. | Project owner, named assignment pending | Open. Review evidence requirements, response authority and limits on shared failures. | a7cd8dc design baseline | Pending | Stage 3 review and on changes to producer scope |
