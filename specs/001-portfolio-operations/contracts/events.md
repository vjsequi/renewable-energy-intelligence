# D1 · Intake and source contracts

[Field dictionary](../data-model.md) · [Test cases](../test-plan.md) · ADR-0004

## Producers and clocks

| Producer | Trigger | Contract |
| --- | --- | --- |
| Simulator | UTC every five minutes | Emit six separate reports at the scheduled end instant. Bind the input manifest, seed, scenario, configuration version and weather references to that tick. Retry with the same body. |
| Station collector | Proposed shared request every two minutes, subject to provider approval | Read one feed for the candidate stations. Preserve station, original quality, unit, observation time, first retrieval and corrections. Normalize solar radiation to W/m², wind and gusts to m/s and temperature to °C. |
| Forecast collector | Proposed hourly check | Preserve source, model, location, issued time if known, first retrieval, validity, horizon and variable support. Use one immutable run per distinct provider version. Repeated downloads retain original age. |

Pilot coordinates and station mappings require verification before live use. Fixtures may use fictional coordinates. Keep a versioned source register with attribution, terms, permitted reuse, retention, unit conventions and review date. Disable collection from unqualified sources. Isolate synthetic capacity fixtures from the public collectors.

The simulator models daylight and a site-specific power response, adds repeatable variability and injects outages or faults before averaging. A missing station input switches the generator to an independent seeded profile. Record driver provenance and keep fault labels in the test harness. Neither labels nor synthetic weather can enter the assessment inputs. Test scenarios include healthy, cloudy, sustained fault, planned stop, delayed input, duplicate, correction and network loss.

## Authenticated submission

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
| `forecast` | `id, source, location, issued, first_seen, part, parts, predictions[]` | One run or part. Use 1-based part numbers. Each prediction has `site, start, radiation, wind10, gust, rain, hub_wind`. Null marks a missing variable. One hour is [start, start + 1 elapsed hour). |

Collect each station sample once even when several sites share it. Preserve the raw response. In long-format staging resolve the pair (`source`, `station`) to the internal station ID. Isolate unknown pairs with a reason. Site assignments apply downstream in the [versioned bridge](../data-model.md#station-assignments). A change of assignment does not rewrite station observations.

Store a provider's raw units, timestamp conventions and validity alongside normalized values. Convert preceding-hour accumulations to the correct start instant. Reject ambiguous local instants, negative wind speeds, incompatible units and off-grid generation. Valid subzero temperatures are allowed. If a provider omits issue time use null and label age as inferred. A repeated provider version with a changed body requires a distinct revision. Identify runs without published IDs by source, model, location, validity and canonical content, excluding retrieval metadata.

## Schema evolution

The owner selected backward compatibility and coexistence during migration. D1 proposes the following contract. The `v1` in `/v1/submissions` identifies the HTTP envelope version. The positive integer `schema` identifies the major version of the payload for its `kind`. The payloads above are major version 1. Generation, observation and forecast can evolve independently.

| Change | Version rule | Worked example |
| --- | --- | --- |
| Add an optional field while preserving existing meanings and valid messages | Keep the current major version. Older readers ignore the addition and the archive preserves it. A missing optional value stays null. | An optional `inverter_temperature_c` can accompany `power_mw` under schema 1. Its absence never implies 0 °C. |
| Require a new field, remove or rename an existing field, or change its type, unit or interpretation | Assign a new major version and provide a separate mapping to the common model. | A hypothetical generation schema 2 replaces `power_mw` with `power_kw`. Staging converts 4,200 kW to 4.2 MW. |

These examples are compatibility fixtures only. The pilot starts with schema 1. No new sensor or sender upgrade is required.

1. **Prepare readers first.** Maintain a versioned list of supported (kind, major) pairs, validators and dbt mappings. Validate old and new fixtures against the same units, time boundaries and coverage before enabling a major. Reject missing, malformed, unsupported or retired live versions with `400` and an explicit reason before publishing. Never guess a unit from the value or retry against a different schema. Unknown optional payload fields cannot override identity, time, permissions or required fields.
2. **Migrate producers independently.** Accept enabled majors together. Preserve each original envelope and receipt. Select the matching staging mapping, then apply one set of receipt, correction and slot rules across versions. A retry preserves the original body, major and submission ID. A changed reading requires a new submission ID. A higher schema version never takes precedence over a later valid correction. Never key a generation slot by schema.
3. **Retire live versions separately from replay.** Track submissions and rejections by producer, kind and major. Switch new submissions back to the prior supported version if validation fails. Keep both readers for outstanding retries. Retire a live major only after producers migrate and pending sends drain. Retain its decoder and release references for the lifetime of replayable evidence. Replay retains original receipt times and identities. If a mapping is missing, isolate the affected inputs and flag incomplete recovery.

See [C31–C33](../test-plan.md#schema-evolution) for the proposed checks.

## Acknowledgment and correction order

1. At entry, capture the immutable UTC receipt instant and unique attempt ID. Validate the caller and body. Never accept a client-supplied receipt clock. Record invalid authenticated inputs separately, including reason and identity.
2. Publish the envelope plus verified producer, attempt ID, body fingerprint and receipt time. Respond `202 Accepted` with attempt ID, submission, receipt time and publication reference only after publication confirmation. This confirms durable handoff. Typed validation can still isolate a report. A timeout or `503` leaves delivery uncertain. Retry with the original submission ID and bounded backoff. Preserve the earliest receipt of the accepted submission across redeliveries.
3. Reject malformed or unsupported messages with `400`, invalid values with `422`, missing identity with `401`, denied scope with `403` and excessive size with `413`. Do not retry an unchanged permanent error. Respect `429` retry guidance. Resolve retries and ordering downstream in BigQuery. Intake needs no receipt journal. If a producer reuses a submission ID with changed content, isolate the conflicting copy during reconciliation and alert. Preserve the established original. If origin cannot be determined, withhold the disputed value for review.
4. Broker redelivery of the same attempt has no business effect. Count a sender retry with the same producer, submission and fingerprint once for monitoring per distinct additional attempt. For a new submission with the same current reading, count the duplicate without changing energy. Rank distinct eligible submissions for the same site and end by original receipt. A → B → retry of A keeps B. A deliberate correction back to the original value needs a new identity C. Retain the old values, order evidence and late flags.
5. Equal or uncertain receipt order for conflicting values requires explicit resolution. Keep the last unambiguous revision visibly delayed or report an unavailable assessment. No arbitrary ID tie-break, warehouse load time or replay clock may determine the winner. Capture clock skew and test concurrent intake across instances. Reopen ADR-0004 if original order cannot be proven.
6. Group accepted inputs by affected periods. Keep pending obligations by identity and original deadline until the raw input is queryable, evidence is consistent and serving is verified. Record each attempt against its original deadline. A replay cannot restart R7.

## Report clock

Use the scheduled interval end as due time. At exactly due + 120 seconds include valid receipts stamped at or before that instant. An unreceived report becomes **Unavailable**. A confirmed receipt still in transit is **Processing** until published, with delivery delay flagged if it misses R7. During a pipeline outage or uncertain delivery, indicate a processing delay and the last verified time. Never infer site silence solely from an absent warehouse row.

The read path needs evidence of confirmed intake independent of warehouse visibility. Use the outstanding change subscription and receipt reconciliation described in [operations](operations.md). A backlog or unverifiable intake watermark makes silence uncertain. Prove this distinction on the direct and cached paths, or reopen delivery design. A late report restores only its original slot and recalculates dependent results. Keep receipt delay and the previous display in the audit history.
