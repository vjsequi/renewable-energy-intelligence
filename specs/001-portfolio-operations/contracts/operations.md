# D1 · Live summaries, security and recovery

[H3](../architecture.md) · [Read contract](reads.md) · [Tests](../test-plan.md)

## Two paths, one answer

The six-site baseline runs the authorized metric query directly. The scaled design reuses a compact Firestore result for common scopes. Keep history and uncommon combinations on bounded direct queries. Both routes use the same release, input membership, scope and evaluation clock. Arbitrary user filters cannot create unbounded subscriptions or permanent cache entries.

| Firestore logical path | Data | Writer and invariant |
| --- | --- | --- |
| `pending/{attempt}` | Submission, original receipt, affected periods, deadline and delivery status | Change consumer records a durable obligation before acknowledging its signal. Reprocessing an attempt is idempotent. |
| `views/{scope}/builds/{epoch}` | Immutable manifest, release, input reference, valid deadlines, page count and coverage | Builder validates complete publication even when business data is partial. |
| `views/{scope}/builds/{epoch}/parts/{page}` | Compact overview or ordered authorized detail page | Builder verifies byte size below 1 MiB and referential integrity. Split by site and page. |
| `views/{scope}` | Active manifest pointer, monotonically increasing generation, desired generation and last successful refresh | Advance by conditional transaction only after all referenced parts are readable. |
| `refresh/{scope}` | Time-limited owner, fencing generation and retry status | At most one fallback rebuild per identical authorized result. Expired owners cannot publish their work. |

Derive the scope from the canonical sorted authorized site set, allowed action, applicable grants version, normalized time selection, filters, metric release and allowed output shape. The immutable result key additionally binds the input revision and time-based status. Keep names and sensitive identity data out of keys. Issue no database credentials to clients.

## Refresh ownership

| Trigger | Work | Operator effect |
| --- | --- | --- |
| New event | The change consumer groups generation, weather, correction, configuration and grant changes. The builder replaces only affected authorized summaries. | A corrected 10:05 slot can change the hour, investigation and accuracy evidence while 12:05 remains current. |
| Time | Maintain an ordered queue of the next deadline per active scope and revision. A worker reevaluates due entries, discards obsolete revisions and schedules the next boundary. Schedule the 16:00 freeze once per Madrid date. Recover missed timers in the outstanding-work sweep. | A quiet station can become outdated with no new message. A clock change cannot freeze tomorrow twice. |
| Viewer | A foreground dashboard checks its version at most 15 seconds apart and observes earlier deadlines locally. Chat and MCP request the current authorized answer. An explicit wind refresh requests a new comparison. | Opening a page or asking again never advances a detector, extends an observation's life or calls a weather provider. |
| Recovery | A cache miss or missed publication can initiate the bounded shared rebuild below. A restricted operator may request a reconciled replay. | Show the last verified time and delay until consistency is restored. Replaying a receipt preserves its deadline. |

The first two triggers maintain the shared result. A timer or event arriving twice has the same effect as one for the same scope, inputs and effective instant. A late timer must re-read the current pointer and clock. If a scheduled update lags, expire the old status at read time and reevaluate from verified evidence. With insufficient proof return a delay. A client disconnected at expiry marks the prior answer historical and requires revalidation on return.

## Trigger and publication sequence

1. **New evidence.** An independent Pub/Sub subscription identifies changes. Persist the original IDs and deadlines. Coalesce bursts across sites for at most five seconds and less if an earlier deadline demands it. Query the warehouse in groups. Retry absent identities against their own deadlines. A missing input cannot block unrelated available results.
   When a station assignment changes, invalidate affected site weather and dependent summaries for the changed intervals. Include the assignment revision in the input manifest. Rebuild only authorized scopes and preserve historical evidence. A station correction can affect every site assigned to it for the relevant period.
