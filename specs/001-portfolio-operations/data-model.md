# D1 · Data model and metric definitions

[Design](plan.md) · [Event contract](contracts/events.md) · [Decision rules](contracts/decisions.md) · [Read contract](contracts/reads.md)

All fields below are required unless marked optional. IDs are opaque nonempty strings. Time means a UTC TIMESTAMP with microsecond precision, serialized as RFC 3339 with offset. Day is a Madrid DATE. Use exact NUMERIC values for decimal inputs. Keep unrounded rational components such as MW and elapsed seconds through aggregation. Round only for presentation. Lists are ordered, deduplicated IDs unless noted.

## Logical entities

These field names are the canonical task references. A raw event has one typed payload. Facts use a specific revision of the site configuration. Any reference to site, run, observation, receipt or revision must resolve before serving it.

| Entity and grain | Typed fields and invariants |
| --- | --- |
| **Site** · one configuration per site and effective start | `Site.id` ID, `Site.since` time inclusive, `Site.until` optional time exclusive, `Site.tech` solar or wind, `Site.rating_mw` positive decimal, `Site.location` approved coordinates in decimal degrees, `Site.zone` Europe/Madrid. No overlapping versions. Effective intervals align to five-minute boundaries. |
| **Station** · one weather station | `Station.id` stable internal ID, `Station.provider` source ID, `Station.external_id` provider station code as text, `Station.name` display name, `Station.latitude` decimal degrees from −90 to 90, `Station.longitude` decimal degrees from −180 to 180. Unique provider and external ID pair. |
| **SiteStation** · one effective assignment per site and start in a configuration revision | `SiteStation.site` site ID, `SiteStation.station` internal station ID, `SiteStation.priority` integer 1 (primary only), `SiteStation.since` inclusive UTC time, `SiteStation.until` optional exclusive UTC time, `SiteStation.revision` configuration revision ID. |
| **Grant** · one active assignment version | `Grant.subject` opaque verified account reference, `Grant.sites` site set, `Grant.actions` decision set, `Grant.version` ID, `Grant.expires` time. Keep grants outside the analytical facts. Empty or expired grants deny access. |
| **Receipt** · one published attempt | `Receipt.id` unique attempt ID, `Receipt.submission` stable source ID scoped to producer, `Receipt.producer` verified source ID, `Receipt.kind` generation, observation or forecast, `Receipt.at` intake time, `Receipt.body_id` immutable payload fingerprint, `Receipt.schema` version 1. Preserve publication metadata and original body separately. |
| **Generation** · one distinct submission | `Generation.site` ID, `Generation.end` time on a five-minute grid, `Generation.power_mw` decimal from zero through site rating, `Generation.receipt` canonical receipt ID, `Generation.scenario` versioned simulation reference. Key for selecting one value is site and end instant. |
| **Observation** · one station variable, measurement instant and revision | `Observation.station` internal station ID, `Observation.measured` time, `Observation.variable` radiation, temperature, wind or gust, `Observation.value` decimal in canonical units, `Observation.quality` original-valid, invalid or derived, `Observation.receipt` ID. Only eligible original observations can justify solar decisions. |
| **Run** · one distinct forecast version per source and location | `Run.id` ID, `Run.source` provider ID, `Run.location` location ID, `Run.issued` optional time, `Run.first_seen` earliest retrieval time, `Run.receipt` ID. Preserve first retrieval on repeat. Future-issued runs are ineligible at evaluation. |
| **Prediction** · one site and hour in a run | `Prediction.run` run ID, `Prediction.site` ID, `Prediction.start` UTC whole hour, `Prediction.radiation` optional mean W/m², `Prediction.wind10` optional mean m/s, `Prediction.gust` optional maximum m/s, `Prediction.rain` optional total mm, `Prediction.hub_wind` optional mean m/s. All present values nonnegative. Absent variables stay null. |
| **Outage** · one planned interval per site and revision | `Outage.site` ID, `Outage.start` inclusive time, `Outage.end` later exclusive time, `Outage.known` time first available, `Outage.revision` ID. Retain successive changes. |
| **Slot** · one expected active site interval at a revision | `Slot.site` ID, `Slot.end` UTC grid time, `Slot.chosen` optional receipt ID, `Slot.state` awaiting, processing, available, unavailable or delayed, `Slot.revision` ID. Only available slots contribute to production. |
| **Warning** · one solar assessment per site, interval and revision | `Warning.site` solar ID, `Warning.end` slot end, `Warning.expected_mw` optional decimal, `Warning.shortfall` optional fraction, `Warning.state` clear, active or pending, `Warning.streaks` two nonnegative counters for opening and recovery, `Warning.evidence` revision ID. |
| **Window** · one wind comparison candidate | `Window.site` wind ID, `Window.run` run ID, `Window.start` UTC whole hour, `Window.status` candidate, failed or unknown, `Window.reasons` ordered list of hour, condition and margin or gap, `Window.evidence` revision ID. |
| **Outlook** · one site and elapsed hour per estimate | `Outlook.day` target day, `Outlook.site` ID, `Outlook.start` UTC hour, `Outlook.cutoff` time, `Outlook.run` optional run ID, `Outlook.mwh` optional nonnegative decimal, `Outlook.case` central, lower-input or higher-input, `Outlook.kind` frozen or latest, `Outlook.evidence` revision ID. Missing amount requires an exclusion reason. |
| **Evidence** · one immutable assessment or displayed decision version | `Evidence.id` revision ID, `Evidence.at` evaluation time, `Evidence.inputs` versioned source and configuration references, `Evidence.release` model release ID, `Evidence.scope` opaque scope reference, `Evidence.reasons` ordered reason codes, `Evidence.previous` optional predecessor ID. Preserve a restricted result snapshot or reproducible values alongside these fields. |
| **Summary** · one authorized query result generation | `Summary.scope` authorized scope and filter fingerprint, `Summary.revision` evidence ID, `Summary.epoch` increasing publication generation per scope, `Summary.next_change` earliest status deadline, `Summary.pages` ordered immutable page IDs. Only a verified manifest can be active. |

