# D1 · Proposed work by outcome

**All tasks are pending owner review.** H3 approval allows this plan only. Before building, review the [contracts](plan.md), [test plan](test-plan.md), applicable B1 assumptions and task selection. Require separate authority for live resources, spending and deployment. Paths below describe future work on an approved branch. [Traceability](traceability.md) provides the requirement and case index.

## Phase 1 · Setup

- [ ] T001 Define the isolated Python 3.12 environment in `pyproject.toml` and `uv.lock`, pin compatible dbt, BigQuery adapter, MetricFlow and test dependencies, and record offline parse and compile evidence in `ops/compatibility.md`.
- [ ] T002 [P] Create the deterministic clock, synthetic identity fixtures, offline network guard and independent evidence harness in `tests/conftest.py` and `tests/fixtures/manifest.json`.
- [ ] T003 [P] Define the six fictional sites, effective dates, capacities, source and qualification register in `config/sites.yaml`, `config/stations.yaml`, `config/assignments.yaml` and `config/sources.yaml` using [data-model.md](data-model.md) fields `Site.id`, `Site.since`, `Site.until`, `Site.tech`, `Site.rating_mw`, `Site.performance_factor`, `Site.location`, `Site.zone`.

## Phase 2 · Shared foundation

- [ ] T004 [P] Write failing C01–C09 and C27 ingestion, retry and time tests in `tests/contract/test_intake.py` and `tests/unit/test_calendar.py` using independent slot counts and totals. Exercise C31–C33 with old and new reader fixtures in `tests/contract/test_schema_evolution.py`. Cover C34–C35 in `tests/contract/test_quarantine.py`.
- [ ] T005 [P] Write failing C10, C13, C15, C16 and C25 source identity, age and availability checks in `tests/contract/test_weather.py`. Cover C28–C30 in `tests/unit/test_station_assignments.py`.
- [ ] T006 [P] Define failing C19–C22 access, response, revision, page and deadline tests in `tests/contract/test_decisions.py` and `tests/integration/test_summary.py`.
- [ ] T007 Implement authenticated publication, attempt identity, uncertainty handling and original receipt evidence for downstream ordering in `services/intake/accept.py` using [data-model.md](data-model.md) fields `Receipt.id`, `Receipt.submission`, `Receipt.producer`, `Receipt.kind`, `Receipt.at`, `Receipt.body_id`, `Receipt.schema`. Validate enabled kind and major pairs using `config/event_schemas.yaml`. Exercise lost acknowledgments and concurrent order before dependent builds.
- [ ] T008 Implement deterministic simulated production and retry fixtures in `simulator/gateways.py` with hidden truth in `tests/fixtures/scenarios.json` using [data-model.md](data-model.md) fields `Generation.site`, `Generation.end`, `Generation.power_mw`, `Generation.receipt`, `Generation.scenario` and [data-model.md](data-model.md) fields `Outage.site`, `Outage.start`, `Outage.end`, `Outage.known`, `Outage.revision`.
- [ ] T009 Implement offline source adapters, independent clock handling, unit normalization and missing-variable handling in `collectors/stations.py` and `collectors/forecasts.py` using [data-model.md](data-model.md) fields `Observation.station`, `Observation.measured`, `Observation.variable`, `Observation.value`, `Observation.quality`, `Observation.receipt` and [data-model.md](data-model.md) fields `Run.id`, `Run.source`, `Run.location`, `Run.issued`, `Run.first_seen`, `Run.receipt` and [data-model.md](data-model.md) fields `Prediction.run`, `Prediction.site`, `Prediction.start`, `Prediction.radiation`, `Prediction.wind10`, `Prediction.gust`, `Prediction.rain`, `Prediction.hub_wind`.
- [ ] T010 Define independent delivery and isolated replay configuration in `ops/delivery.yaml` and reconciliation of instance epochs, closing records and receipts in `services/intake/progress.py`. Demonstrate receipt completeness or reopen ADR-0004.
- [ ] T011 Model typed staging, rejection reasons and receipt winners in `analytics/models/staging/stg_receipts.sql` and `analytics/models/intermediate/int_winners.sql`. Normalize supported payload majors to one analytical model before selecting slot winners. Define long-format weather staging and data checks in `analytics/models/staging/sources.yml`. Build `analytics/models/reference/dim_weather_station.sql` and `analytics/models/reference/bridge_site_weather_station.sql` with [data-model.md](data-model.md) fields `Station.id`, `Station.provider`, `Station.external_id`, `Station.name`, `Station.latitude`, `Station.longitude`, `SiteStation.site`, `SiteStation.station`, `SiteStation.priority`, `SiteStation.since`, `SiteStation.until`, `SiteStation.revision`. Validate temporal coverage before activation. Isolate invalid items in `analytics/models/staging/stg_rejections.sql` and retain replay-safe case history in `analytics/models/audit/quarantine.sql` with [data-model.md](data-model.md) fields `Quarantine.id`, `Quarantine.receipt`, `Quarantine.item`, `Quarantine.measured`, `Quarantine.rule`, `Quarantine.reason`, `Quarantine.detected`, `Quarantine.state`, `Quarantine.changed`, `Quarantine.correction`.
- [ ] T012 Build the Madrid calendar, expected slots, corrected energy and affected historical summaries in `analytics/models/marts/fct_slots.sql` and `analytics/models/marts/fct_daily.sql`, with [data-model.md](data-model.md) fields `Slot.site`, `Slot.end`, `Slot.chosen`, `Slot.state`, `Slot.revision`. Resolve the primary assignment and pivot observations in `analytics/models/intermediate/int_site_weather.sql` without changing the generation grain.
- [ ] T013 Implement shared metrics, denominators, null results and grain restrictions in `analytics/semantic/generation.yml` and validate scoped SQL in `tests/integration/test_metrics.py`.
- [ ] T014 Implement verified user scope, grant lookup and fail-closed authorization in `services/read/grants.py` using [data-model.md](data-model.md) fields `Grant.subject`, `Grant.sites`, `Grant.actions`, `Grant.version`, `Grant.expires`.
- [ ] T015 Implement versioned decision lineage and restricted evidence writing in `services/evidence/record.py` using [data-model.md](data-model.md) fields `Evidence.id`, `Evidence.at`, `Evidence.inputs`, `Evidence.release`, `Evidence.scope`, `Evidence.reasons`, `Evidence.previous`.
- [ ] T016 Define the allowed questions, authorized direct reads, evidence and error responses in `services/read/query.py`. Expose consistent adapters in `clients/dashboard/overview.js`, `clients/chat/questions.py` and `clients/mcp/tools.py`.
- [ ] T017 Implement grouped refresh, assignment revision invalidation, verified input sets, page staging, conditional promotion and bounded shared fallback in `services/summary/publish.py` with [data-model.md](data-model.md) fields `Summary.scope`, `Summary.revision`, `Summary.epoch`, `Summary.next_change`, `Summary.pages`.
- [ ] T018 Implement deadline-aware response versions and authorized conditional reads in `services/read/versions.py`, plus active polling and immediate resume in `clients/dashboard/refresh.js`. Prove direct and cached results match before each story.

