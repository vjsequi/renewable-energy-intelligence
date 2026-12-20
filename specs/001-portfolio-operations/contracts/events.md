# D1 · Intake and source contracts

[Field dictionary](../data-model.md) · [Test cases](../test-plan.md) · ADR-0004

## Producers and clocks

| Producer | Trigger | Contract |
| --- | --- | --- |
| Simulator | UTC every five minutes | Emit six separate reports at the scheduled end instant. Bind the input manifest, seed, scenario, configuration version and weather references to that tick. Retry with the same body. |
| Station collector | Shared request every two minutes, subject to provider approval | Read one feed for the candidate stations. Preserve station, original quality, unit, observation time, first retrieval and corrections. Normalize solar radiation to W/m², wind and gusts to m/s and temperature to °C. |
| Forecast collector | Hourly check | Preserve source, model, location, issued time if known, first retrieval, validity, horizon and variable support. Use one immutable run per distinct provider version. Repeated downloads retain original age. |

Pilot coordinates and station mappings require verification before live use. Fixtures may use fictional coordinates. Keep a versioned source register with attribution, terms, permitted reuse, retention, unit conventions and review date. Disable collection from unqualified sources. Isolate synthetic capacity fixtures from the public collectors.

The simulator models daylight and a site-specific power response, adds repeatable variability and injects outages or faults before averaging. A missing station input switches the generator to an independent seeded profile. Record driver provenance and keep fault labels in the test harness. Neither labels nor synthetic weather can enter the assessment inputs. Test scenarios include healthy, cloudy, sustained fault, planned stop, delayed input, duplicate, correction and network loss.

### Repeatable simulation

For each site and scheduled end, persist an immutable fixture manifest before delivery. Pin generator version, input references, site configuration, seed and clock. Generate five one-minute mean MW values. At each minute apply a versioned site response to the selected weather driver, then seeded variation, the scenario multiplier and the available fraction of that minute. Bound the healthy response to the installed rating and enforce a final range of zero to rating. The reported average is the sum of those five values divided by five. Model a frozen meter by repeating a previously reported valid average. Apply transport faults after creating the report. An intentional invalid data fixture bypasses normal bounds only in isolation.

Keep truth labels, minute values and expected faults in the restricted test manifest. Use an opaque scenario reference on the wire. The assessment reads only the winning simulated MW, configuration and eligible independent station evidence. Never compare a simulated injection with itself to determine success. [C27](../test-plan.md) checks reproducibility and separation.

## Authenticated submission

