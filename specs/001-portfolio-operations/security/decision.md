# Stage 3 decision · Simulated portfolio

**Approved on 20 December 2026 by the project owner (vjsequi), accountable for the residual risks.** The owner explicitly approved Stage 3 and accepted the documented residual risks for the simulated pilot in the project conversation.

**Reviewed revision** · [`372b8a423f8a02b06754d60cd905f8e65e585f0f`](https://github.com/vjsequi/renewable-energy-intelligence/commit/372b8a423f8a02b06754d60cd905f8e65e585f0f) on `codex/001-portfolio-lld`. The [review package](https://github.com/vjsequi/renewable-energy-intelligence/tree/372b8a423f8a02b06754d60cd905f8e65e585f0f/specs/001-portfolio-operations/security) fixes the architecture, threat model, access matrix, criteria and [risk descriptions and reconsideration conditions](https://github.com/vjsequi/renewable-energy-intelligence/blob/372b8a423f8a02b06754d60cd905f8e65e585f0f/specs/001-portfolio-operations/security/risk-register.md) as presented. The open labels at that revision predate this decision.

| Owner decision | Scope |
| --- | --- |
| Approve security architecture and threat model | SEC-01 through SEC-10, CTRL-01 through CTRL-10 and their verification criteria, including ST-01A through ST-10D |
| Accept residual exposure | RISK-01, RISK-02, RISK-03, RISK-04, RISK-05, RISK-06, RISK-07, RISK-08, RISK-09 and RISK-10 in the [register](risk-register.md) |
| Proceed to Stage 4 review | Reconcile [D1](../plan.md), [tests](../test-plan.md#security-coverage) and [proposed work](../tasks.md) with the controls. The earlier D1 draft preceded this decision. |

## Basis and limits

The reviewed design uses simulated generation at three fictional solar and three fictional wind plants in mainland Spain, public weather under applicable terms and read-only dashboard, chat and MCP access. A wrong answer can mislead an operator even here. The pilot limits the consequences through simulation, isolation, traceable evidence and human investigation. No equipment control, field clearance or live plant decisions are in scope. The 500-site exercise is isolated synthetic capacity testing only.

All safeguards and failed-check blocking rules remain mandatory. Acceptance covers the remaining limitations described for this pilot. It grants no waiver for missing evidence or a failed criterion. Assign named responders, custodians and independent reviewers and resolve conflicts before they exercise those duties. No access or operating rights are granted here.

Reopen the affected risks at the triggers in the register, on material architecture, data, provider or scope changes and after incidents. Reassess all ten with implementation evidence **by Stage 6, before independent QA**. Require a new owner decision on remaining risk then. Reassess before any live use. Retain the original decision alongside any successor.

Stage 4 acceptance of the contracts, test plan and selected tasks is pending. This record leaves business decisions outside Stage 3 unchanged. It authorizes no implementation, paid activity, deployment or release.