## Phase 3 · US1 · Solar investigations · P1

**Goal** — explain which solar site deserves investigation. Independently demonstrate one unexplained decline, one weather-driven decline, an expired observation, recovery and a suspected frozen meter using C10–C13 and C36–C42.

- [ ] T019 [P] [US1] Write failing threshold, missing-evidence and correction tests in `tests/unit/test_solar.py`. Include C43–C50 site defaults, overrides, validation, replay, opening and recovery boundaries, threshold changes, weather expiry and missing or late generation. Cover C36–C42, including confidence before rounding and independent changes to the opening count, radiation range and recovery count, using hidden fault fixtures and independent energy calculations in `tests/unit/test_anomalies.py`.
- [ ] T020 [P] [US1] Specify investigation evidence, pending warnings, sensor confidence, independent reasons and site isolation across all adapters in `tests/contract/test_solar.py`.
- [ ] T021 [US1] Build the assessment using the site factor at slot start, exclusion reasons, warning counters and replay sequence in `analytics/models/marts/fct_assessments.sql` with [data-model.md](data-model.md) fields `Warning.site`, `Warning.end`, `Warning.expected_mw`, `Warning.shortfall`, `Warning.state`, `Warning.streaks`, `Warning.evidence`. Validate versioned settings in `analytics/seeds/anomaly_rules.csv` with [data-model.md](data-model.md) fields `AnomalyRule.min_expected_fraction`, `AnomalyRule.opening_shortfall_fraction`, `AnomalyRule.opening_readings`, `AnomalyRule.recovery_shortfall_fraction`, `AnomalyRule.consecutive_readings`, `AnomalyRule.min_radiation_range_w_m2`, `AnomalyRule.recovery_readings`. Derive opening and recovery durations from counts and cadence. Apply the strict recovery comparison before rounding. Track meter recovery separately from shortfall recovery. On radiation expiry or confirmed missing generation preserve the solar case and reset its recovery count. Reassess late generation in measurement order. Evaluate the meter rule and reuse the solar assessment in `analytics/models/intermediate/int_anomalies.sql`. Append distinct transitions in `analytics/models/marts/fct_anomaly_history.sql` with [data-model.md](data-model.md) fields `Anomaly.id`, `Anomaly.site`, `Anomaly.rule`, `Anomaly.version`, `Anomaly.open_end`, `Anomaly.detected`, `Anomaly.transition`, `Anomaly.effective`, `Anomaly.state`, `Anomaly.sensor_confidence`, `Anomaly.evidence`, `Anomaly.supersedes`.
- [ ] T022 [US1] Bind scoped investigation results to `services/read/solar.py` and `clients/dashboard/solar.js`, including the applied performance factor, last assessment, ranking and grouped anomaly reasons with independent states and confidence on the meter reason only.
- [ ] T023 [US1] Compare the same revision and corrected evidence through all channels in `tests/integration/test_solar.py` and retain the independent fixture result. Verify C49–C50 on both serving paths, including automatic resumption, history after backfill and preservation of the newer reading. Verify C36–C42 history, replay, permissions and unchanged metric grain in `tests/integration/test_anomalies.py`.

