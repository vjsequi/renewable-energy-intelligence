# D1 · Technical decisions for review

Use [H3](architecture.md) as the architectural baseline. These are engineering choices for D1, subject to owner review. The references come from the reviewed project records. No cloud trial, package qualification, price quote or provider survey was performed.

| Area | D1 choice and rationale | Alternative and evidence needed |
| --- | --- | --- |
| Runtime | Python 3.12 for simulator, adapters, services and test fixtures. Serve a keyboard-accessible HTML overview with a small JavaScript client. Keep dbt and local MetricFlow together in an isolated build environment and publish one model release. | A hosted semantic API introduces a subscription dependency. Before selecting package pins, resolve a compatible dbt-core, dbt-bigquery, dbt-metricflow and MetricFlow set, lock it, run parse and offline compilation against the BigQuery dialect and inspect scoped queries. If compatibility fails, stop that work item for review. |
| Receipt | Use the first durably published attempt per submission, preserving its original intake clock. A later transport retry cannot re-order a correction. Quarantine indistinguishable conflicts. | Sorting by warehouse insertion or Pub/Sub delivery can roll back a correction. Prove ordering under skew and concurrent intake. If ambiguous receipts occur under normal load, return to ADR-0004 before relying on this path. |
| Time | Store instants in UTC. Derive local periods from calendar boundaries in Europe/Madrid and enumerate elapsed instants. Attach offsets on display. | Grouping by a local hour string merges the two autumn hours. Exercise both clock changes and midnight. |
| Serving | Compute once per shared eligible scope and revision. Recheck grants and deadlines on every read. Keep an uncached authorized path to compare behavior and cost. | Recomputing per viewer magnifies scans. Polling alone misses exact deadlines. A single time-to-live cannot represent both report and weather rules. |
| Replay | Preserve immutable inputs and append decision revisions. Use a staged, checked replacement for derived results. | In-place correction alone loses the earlier decision. Reconcile a replay of 24 elapsed hours with late data older than the replay window. |
| Deployment boundary | Madrid is the preferred location where supported. Confirm compatibility, approved storage locations and provider terms before any live trial. | Cross-region transfers and hidden service dependencies could change cost or data handling. No automatic regional failover is assumed. |

## Source and service evidence to collect

- [BigQuery subscription](https://docs.cloud.google.com/pubsub/docs/bigquery) and [archive delivery](https://docs.cloud.google.com/pubsub/docs/create-cloudstorage-subscription) must retain stable input identities despite redelivery. Measure publication, warehouse visibility and archive lag independently.
- [dbt views](https://docs.getdbt.com/docs/build/materializations) and [MetricFlow](https://docs.getdbt.com/docs/build/about-metricflow) underpin R50. Inspect compiled SQL and prove site filtering precedes aggregation. Gate runtime use on offline compatibility and a separately authorized target trial.
- [Firestore limits](https://firebase.google.com/docs/firestore/quotas) and [expiry semantics](https://firebase.google.com/docs/firestore/ttl) inform paging and clock checks. A deletion schedule cannot enforce business deadlines.
- [Source evidence](spec.md#pilot-data-and-source-checks) includes one nighttime sample. Assess each site independently. An hourly call per site at 500 sites would require 12,000 calls per day. Keep synthetic capacity traffic away from public services.
- Review [verified identity](https://docs.cloud.google.com/iap/docs/signed-headers-howto) and [programmatic access](https://docs.cloud.google.com/iap/docs/authentication-howto) for the selected clients. Prove delegation to the actual user, expiry and denial on missing grants before enabling MCP.