## Station assignments

The bridge is the sole source of site-to-station relationships. Changing station keeps the site's capacity history intact. Multiple sites may share a station. The [pilot station list](spec.md#pilot-data-and-source-checks) contains candidates pending qualification.

1. For a selected configuration revision, require exactly one primary for every active site at every five-minute slot start. Require valid site and station references. Align changes to the UTC five-minute grid. Reject gaps, overlapping assignments, duplicate starts, secondary priorities and end times at or before the start. A null end means open-ended.
2. Resolve the row using the **start** of the generation slot, calculated as its end minus five minutes. For a switch from A to B at 10:00, the reading ending 10:00 uses A. The reading ending 10:05 uses B. Delivery time cannot change that choice.
3. Validate a replacement configuration before activation. Retain prior revisions. Record the selected assignment revision, station and per-variable observation references in the decision evidence. A replay uses its original configuration. A retrospective correction creates new evidence for affected intervals and preserves earlier results.
4. Keep generation independent of weather joins. On an unresolved mapping, signal a configuration error and withhold the weather assessment. Missing or stale station data never triggers an automatic switch. Forecast locations remain independent of observation station assignments.

## Physical organization in BigQuery

| Model group | Materialization and grain | Validation and rebuild behavior |
| --- | --- | --- |
| `raw.attempts`, `raw.weather` | Append-only by ingestion date, clustered on source and submission. Keep transport metadata and raw values. | Preserve retries. Reconcile exported identities with independent archive batches. Invalid payloads remain restricted. |
| `ref.site_versions`, `ref.outages`, `ref.calendar` | Versioned tables. Calendar contains UTC slot edges, local day, hour start instant, offset and sequence. | Unique active site version at slot start. Intersect selected periods with site lifetimes. Avoid a Cartesian join to inactive sites. |
| `dim_weather_station`, `bridge_site_weather_station` | Station dimension and effective-dated bridge. Each configuration revision resolves to a complete assignment history. | Enforce the station and assignment constraints above before activating a revision. |
| `stg_receipts`, `stg_rejections`, `stg_generation`, `stg_observations`, `stg_runs`, `stg_predictions` | dbt views remove broker redeliveries and identify distinct submissions. Raw-to-typed parsing is lossless for valid data. | Record invalid reason and lineage. One valid canonical receipt per submission. Detect conflicting reuse before computing winners. |
| `stg_observations` → `int_site_weather` | Stage one row per station, variable, instant and revision. Select eligible observations separately by variable, then pivot to one row per site and slot for the requested revision and evaluation time. | Each variable retains its own measurement time, quality and source reference. Join only the resolved row to the slot. Neither shared stations nor multiple variables may multiply generation. |
| `int_winners` → `fct_slots` | Live views over current raw data plus expected sites and calendar. Left join one winning submission per site and UTC end. | Validate slot uniqueness and expected counts. Select by original receipt order as of the requested revision. |
| `fct_hourly`, `fct_daily` | Incremental historical summaries keyed by site and UTC hour or local day and revision. Partition by reporting date, cluster by site. | Changed input identities reopen original periods even when older than the current partition. Use a live override until the affected partition has caught up. Never sum both versions. |
| `fct_assessments`, `fct_windows`, `fct_outlooks`, `fct_scores` | Decision records keyed by evidence and the grain above. Scores are per target day, group, forecast revision and actual revision. | Preserve previous versions. Keep frozen rows immutable. A corrected actual updates the score revision alone. |
| `audit.evidence`, `audit.reconciliation` | Append-only, restricted by role and retention. Track expected receipts, warehouse and archive membership, published generation and decision identity. | Require a model release and input references for each outcome. Alert on unexplained differences. |