## Phase 4 · US2 · Wind windows · P2

**Goal** — compare fictional maintenance periods. Independently demonstrate inclusive limits, an interruption, a missing hour, a tie and a revised run using C14–C15.

- [ ] T024 [P] [US2] Write failing continuity, forecast-age and limit tests in `tests/unit/test_windows.py`.
- [ ] T025 [P] [US2] Specify pinning, unknowns, margins and no-authorization messaging in `tests/contract/test_windows.py`.
- [ ] T026 [US2] Compute elapsed windows, violations, margin evidence and rankings in `analytics/models/marts/fct_windows.sql` with [data-model.md](data-model.md) fields `Window.site`, `Window.run`, `Window.start`, `Window.status`, `Window.reasons`, `Window.evidence`.
- [ ] T027 [US2] Bind pinned comparisons and explicit refresh to `services/read/windows.py` and `clients/dashboard/windows.js`.
- [ ] T028 [US2] Compare all adapters across a run change and both clock transitions in `tests/integration/test_windows.py`.

## Phase 5 · US3 · Portfolio outlook · P3

**Goal** — explain the estimate available at cutoff. Independently demonstrate C16–C18 with an unavailable later run, missing site-hour, revised actual and separately preserved estimate.

- [ ] T029 [P] [US3] Write failing cutoff, outage, curve, day-length and accuracy tests in `tests/unit/test_outlook.py`. Cover the C44 configuration change across cutoff.
- [ ] T030 [P] [US3] Specify scope, version and partial-coverage examples in `tests/contract/test_outlook.py`.
- [ ] T031 [US3] Build frozen and latest projected site-hours with the site factors known at each cutoff, attribution and missed-cutoff handling in `analytics/models/marts/fct_outlooks.sql` and `services/summary/freeze.py` using [data-model.md](data-model.md) fields `Outlook.day`, `Outlook.site`, `Outlook.start`, `Outlook.cutoff`, `Outlook.run`, `Outlook.mwh`, `Outlook.case`, `Outlook.kind`, `Outlook.evidence`.
- [ ] T032 [US3] Build eligible comparison pairs and error metrics in `analytics/models/marts/fct_scores.sql` and `analytics/semantic/outlook.yml`. Preserve score revisions.
- [ ] T033 [US3] Bind forecast and accuracy responses to `services/read/outlook.py` and `clients/dashboard/outlook.js`.
- [ ] T034 [US3] Compare all adapters, persistence exclusions and corrected actuals in `tests/integration/test_outlook.py`.

## Phase 6 · Cross-cutting qualification

- [ ] T035 [P] Add keyboard, focus, accessible status, denial, expiration and cross-interface regression checks in `tests/integration/test_clients.py`. Run C19–C22.
- [ ] T036 [P] Prepare isolated C23 direct and cached trials in `tests/load/portfolio.py` with per-report deadlines, scoped coverage and cost counters. Record separately authorized measurements in `ops/capacity.md`.
- [ ] T037 [P] Define C24 and C33 replay, decoder retention, live version retirement and rollback drills in `tests/integration/test_recovery.py` and `ops/recovery.md`. Record failure evidence and restored scope.
- [ ] T038 [P] Define C25–C26 source, regional cost, alert and deletion qualification in `ops/qualification.md` and `tests/integration/test_retention.py`. Record external checks only after separate authorization.
- [ ] T039 Establish the independent QA evidence index and operator validation record in `ops/validation.md`. Retain all failures and reference exact revisions. Leave release to separate human review.

## Dependencies and incremental delivery

T001 → T002 and T003 → T004–T006 → T007–T018. Run contract and unit cases before the implementation they constrain. T007 and T010 must establish reliable order and silence detection before relying on live facts. T013 consumes T011–T012. T016 requires T013–T015. T017–T018 require T016.

All stories depend on the foundation. The first proposed demonstration is US1 plus shared reporting. US2 and US3 may then proceed independently against the common model. Keep the forecast calculation independent of any active warning. Within a story, the two [P] tasks use different files and can proceed together, for example T019 with T020, T024 with T025, and T029 with T030. Complete each pair before its model and adapter tasks. Qualification follows the three demonstrations. T039 follows T035–T038.

All three outcomes remain in the pilot. Independent QA and business validation follow development, with separate review before release.