2. **Build.** Reserve a monotonically increasing epoch for the requested scope. Bind a consistent input manifest and the exact model release. Recompute affected windows, hour/day totals, assessments and eligible scores. Include the site configuration, maintenance schedule, rule versions and anomaly evidence in the revision. A schedule change invalidates affected assessments, deadlines and summaries. When a solar factor changes, refresh affected assessments and summaries from its effective time. Preserve prior evidence and frozen forecasts. Reevaluate affected sites at a rule version boundary. Include every previously committed relevant input or its valid superseding correction. Mark incomplete coverage explicitly. Preserve frozen estimates.
3. **Publish.** Verify page counts, sizes, coverage, lineage and grant version. Compare the candidate epoch with the active one in a transaction. Reject a stale lease, incompatible release, obsolete scope or a result that regresses known input membership. Advance the pointer atomically. New work arriving during the build stays pending for the next epoch. Never clear another generation's obligations.
4. **Read.** Check authorization before the pointer lookup and before disclosure. Read one immutable generation across all pages. Revalidate grants and the next deadline, including for an unchanged response. Abandon an outdated scope immediately. If identity cannot be verified return an error and clear the client view.
5. **Time.** Return the earliest applicable deadline for next due interval, grace expiry, weather or forecast expiry, wind start passing, configuration or maintenance boundary, 16:00 cutoff, local midnight and grant expiry. Reevaluate status at the boundary, with an inclusive freshness limit followed by expiry at the first representable instant beyond it. At confirmed generation absence, publish the unavailable slot, revised coverage and pending state of any open solar warning together. A late report invalidates the affected historical intervals and dependent warning summaries. On radiation expiry, record the R25 pending transition and recovery reset even without a new submission. Reassess the affected site on receipt of current eligible radiation. Both paths must reject a cached pre-expiry recovery count. Apply the [solar maintenance transitions](decisions.md#scheduled-maintenance) on both paths even without a new report. Invalidate pre-maintenance counts at the start and resume automatically at the end, subject to all other eligibility checks. Use a server clock on every request. Locally expire or refresh immediately at that deadline. Never rely on database deletion timing for a status change.
6. **Active user.** Stagger overview checks with a maximum gap of 15 seconds. Pause hidden tabs, revalidate immediately on return, and expire time-sensitive values when offline. An ordinary poll reads a revision. It does not schedule a rebuild per viewer.
7. **Recovery.** On missing or stale summaries, allow one shared rebuild per scope and a bounded global query queue. Start with a maximum of four concurrent fallback builds, adjustable from isolated tests. If the bound is reached, serve an authorized last verified result with age and explicit delay or return a service interruption. Do not retry every viewer against BigQuery.
8. **Reconcile.** Compare submission membership across intake notifications, raw rows, summaries and archive batches. Run an outstanding-work sweep at least once per minute and an hourly reconciliation of the preceding 24 hours plus all older pending changes. These are recovery controls. R7 still starts at the original receipt. Expire orphaned unreferenced generations after all page tokens and readers have expired.

## Distinguishing delay from silence

At a grace boundary, use confirmed receipt evidence even if the raw row is still pending. On the direct path use the independent delivery monitor, without requiring cached business summaries. A time-stamped intake progress record must attest to the interval and include outstanding accepted identities. A change subscription alone cannot prove non-arrival. A stale monitor, unclosed progress record, uncertain publication or backlog means **Delayed** until reconciled. A verified absence means **Unavailable**.

**Progress protocol.** Register each serving intake instance before accepting its first submission. Give it a distinct instance epoch and a local sequence for attempts. Send progress records over the independent monitoring path with epoch, contiguous resolved sequence, covered intake time, accepted attempt IDs and unresolved gaps. Reconcile each sequence against the independently observed submissions. At a grace boundary request an explicit closing record from every epoch eligible to receive that interval. Include retired epochs until their final sequence is accounted for. A missing closing record cannot establish silence. Recheck outstanding attempts as events arrive. A restarted instance never claims the progress of a lost epoch.

**Design risk.** Require the monitor to account for every active intake producer and unresolved publish attempt before declaring absence. A delivery watermark based only on the newest timestamp is insufficient with out-of-order delivery. Test the direct path and H3 with concurrent senders and stalled subscriptions. If this distinction or receipt order cannot be proved under normal conditions, reopen ADR-0004 for the transactional journal option. Do not relax R7 or R9. If a truly absent report still shows Delayed at its normal two-minute check, record an R9 miss even if the monitor catches up later.

**Slot response precedence.** Resolve one winning valid receipt before aggregating. A pending correction leaves the verified reading visible with a pending revision indicator until resolved. If no winner is known, return **Processing** for a confirmed submission awaiting validation. With no such submission, show **Awaiting report** before the deadline. At or after the deadline show **Unavailable** on proven absence or confirmed rejection of all submissions, and **Delayed** on uncertain delivery. Reevaluate on a monitor update. Preserve any missed deadline even if later evidence changes the answer. Count only verified winners. Show partial coverage with separate missing, processing and delayed sites. With zero winners reserve **No data** for confirmed unavailability. Unknown service state must not start a missing-generation pause or earn detector credit.

## Controls and operations

| Identity | Minimum access |
| --- | --- |
| Simulator and collectors | Submit for their own sites or sources only. Keep the hidden scenario separate. |
| Intake and subscriptions | Intake publishes. Dedicated delivery identities write to the designated raw dataset or archive. No interactive reads. |
| Modeling and builder | Modeling reads raw and writes derived data. Builder reads approved results and writes cache plus progress. No permission grants. |
| Read service and evidence writer | Read authorized data and cache through the backend. A distinct identity appends minimal evidence. Clients cannot reach either store directly. |
| Owner and recovery operator | Only owners change grants through a separate management path. Recovery is scoped to isolated replay and reviewed promotion. |

Measure receipt, publish acknowledgment, first warehouse visibility, grouped query, pointer switch, authorized channel availability and browser render separately. Alert on missed cutoffs, lost evidence, clock skew, delivery backlog, rejection spikes, cross-channel differences and stale grants. Distinguish source age from service downtime. Redact credentials, personal information, payloads and chat text in logs.

| R7 stage | H3 budget |
| --- | ---: |
| Intake | 5 s |
| Warehouse visibility | 20 s |
| Remaining grouping | 5 s |
| Queries and publication | 10 s |
| Active dashboard check | 15 s |
| Delivery and rendering | 5 s |
| **Total** | **60 s** |

The allocation has zero spare time. Warn at 35 seconds without a published result to preserve time for the dashboard. Escalate each normal-operation miss individually. Count read latency percentiles separately. A slow query cannot be excused by fast page rendering.

**Recovery procedure.** Freeze promotion of suspect results. Record incident start, last valid manifest and affected scopes. Keep Pub/Sub retention beyond 24 hours including acknowledged messages. Restore isolated tables from retained messages or archived Avro. Reconcile attempts, canonical receipts, period totals, forecast inputs, warning histories and anomaly transitions. Verify scoped views and elapsed recovery time. Switch only to a validated release and preserve the previous pointer for rollback. Rebuild lost summaries from BigQuery alone. Do not assume automatic regional failover.

**Operating targets.** Use 99% monthly read availability and recovery in one hour. Count minutes with successful authorized probes per channel over all scheduled minutes. Missing probes count as failures. A correct no-data answer is a success. Report per-channel and all-channel availability. Keep readings, revisions and evidence for 13 months where permitted and technical logs for 30 days. Apply shorter rights limits to source, archive and derivative copies. Record deletion and impact on reproducibility.

**Evidence handling for review.** Store a restricted reference to the verified scope, action, result revision and time. Keep raw conversation, credentials and direct personal identifiers out of analytics. If decision evidence cannot be committed, report degraded service and withhold the unrecorded new recommendation. Serve history only if its authorization and existing evidence can be verified. Expire inaccessible pages and references along with the underlying data. Maintain an expiry manifest spanning raw inputs, summaries, evidence, backups and replay. A shorter source limit wins. Recovery must apply the manifest before promotion and flag an irreproducible interval. Restrict simulator identities and synthetic traffic to their own environment. The analytics services have no credentials or routes for plant control.

**Source qualification.** For seven Madrid dates per site check the five-minute daylight slots using the midpoint and the state actually available at each check. Require current original radiation at solar sites and current original wind and gust at wind sites. Count a missing check as a failure. Independently check forecasts each elapsed hour for the entire next local day and, for wind, all complete hourly periods in the planning horizon. Include all variables required for that site. A passing site needs at least 60% of daylight checks and 95% of hourly checks, evaluated from counts before rounding. Report unsupported day or hour coverage, longest gaps, usable consecutive solar sequences and attribution separately. A zero denominator is inconclusive. Require an alternative location or source and repeat the study on failure. See [C75](../test-plan.md#operational-boundaries).

**Cost.** Track billed bytes, query count, Firestore reads/writes, CPU time, storage, logs and network usage per active hour. Compare costs under the same trace. The €10 monthly pilot planning target gives warning points of €5, €8 and €10. Alerts do not cap charges. Price sustained capacity and any load trial separately. No live collection, provider commitment, spend or deployment is part of D1.
