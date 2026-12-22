# Replay weather as six virtual sites

Use this exercise to test the generation path when a site sits across a network boundary. It uses the existing [generation contract](../specs/001-portfolio-operations/contracts/events.md#authenticated-submission) and the [site identity policy](../ops/identity.yaml) on one computer. No cloud account, service account key or weather API is needed.

## Generate several months and a next-day outlook

Use Python 3.12 and the repository’s pinned analytics environment. Choose a new private output path. The default exercise runs offline and writes a single HTML file.

```bash
uv run --offline --frozen --group analytics python -m simulator.outlook --start 2026-02-01 --months 6 --seed 42 --html /tmp/rei-outlook.html
```

- Start on the first day of a month from 2026 onward. Choose one to twelve months. The six-month default creates 181 completed Madrid days and 312,696 five-minute reports. The first simulated report for each site follows its registration time. A spring clock change removes twelve reports per active site. An autumn change adds twelve.
- Change the seed for a new scenario. For a restricted demonstration append `--site S01` or repeat the option with other assigned IDs. This creates a local test role. The resulting HTML retains the authorized history even if access changes later.
- For the unrestricted exercise only, append `--warehouse /tmp/rei-season.duckdb` to retain the private DuckDB database. Otherwise the temporary warehouse is removed after export. Keep the original filename when moving a saved database. The dbt views use the file stem as their catalog name. Keep the database private because it includes all six sites and their original calculation inputs.

### How to read the example

The example clock is 18:00 on 1 August in Madrid. Tomorrow runs from midnight to midnight on 2 August. The 15:00 run was available at 15:05. The 15:55 revision reached the collector in parts at 15:58 and 16:01. The frozen forecast uses only the first run. The latest uses the revision even when it lacks an individual variable. An older run cannot fill that gap.

For each eligible hour the lower and higher scenarios multiply radiation by 0.8 and 1.2 and hub wind speed by 0.9 and 1.1. They express sensitivity without probabilities. The solar estimate applies the plant factor and capacity cap. A full dark hour still needs an hourly weather value. The fictional wind curve is zero below 3 m/s, cubic up to 12 m/s, rated from 12 to below 25 m/s and zero thereafter. A stronger wind may produce less energy. The projection splits each hour at known factor changes and maintenance boundaries. Overlapping outages reduce available time once.

The 30-day score is the mean absolute daily error and mean signed daily error for complete pairs. The comparison uses the latest complete day available before each cutoff. For the 31 July forecast the last complete day was 29 July. If the chosen day has a different local hour sequence, only the comparison loses that pair. New actuals or integrity decisions create new score evidence. A warning on a frozen input preserves its original MWh and suspends the affected score.

### Simulation and evidence

[The generator](outlook.py) combines a seasonal cycle, shared hourly weather, site variation and separate random perturbations for each forecast and simulated weather. Solar input follows the site’s sun angle. Wind uses different typical speeds by location. Each day’s synthetic weather is seeded independently. This can make repeating the last complete day a weak baseline. Neither the weather parameters nor the resulting accuracy have been calibrated against historical observations.

The generator freezes each forecast before producing the target day’s five-minute reports with the same [gateway](gateways.py) used in the sender exercises. It passes one winning report per site and interval directly to the local archive, skipping network delays, duplicates and delivery retries for this long history. Use the separate HTTPS exercise below to test those behaviours. No live weather provider, plant, cloud service or billable action is involved.

The [reader](../services/read/outlook.py) exposes `portfolio_outlook` and `forecast_accuracy`. The chat phrases are “tomorrow forecast”, “latest forecast” and “forecast accuracy”. Dashboard, chat and MCP look up the caller’s action and site grants before disclosure. The export reads the permitted scopes through the same query service. The [warehouse views](../analytics/models/marts/) retain revisions. Select one publication per estimate and one score evidence ID per date and scope before aggregating. Never pool old and corrected versions. Reopening an archive restores frozen records and actual revisions. Live runs and the current integrity register come from the trusted adapters.

## Follow the portfolio through one day

Open the [portable replay](../examples/portfolio-replay.html) locally to play without a server. To follow actual test messages arriving on loopback, use the repository's [Python setup](../README.md) with the analytics group and run the first command below. The second builds a private offline file at a fresh path.

```bash
uv run --offline --frozen --group analytics python -m simulator.portfolio_day --serve --speed 300
uv run --offline --frozen --group analytics python -m simulator.portfolio_day --html ../rei-day.html
```

Open [the local dashboard](http://127.0.0.1:8767/) and wait for dbt and the first complete batch. At 300× the scheduler targets one five-minute step per second. Processing can take longer. Use `--speed 0` for no intentional delays. **Pause** stops the display only. **Catch up** returns to the latest report. **Next event** becomes available when the day is complete. Stop with Ctrl+C. A stopped service, denied read or failed poll hides the dashboard. Restart the exercise to regenerate the reports.

Choose one fixed synthetic scope at launch with `--role portfolio` (all six, default), `manager` (all solar), `operator` (S01 and S02) or `planner` (W01). Technology buttons filter within this scope. Loopback uses the same test role for anyone who can reach the listener. Keep the exercise on a trusted local machine. Offline copies contain their full authorized history and retain it after a grant changes.

### Map exercise

The two [replay switches](../README.md#watch-one-day-across-spain) control turbine animation and timeline markers. Hover over a site or focus it with the keyboard for simulated weather and the 15-minute power trend. On a touchscreen, tap the marker to see both in the expanded site details.

The day runner adds a separate synthetic weather sample to each site record when it builds the display frames. Cloud percentages and wind vectors are illustrations for this exercise. They use the scenario clock and site profiles and are independent of the private generation archive. The detector still uses only eligible station radiation. The preview can show simulated cloud cover even when the station is outdated.

- At 12:05, Alcázar de San Juan shows 83% simulated cloud cover. The frozen-meter warning opens at 12:10 and clears at 12:25. The two event markers appear as the clock reaches those readings.
- Wind bearings are degrees clockwise from north **toward** the destination. The display caps the rotation rate at 12 m/s. The blades stop below 3 m/s, at or above 25 m/s and when speed is missing. They also stop when the replay pauses or ends, or when the device requests reduced motion. Rotation cannot be used to infer physical RPM.
- Trend direction compares the latest five-minute power reading with the reading ending 15 minutes before it. The threshold is 1% of the site's rated MW in either direction. A flat arrow can include a smaller change. The preview gives the change in MW.

### What to inspect

| Madrid time on 18 June 2026 | Evidence |
| --- | --- |
| 10:10 | Mérida opens after three shortfalls. At 10:45 recovery is 1/2. It clears at 10:50. |
| 12:10 | Alcázar de San Juan has six identical readings while radiation varies by 348.44 W/m². The next changed reading clears the warning at 12:25. |
| 15:20 | Tabernas opens. Its 15:25 observation remains current through 15:40. At 15:45 the assessment pauses and generation stays visible. |
| 16:00 | Current weather returns. The first recovery reading alone leaves the warning pending. The second clears it at 16:05. |
| 24:00 | The closing midnight reading belongs to 18 June. The full portfolio has 1,728 readings and 784.23 MWh. |

The [day runner](portfolio_day.py) constructs 24 hours of invented hourly archive data, starting at 22:00 UTC on 17 June 2024. The sender clock replays them two years later. It starts one local HTTPS process per site and loses the first acknowledgement. A station simulator supplies separate radiation observations. The analytical path sees accepted receipts and station evidence. It has no access to the private fault schedule through the dashboard contract. The first retry counts only once in the dbt results. Each published instant is assessed with only the evidence available through that interval.

The browser polls the local read endpoint once per second for new frames, including while paused. Playback speed affects the display of recorded frames. The live clock follows the sender process. A batch that lacks any site's report stops this lab exercise. Missing generation, late corrections and wind forecast revisions have separate exercises. This demo uses a temporary DuckDB warehouse and memory, with no Firestore, BigQuery or live provider connection. It is fixed to this 24-hour day.

## Run a two-hour exercise

From the repository root, use a fresh, private output directory outside the checkout for each command. The first exercise runs as quickly as the receiver responds. The second runs at 300× speed, one five-minute step per second, with one lost acknowledgement.

```bash
uv run --offline --frozen --group analytics python -m simulator.site_replay --output ../rei-normal
uv run --offline --frozen --group analytics python -m simulator.site_replay --output ../rei-retry --speed 300 --lose-first-ack
```

The [example](../tests/fixtures/synthetic_hours.csv) contains **invented weather** for two hours starting 18 June 2024 at 10:00 UTC. The replay clock starts on 18 June 2026 at 10:00 UTC. Each site reports first at 10:05, last at 12:00. At `--speed 1` the first batch is immediate and subsequent batches are five minutes apart. At `--speed 60` they are five seconds apart. A slow handoff can delay the next batch.

The receiver accepts 144 unique site reports in both exercises. In the second, the first publication succeeds but the receiver replies with a temporary error. The sender retries with the original ID and exact bytes. There are 145 receipts and 144 generation values. Both runs yield approximately 87.870 MWh. Energy uses the five-minute average MW divided by twelve for each surviving interval.

### When a sender stops responding

Each five-minute interval requires one report from each site. All six senders share a 30-second deadline for writing, flushing and reading their pipes. Running the exchanges concurrently keeps a stalled site from delaying dispatch to the others. The budget allows for three attempts, two retry delays of up to five seconds each and local scheduling. The deadline covers the exchange, including the first handshake. Process startup, cleanup, intentional playback delays and dashboard processing are separate.

Each sender must return its attempt count (1, 2 or 3) followed by a newline. A missing, duplicate or incomplete frame cannot advance the dashboard. On timeout the coordinator stops all six senders before waiting for the worker threads, so closing the other ends of the pipes releases blocked reads and writes. The fixed senders must retain sole ownership of those ends. A receiver may already have accepted some reports. Discard the incomplete exercise and use a fresh private directory for a new run.

## Supply a local weather archive

A permitted historical extract can drive the same exercise. Normalize it to a UTF-8 CSV using this exact header and **hour start in UTC**. The following example rows are fictional.

```csv
hour_start_utc,site,ghi_w_m2,wind_100m_m_s
2024-06-18T10:00:00Z,S01,800,
2024-06-18T10:00:00Z,W01,,6.5
```

```bash
uv run --offline --frozen --group analytics python -m simulator.site_replay --history ../weather.csv --start 2026-06-18T10:00:00Z --output ../rei-weather
```

- Supply one to 168 consecutive UTC hours up to 1 MiB. Use one row per site and hour. For the most representative replay include all six sites at every hour. Missing site rows use the existing independent seeded profile for that site-hour. The summary counts these fallbacks. An entirely absent intervening hour, a conflicting row, an invalid value or an unsupported header stops the exercise before transmission.
- The first archive hour must match the month, day and UTC hour of the simulated start. Use a start inside the configured operating dates. Each source hour advances exactly one elapsed hour. Check calendar alignment before interpreting a replay across a leap day. Source timestamps stay in the restricted manifests.
- For solar use hourly **mean global horizontal irradiance in W/m²**. The generator distributes the hourly mean over the minute midpoints in proportion to the positive sine of solar elevation at the replay coordinates. It then applies the configured performance factor and cap. The existing daylight gate, seeded variation and five-minute averaging still apply. Nighttime output is zero in this healthy profile.
- For wind use **100 m wind speed in m/s**. The synthetic curve yields zero below 3 m/s or at 25 m/s and above, rises cubically from 3 to 12 m/s and stays at rating until cut-out. The hourly input sets the base level for all sixty minutes. Variation is simulated. A 10 m maintenance observation is unsuitable as a hub-height input.
- For provider data, verify time support before conversion. Shift preceding-hour averages to the correct start. Document any conversion of instantaneous samples to estimated means. Check units, site coordinates, elevation, original model and dataset revision. Keep the approved source record, attribution, permitted uses and retention period with the private source file. Format checks and the input digest do not establish provenance or reuse rights.

## Where to look for data

For a single historical extract across mainland Spain, first examine a **reanalysis** product such as ERA5 through the [Open-Meteo historical weather documentation](https://open-meteo.com/en/docs/historical-weather-api). Check the model-specific availability of shortwave radiation and 100 m wind and the [terms](https://open-meteo.com/en/terms) before obtaining any data. Start with the fictional Mérida and La Muela coordinates in [sites.yaml](../config/sites.yaml). A reanalysis reconstructs past conditions on a grid. It cannot certify a local ridge or serve as an independently measured station feed.

For observations, the earlier MeteoGalicia candidates only cover the original regional experiment. They are unassigned in the national simulation. For forecast evaluation, use an archived forecast with its issue and retrieval history. A weather reconstruction made after the event would give the planner information they never had. No provider has been contacted or qualified by this exercise.

## Trust boundary and limits

A local test coordinator writes the private input manifest, then passes each finished report and a short-lived test token to its own sender process. Each sender receives only its site's messages through a private pipe. It posts to `https://127.0.0.1:<ephemeral port>/v1/submissions` with certificate verification. The local test issuer and TLS certificate are fresh per run. The receiver verifies claims on the real clock, enforces the current site binding on every attempt and stamps receipt time on the simulated clock. Only the receiver can publish through the broker double. There are no routes to GCP or equipment from the sender implementation.

Each tick appends the simulated broker receipts to `receipts.jsonl`. Read these with `services.intake.delivery.decode`. Private minute values, driver references and seeds stay under `private/`. Keep the whole directory restricted and discard it after the exercise. A partial run can leave earlier receipts on disk. A successful summary requires reconciliation across the simulated broker outputs. The existing static dashboard exports are separate examples.

This checks the protocol boundary with real local HTTPS. The processes share a machine and its filesystem permissions. It does not establish independent host isolation, real WAN resilience, durable offline buffering or cloud IAM. The approved pilot still specifies six attached service accounts. Physically moving senders off GCP would require a separate identity and ingress review. Consider short-lived federated identities in that review. Keep weather observations, forecast revisions and detector evidence independent of the private generation inputs.