**[SEC-01 · Owner decision, 20 December 2026](../security/security-requirements.md).** Each generating site has its own independently authenticated producer identity. The six pilot senders can each submit generation only for their own site, including retries and corrections. Apply [the site check](../security/security-architecture.md#site-enforcement) before publication. Duplicate handling and ordering remain downstream.

**Binding check (CTRL-01, CTRL-08).** Run S01, S02, S03, W01, W02 and W03 under six separate attached service accounts. A scheduler may trigger a fixed site job only. Validate the short-lived token signature, issuer, intake audience, expiry and environment. Match the current principal, site and generation permission on every attempt before publication, including retries, corrections and unexpired tokens after suspension. Derive a stable producer ID across rotation. Weather collectors have separate source and message-kind bindings. Give senders no broker, impersonation, store or grant rights.

Record an opaque authorization reference with the attempt, preserving the principal reference, policy revision, UTC time, action and decision in restricted audit storage. Return `401` for absent or invalid credentials, `403` for a verified but disallowed claim and `503` when the policy check is unavailable. Publish nothing on any such rejection. Keep the error free of site details. Reconcile already in-flight attempts at the recorded suspension cutoff. The authorization check consumes part of the intake budget and leaves receipt ordering downstream.

`POST /v1/submissions` accepts one JSON envelope over authenticated HTTPS. Derive producer identity from the verified caller and enforce site or source rights before accepting data. Limit body size to 256 KiB for D1. Split longer forecast series into independently identified parts and track completeness by run.

```json
{
  "schema": 1,
  "submission": "demo-s01-20261219-1005-a",
  "kind": "generation",
  "payload": {
    "site": "S01",
    "end": "2026-12-19T10:05:00+01:00",
    "power_mw": 4.2,
    "scenario": "baseline-01"
  }
}
```

| Kind | Payload fields | Interpretation |
| --- | --- | --- |
| `generation` | `site, end, power_mw, scenario` | One average over the five minutes ending at `end`. A correction has a fresh submission ID. |
| `observation` | `station, measured, variable, value, quality, first_seen, source` | One variable at one instant. The adapter checks units, variable-specific bounds and quality flags. An unchanged repeated sample cannot advance `measured`. |
| `forecast` | `id, source, model, location, issued, first_seen, part, parts, predictions[]` | One run or part. Use 1-based part numbers. Each prediction has `site, start, radiation, wind10, gust, rain, hub_wind`. Null marks a missing variable. One hour is [start, start + 1 elapsed hour). |

Collect each station sample once even when several sites share it. Preserve the permitted raw response within its retention limit. In long-format staging resolve the pair (`source`, `station`) to the internal station ID. Isolate unknown pairs with a reason. Site assignments apply downstream in the [versioned bridge](../data-model.md#station-assignments). A change of assignment does not rewrite station observations.

Store a provider's raw units, timestamp conventions and validity alongside normalized values. Convert preceding-hour accumulations to the correct start instant. Reject ambiguous local instants, negative wind speeds, incompatible units and off-grid generation. Valid subzero temperatures are allowed. If a provider omits issue time use null and label age as inferred. A repeated provider version with a changed body requires a distinct revision. Identify runs without published IDs by source, model, location, validity and canonical content, excluding retrieval metadata.

## Observation and forecast revisions

**Source trust (CTRL-02).** Accept only registered HTTPS sources and redirects with verified server identity. Bind the response fingerprint, acquisition time, source register revision and permitted original to the receipts. Verify station or model, location, variable, height, units, quality, interval and clocks against that registration. Reconcile fingerprints and acquisition records against independent delivery evidence. A matching fingerprint alone cannot establish truth. Quarantine an invalid item. Stop the affected feed and open an [integrity notice](decisions.md#withdrawn-evidence) when its origin is disputed. Never substitute a different source silently.

**Observations.** Use provider, station, variable and measurement instant as the logical key. Retain the original quality and source reference. Normalize units only with a documented mapping. At a given instant use the latest authoritative provider revision available for evaluation. For a feed without revision numbers, use the first retrieval of each changed source sample in collection order. A retry of an older sample cannot undo a correction. Withhold conflicting revisions whose order cannot be established. A quality withdrawal invalidates that sample even when an earlier revision was valid. Preserve the earlier display. Rejected malformed input alone cannot withdraw valid evidence.

**Forecast assembly.** Bind the source register entry, model, location, issue, first retrieval and expected part count to one immutable run. The trusted adapter retains the original response reference, content identity and unit, height and interval conventions. Each part has a distinct submission ID and belongs to exactly one run. A retry retains that ID. Validate metadata consistency, part numbers 1 through N, and unique site and UTC hour keys. A repeat of the same part has no effect. Disputed content under a single identity blocks promotion and raises a quality incident. A provider correction creates a new run. Revalidate source provenance before any replay.

- Establish `available_at` from the first durable record that all distinct parts and their validated contents were available to the decision path. Keep the time and referenced receipts in the run manifest. It cannot precede the last required receipt or be backdated by a replay. Distinguish this clock from issue, retrieval and subsequent analytical build time.
- A missing transport part leaves the run assembling. Keep the previous eligible run and surface the delayed update. A fully delivered run can have missing hours or variables. Quarantine bad individual values and retain gaps explicitly. Once selected, the run supplies the whole site comparison or estimate, including its gaps.
- Normalize wind and radiation to hourly means, gust to hourly maximum and precipitation to hourly accumulation. Wind planning uses 10 m wind and 10 m gust. Projection uses hub-height wind, with a fictional 100 m hub for the three pilot farms. Reject a mismatched height, instantaneous sample supplied as an average, or undocumented period. Do not extrapolate between heights. Bind these choices to the model and site configuration release.

**Selection at a decision instant.** For the configured source, model and location require the issue (if present), first retrieval and proven availability at or before that instant. Rank by newest issue or, when absent, first retrieval. Break ties with the later first retrieval, then a proven provider revision order. If a tie remains disputed, return an evidence conflict. Age runs from issue or the labelled first retrieval. The six-hour limit includes equality. Never use a later collection to complete an earlier decision. See [C68–C70](../test-plan.md#forecast-selection-and-wind).

## Schema evolution

The owner selected backward compatibility and coexistence during migration. D1 uses the following contract. The `v1` in `/v1/submissions` identifies the HTTP envelope version. The positive integer `schema` identifies the major version of the payload for its `kind`. The payloads above are major version 1. Generation, observation and forecast can evolve independently.

| Change | Version rule | Worked example |
| --- | --- | --- |
| Add an optional field while preserving existing meanings and valid messages | Keep the current major version. Older readers ignore the addition and the archive preserves it. A missing optional value stays null. | An optional `inverter_temperature_c` can accompany `power_mw` under schema 1. Its absence never implies 0 °C. |
| Require a new field, remove or rename an existing field, or change its type, unit or interpretation | Assign a new major version and provide a separate mapping to the common model. | A hypothetical generation schema 2 replaces `power_mw` with `power_kw`. Staging converts 4,200 kW to 4.2 MW. |

These examples are compatibility fixtures only. The pilot starts with schema 1. No new sensor or sender upgrade is required.

1. **Prepare readers first.** Maintain a versioned list of supported (kind, major) pairs, validators and dbt mappings. Validate old and new fixtures against the same units, time boundaries and coverage before enabling a major. Reject missing, malformed, unsupported or retired live versions with `400` and an explicit reason before publishing. Never guess a unit from the value or retry against a different schema. Unknown optional payload fields cannot override identity, time, permissions or required fields.
2. **Migrate producers independently.** Accept enabled majors together. Preserve each original envelope and receipt. Select the matching staging mapping, then apply one set of receipt, correction and slot rules across versions. A retry preserves the original body, major and submission ID. A changed reading requires a new submission ID. A higher schema version never takes precedence over a later valid correction. Never key a generation slot by schema.
3. **Retire live versions separately from replay.** Track submissions and rejections by producer, kind and major. Switch new submissions back to the prior supported version if validation fails. Keep both readers for outstanding retries. Retire a live major only after producers migrate and pending sends drain. Retain its decoder and release references for the lifetime of replayable evidence. Replay retains original receipt times and identities. If a mapping is missing, isolate the affected inputs and flag incomplete recovery.

See [C31–C33](../test-plan.md#schema-evolution) for the compatibility checks.

## Acknowledgment and correction order

1. At entry, capture the immutable UTC receipt instant and unique attempt ID. Validate the caller and body. Never accept a client-supplied receipt clock. For authenticated requests rejected before publication, record the reason and permitted caller reference without logging the body.
2. Publish the envelope plus verified producer, attempt ID, authorization reference, body fingerprint and receipt time. Keep authorization metadata out of the source fingerprint so a credential rotation cannot turn a retry into a correction. Respond `202 Accepted` with attempt ID, submission, receipt time and publication reference only after publication confirmation. This confirms durable handoff. Typed validation can still isolate a report. A publish timeout or `503` after dispatch leaves delivery uncertain. A failed authorization check happens before dispatch. Retry with the original submission ID and bounded backoff. Preserve the earliest receipt of the accepted submission across redeliveries.
3. Reject malformed or unsupported messages with `400`, structurally invalid fields with `422`, missing identity with `401`, denied scope with `403` and excessive size with `413`. Do not retry an unchanged permanent error. Respect `429` retry guidance. Resolve retries and ordering downstream in BigQuery. Intake needs no receipt journal. If a producer reuses a submission ID with changed content, isolate the conflicting copy during reconciliation and alert. Preserve the established original. If origin cannot be determined, withhold the disputed value for review.
4. Broker redelivery of the same attempt has no business effect. Count a sender retry with the same producer, submission and fingerprint once for monitoring per distinct additional attempt. For a new submission with the same current reading, count the duplicate without changing energy. Rank distinct eligible submissions for the same site and end by original receipt. A → B → retry of A keeps B. A deliberate correction back to the original value needs a new identity C. Retain the old values, order evidence and late flags.
5. Equal or uncertain receipt order for conflicting values requires explicit resolution. Keep the last unambiguous revision visibly delayed or report an unavailable assessment. No arbitrary ID tie-break, warehouse load time or replay clock may determine the winner. Capture clock skew and test concurrent intake across instances. Reopen ADR-0004 if original order cannot be proven.
6. Group accepted inputs by affected periods. Keep pending obligations by identity and original deadline until the raw input is queryable, evidence is consistent and serving is verified. Record each attempt against its original deadline. A replay cannot restart R7.

## Data quarantine

Intake checks identity, scope, envelope and field structure. A structurally valid report from an authorized site can receive `202` and still fail a business rule in BigQuery. For example, 150 MW is a number but exceeds the 10 MW rating of S01 under the R43 design default. Requests refused before publication have no published receipt and do not enter this quarantine.

1. Preserve the published original in restricted raw storage. In dbt staging, validate each item independently using safe conversions and the configuration for its measurement period. Send failed items to `stg_rejections` with a reason. Exclude them before choosing valid revisions. Continue with unrelated items and sites. Keep completeness checks for multipart forecasts.
2. Record [quarantine history](../data-model.md#logical-entities) in BigQuery. Key a case by producer, submission ID, body fingerprint, item path and versioned rule. Link to the original receipt for the raw input and source. Retries and replay must preserve the first detection time and any resolution. Count distinct rejected items separately from failed rules and from plant warnings. Restrict raw access and apply the [retention rules](operations.md).
3. An invalid revision cannot displace a valid reading. If only rejected readings are known for a slot when the grace period expires, D1 returns **Unavailable** with a rejection reason and the usual coverage gap. Distinguish this from silence or an unresolved processing delay. Never substitute zero. A valid correction with a new submission ID for the same measurement restores the slot if it wins. Append a resolution linking the correction to the case and recompute affected results. Preserve original evidence.
4. A valid but unusual reading, including measured zero, remains eligible for energy and coverage. Evaluate [both anomaly rules](decisions.md#anomaly-detection) separately downstream. Neither a shortfall nor a suspected frozen sensor sends a valid reading to quarantine.

See [C34–C35](../test-plan.md#data-quarantine) for mixed inputs, corrections and replay.

## Report clock

Use the scheduled interval end as due time. At exactly due + 120 seconds include valid receipts stamped at or before that instant. An unreceived report becomes **Unavailable**. A confirmed receipt still in transit is **Processing** until published, with delivery delay flagged if it misses R7. During a pipeline outage or uncertain delivery, indicate a processing delay and the last verified time. Never infer site silence solely from an absent warehouse row.

The read path needs evidence of confirmed intake independent of warehouse visibility. Use the outstanding change subscription and receipt reconciliation described in [operations](operations.md). A backlog or unverifiable intake watermark makes silence uncertain. Prove this distinction on the direct and cached paths, or reopen delivery design. A valid late report restores only its original slot and recalculates dependent results, including the [subsequent solar warning sequence](decisions.md#solar-detection-settings). Keep receipt delay and the previous display in the audit history.