Only configuration and grants define the population. Never infer expected counts from received facts. For a requested revision, freeze one input membership set, release and evaluation instant across metric and evidence reads. A release manifest identifies immutable input sets or a reproducible snapshot and exclusions. Advance historical checkpoints only after validation. For a late input, recompute its slot, affected periods and dependent decisions. Reevaluate the solar sequence from the preceding stable state until state and counters converge or the present is reached.

## Shared semantic layer

The service supplies authorized site IDs, period, grain, revision, scenario and forecast kind as bound filters. Apply authorization inside the fact selection before grouping. Roll up over one eligible row per key. Join evidence after aggregation to avoid multiplying facts. Dimensions are site, technology, UTC interval, local day and offset-qualified hour, plus run, case and forecast kind for outlooks.

| MetricFlow name | Definition | Allowed grain and exceptional result |
| --- | --- | --- |
| `power_mw` | Sum available average MW across authorized sites for exactly one end instant | Site, technology or portfolio at one slot. Reject a multi-time sum. |
| `energy_mwh` | Sum eligible MW × elapsed seconds, then divide by 3,600. Every slot lasts 300 seconds. | Site, technology or portfolio over elapsed slots. Zero eligible rows yields null. |
| `reported`, `expected`, `coverage` | Count chosen slots, count expected slots, divide the former by the latter. | Compute from counts at requested grain. No authorized population yields no result. Full means equal counts, regardless of rounding. |
| `forecast_mwh`, `forecast_coverage` | Sum eligible MWh for one case and kind. Divide eligible site-hours by expected site-hours. | Exclude missing rows from the numerator. Never add alternative cases or versions together. |
| `mae_mwh`, `bias_mwh` | Average absolute and signed daily forecast-minus-actual errors respectively. | Compute daily differences after grouping. Show eligible day count. No eligible days yields null. |

Expose warning and window state through the same revision of dbt evidence. No second formula runs in Firestore, a client or a chat prompt. Present MW and MWh with up to three decimal places by default and coverage with two percentage decimals. Use exact values for limits and retain units and counts in all channels.
