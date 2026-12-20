# Renewable Energy Intelligence

Six fictional sites in mainland Spain support three decisions. Operators investigate solar shortfalls, compare wind maintenance periods and estimate tomorrow’s portfolio energy.

**20 December 2026** · [H3 approved](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523) · **[D1 is ready for bulk review](specs/001-portfolio-operations/review.md).**

| Start here | What to review |
| --- | --- |
| [Stage 3 decision](specs/001-portfolio-operations/security/decision.md) | Approved controls and the ten residual risks accepted for the simulated pilot, with review triggers |
| [Requirements](specs/001-portfolio-operations/spec.md) | Confirmed R1–R24, R50–R52, the R26–R27 solar benchmark, defaults and warning ranking, and the R25/R28/R29 decisions on outdated weather, missing or late generation, scheduled maintenance, night and low expected output. The remaining B1 settings are D1 defaults for review. |
| [Architecture and decisions](specs/001-portfolio-operations/architecture.md) | How H3 reconciles the GitHub record and earlier repository snapshot |
| [Low-level design](specs/001-portfolio-operations/plan.md) | Data, decisions, serving, failures and permissions |
| [Validation walkthrough](specs/001-portfolio-operations/quickstart.md) | Follow the three outcomes using worked examples |
| [Test plan](specs/001-portfolio-operations/test-plan.md) and [coverage](specs/001-portfolio-operations/traceability.md) | Expected results, evidence, work items and approval boundaries |

The owner approved Stage 3 at `372b8a4` for the simulated pilot. Stage 4 awaits review of [D1 and its control coverage](specs/001-portfolio-operations/test-plan.md#security-coverage) and selection of [proposed tasks](specs/001-portfolio-operations/tasks.md). This branch contains design documents. Application code, infrastructure, spending and release require separate decisions. See [project guidance](AGENTS.md).
