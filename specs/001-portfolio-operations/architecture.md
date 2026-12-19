# H3 · Approved architecture

**Decision maker** · Project owner, 19 December 2026
**Evidence** · [Issue #5, H3](https://github.com/vjsequi/renewable-energy-intelligence/issues/5) (body revision of 19 December at 06:24:04 UTC), followed by [explicit acceptance at 11:04 UTC](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523). Approval covers ADR-0003 through ADR-0006 and preparation of D1. The owner has yet to review D1 and its tests.

## How to read the record

| Record | Current interpretation |
| --- | --- |
| [17a5bf2](https://github.com/vjsequi/renewable-energy-intelligence/tree/17a5bf240b8970935f1a72e04e0250013a7fa483) | Historical review through R24. The checkout of main was at the initial README. Subsequent decisions were made in issues. |
| [Portfolio #1](https://github.com/vjsequi/renewable-energy-intelligence/issues/1) · B1, R50 and R51 | [Spec](spec.md) retains the original R1–R24 rules and examples. R50 confirms dbt and MetricFlow. R51 confirms six pilot sites, capacity for 500 sites and 500+ viewers and permission-scoped coverage. Use R51 over R45 for scale. |
| [Solar #2](https://github.com/vjsequi/renewable-energy-intelligence/issues/2) · [Wind #3](https://github.com/vjsequi/renewable-energy-intelligence/issues/3) · [Outlook #4](https://github.com/vjsequi/renewable-energy-intelligence/issues/4) | B1 settings and worked examples are carried as candidates. R25–R49 remain subject to business acceptance. |
| H1 → H2 → H3 in #5 | Permission to draft H1 was distinct from acceptance. H3 now governs shared serving, sizing and timing. H2 still governs collection, delivery, measurement, correction and decision history. The approval comment supersedes earlier pending language in #1 and #5 for H3 only. |
| [D1](plan.md) | Detailed interpretation for review. Record any change of meaning first against the relevant requirement and repeat affected reviews. Keep prior decisions and failed evidence. |

## Operating context

Solar operators investigate unexplained shortfalls. Wind planners shortlist fictional ground inspections. Portfolio managers review tomorrow’s solar and wind energy. Owners control grants separately. Users ask the same read-only questions through dashboard, chat and MCP. Weather is external, all plant production is simulated and no interface commands equipment.

```mermaid
flowchart TD
    Clock[Scheduled clock] --> Simulator[Six virtual gateways]
    Clock --> Collector[Weather collector]
    Weather[Public observations and forecasts] --> Collector
    Simulator --> Intake[Authenticated Cloud Run intake]
    Collector --> Intake
    Intake --> Topic[Pub/Sub topic]
    Topic --> Raw[(BigQuery raw)]
    Topic --> Archive[(Cloud Storage replay)]
    Topic -->|Changed intervals| Builder[Cloud Run summary builder]
    Raw --> Models[dbt views and decision history]
    Models --> Metrics[MetricFlow queries and evidence]
    Metrics -->|Grouped results| Builder
    Builder -->|Checked revision| Cache[(Firestore summaries)]
    Cache -->|Common live views| Service[Authorized read service]
    Metrics -->|Baseline and custom views| Service
    Service --> UI[Dashboard, chat and MCP]
```

Arrows show data and scheduling signals. The service verifies grants before reading a summary or running a query. MetricFlow compiles queries over BigQuery. Only the read service and builder need access to live summaries. Recording what a user saw is a separate, restricted write.

## Accepted decisions and consequences

| Decision | Choice and rationale | Alternative and condition to revisit |
| --- | --- | --- |
| ADR-0003 · Decision service | One authorized service answers a bounded set of questions. Common units and site filtering make cross-channel comparisons meaningful. Its availability affects all three clients. | Independent client logic would duplicate permissions and calculations. Revisit the question set when a legitimate operator decision cannot be expressed safely. |
| ADR-0004 · Independent delivery | Acknowledge authenticated submissions after Pub/Sub confirmation. Independent BigQuery and archive exports prevent file close latency from holding up a dashboard. Reconcile redeliveries and order by intake evidence. | Supersedes H1 ADR-0001. Reopen the transactional receipt journal if concurrent receipt order or lost acknowledgments cannot be resolved. Evaluate a different warehouse writer if export latency fails R7. |
| ADR-0005 · Shared definitions | Use live dbt views, materialized history and shared MetricFlow queries. This avoids two independently computed definitions of energy. Validate adapter compatibility, query cost and cold-start time. | Supersedes H1 ADR-0002. A periodic full build alone cannot meet freshness for arbitrary late reports. Retain the direct path as a measured baseline. |
| ADR-0006 · Rebuildable live results | Extend 0003 and 0005 with shared versioned results in Firestore for the scaled design. Keep BigQuery authoritative. Group changes, enforce direct-path permissions and bound recovery queries. | A process-local cache fragments reuse. A separate managed memory store adds cost. Compare direct and cached paths on identical traces. Keep the simpler route where it meets the targets at acceptable cost. |

**Sizing example.** Five hundred viewers checking every 15 seconds generate about 33 requests per second on average or 120,000 per hour. Reading 500 site documents each time would mean 60 million reads per hour before retries. A compact overview limits that amplification. This estimate excludes authorization, version checks, writes and detail reads.

**Limits of approval.** The 60-second budget, adapter behavior, regional availability, permissions, source rights, seven-day coverage, cost and recovery require evidence. The pilot has six sites. The scale study uses isolated synthetic inputs. No build, infrastructure, spending or release was approved.
