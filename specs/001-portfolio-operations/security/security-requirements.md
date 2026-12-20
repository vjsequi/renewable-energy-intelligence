# Security requirements

## SEC-01 · Independent generation producers

**Owner decision · 20 December 2026.** The project owner selected one independently authenticated producer identity per generating site. The decision covers original readings, retries and corrections. Each site can be disabled independently. Weather collectors have separate identities.

Reviewed against [D1 at a7cd8dc](https://github.com/vjsequi/renewable-energy-intelligence/tree/a7cd8dcbe2349bee3d506a8ffda0a3aecc46bb00) and [H3](../architecture.md). Only the identity decision is confirmed. Control details, operating assignments, [residual risk](risk-register.md) and Stage 3 acceptance remain open.

| SEC ID | Requirement ID | Actor and asset | Harm | Acceptance criterion | Example | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| SEC-01 | [R1, R3, R11–R14, R39, R43, R51](../spec.md) | Site producer and private simulated generation | A false correction changes totals, warnings and subsequent forecast scores | For six active sites, allow all six matching producer and site pairs and deny all 30 mismatches before publication. Repeat for corrections. A disabled producer cannot publish while the other five retain access. | S01 can correct its own 10:05 output. S01 cannot amend S02. | Project owner reviews the decision. Platform owner proposed for enforcement. |

[Architecture](security-architecture.md) · [Access matrix](access-control-matrix.md) · [Threats](threat-model.md) · [Verification plan](security-test-plan.md)
