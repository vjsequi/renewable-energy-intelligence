# Renewable Energy Intelligence

Six fictional sites in mainland Spain support three decisions. Operators investigate solar shortfalls, compare wind maintenance periods and estimate tomorrow’s portfolio energy.

**[Stage 4 approved](specs/001-portfolio-operations/stage-4.md) · Stage 5 in progress** · [H3 approval](https://github.com/vjsequi/renewable-energy-intelligence/issues/5#issuecomment-7865844523)

[Delivery dashboard](https://github.com/users/vjsequi/projects/3) · [Evidence and decisions](DELIVERY.md) · [Stage 5 validation record](ops/validation.md) · [Local capacity measurements](ops/capacity.md) · [Recovery exercise](ops/recovery.md) · [Security evidence and open checks](ops/evidence/7b20d84/README.md) · [Third-party notices](THIRD_PARTY_NOTICES.txt)

## Estimate tomorrow’s generation

[See the mobile preview](examples/portfolio-outlook.png) or download the [interactive forecast](examples/portfolio-outlook.html) with **Download raw file** and open it locally. The page uses synthetic weather, site measurements and forecast revisions. No connection is required.

For **2 August 2026**, the portfolio manager saw **391.90 MWh** at the 16:00 Madrid cutoff on 1 August. Select **Latest** to see **361.42 MWh** at 18:00. The revised run was issued at 15:55 but its final part arrived at 16:01. Expand **Forecast sources and issue times** to inspect the difference. Select a technology or village to see its contribution. The horizontal marks on the hourly chart show the other forecast version.

The last 30 completed days have a mean absolute error of **24.47 MWh** and a signed bias of **+15.60 MWh**. Positive bias means the frozen estimates were high on average. These figures describe a seeded simulation. They cannot establish accuracy for real sites. Use **Daily history** to explore the six months from February through July, including the short Madrid day on 29 March.

[Generate a different period or seed](simulator/README.md#generate-several-months-and-a-next-day-outlook). The day replay and wind planning examples below have their own simulation clocks.

## Watch one day across Spain

Download [the six-site replay](examples/portfolio-replay.html) using **Download raw file** on GitHub. Open it in a browser with JavaScript enabled. It starts paused at **10:10 Madrid time on 18 June 2026** when the first warning opens at Mérida. Select **Play** to advance five minutes per second or **Next event** to skip to the next warning change. Drag the clock back to investigate earlier evidence. The two technology selectors stay in sync.

[Watch the nine-second map demo](examples/portfolio-layers.gif) from 11:55 to 12:35. Hover over a site or focus its marker with the keyboard to see its name, ID, output, warning status and simulated weather. On a touchscreen, tap a marker to open the same information in its site details.

The preview shows cloud cover for solar sites or wind speed and direction for wind farms. The trend arrow compares power with 15 minutes earlier. A change smaller than 1% of rated capacity counts as steady. The first three frames have no comparison.

Two switches below the map start enabled where applicable.

| Switch | What to look for |
| --- | --- |
| Animate turbines | During playback or live follow, the blades turn faster at higher simulated wind speeds. Towers stay still. Rotation is illustrative and respects the device’s reduced motion setting. |
| Timeline markers | Select a diamond for opening, a square for pending reassessment or a circle for recovery. Only elapsed events appear. The warning history gives larger targets with site names and times. |

[Compare daylight, dusk and night](examples/portfolio-map.png) on the original map without these layers. The map follows Madrid’s sun angle, with a gradual colour change between 6° below and 6° above the horizon. Each solar plant still uses its own location for performance checks.

The segments around each sun or turbine show reported power as a share of the site’s rating. Zero leaves the ring empty. One segment means positive output below 30%, two mean at least 30% and below 70%, and three mean at least 70%. These visual bands do not open or clear warnings. The **!** badge marks an investigation.

Select a sun or turbine for reported power, cumulative energy and its chart. Solar sites also show expected output when eligible, the simulated station reading and any open investigation. Watch the meter at Alcázar de San Juan freeze at 12:10 and the Tabernas warning go pending at 15:45. The [local sender mode](simulator/README.md#follow-the-portfolio-through-one-day) follows six independent HTTPS senders on one computer. Both modes use invented weather. The wind maintenance comparison below uses a separate December forecast.

## Explore the portfolio

Download [the six-site dashboard](examples/portfolio-operations.html) with **Download raw file** on GitHub and open it locally. Select **All**, **Solar** or **Wind** above the map or beside **Sites**. Both controls update the same totals, coverage, markers and details. The map keeps its scale during the switch. Users with one technology see only their assigned sites and skip the switch.

| View | Reported power | Reporting | Energy over the simulated hour | Details |
| --- | ---: | ---: | ---: | --- |
| All | 35.6 MW | 6 / 6 | 35.8 MWh | Select a sun, turbine or summary row |
| Solar | 17.6 MW | 3 / 3 | 17.8 MWh | Investigate a shortfall, meter warning or paused assessment |
| Wind | 18 MW | 3 / 3 | 18 MWh | Inspect a three-hour window and compare forecast revisions |

The [site selection study](specs/001-portfolio-operations/site-screen.md) explains the locations, daylight calculations, weather delays and evidence still needed. All six instruments and both forecast revisions are simulated. No live feed, equipment connection or work authorization is involved.

## Simulate six site senders

[Replay a local weather archive](simulator/README.md) with six separate processes and authenticated HTTPS to the local intake. The included two-hour example uses invented hourly weather. Try the lost acknowledgement exercise to see 145 submissions in transit resolve to 144 five-minute site readings with the same energy as the original run. The exercise requires no external service and leaves the dashboard exports unchanged.

## Compare wind maintenance windows

Select a wind farm on the map or use the site selector in **Wind**. Solar markers still open their investigation cards. The comparison is fixed at 11:00 Madrid time on 19 December 2026. **Simulation only. No work authorization.**

1. Select **As Pontes · W01**. The original forecast ranks 13:00–16:00 first, with peak gusts of 8 m/s.
2. Select **Refresh forecast**. The simulated 14:00 gust changes from 7 to 13 m/s, above the 12 m/s limit. The same window now fails. Use **View original** to compare the two revisions. Both are stored in the file.
3. Pick a start on the timeline or use **Compare windows** to see all nine checks. The three status buttons jump to the first result in each group. **Full hourly forecast** shows all 48 hours.

The fictional ground inspection requires three consecutive hours with mean wind at 10 m up to 8 m/s, peak gusts up to 12 m/s and rain up to 0.5 mm per hour. Starts are ranked by lowest peak gust, then earliest start. Missing evidence yields **Unknown**. Known breaches remain visible. Forecasts and locations are synthetic.

After Python setup, choose a fresh output path. The portfolio includes all six sites. The planner fixture includes only W01.

```bash
uv run --offline --frozen --group analytics python -m simulator.portfolio --role portfolio --html /tmp/rei-portfolio.html
uv run --offline --frozen --group analytics python -m simulator.portfolio --role planner --html /tmp/rei-wind-planner.html
```

[Wind developer checks and limitations](specs/001-portfolio-operations/security/stage-5.md#wind-maintenance-comparisons) describe the two revisions, permissions and timing tests. Keep downloads private. They are static exports and cannot enforce subsequent permission changes.

## Compare the three solar sites

Download [solar-investigations.html](examples/solar-investigations.html) with **Download raw file** on GitHub and open it locally. This offline example uses a fixed simulated time of 11:00 in Madrid. Select a warning group or expand a calculation to see the readings behind it.

The map below the totals fits the sites in each new overview and adjusts when the screen changes size. A downloaded snapshot keeps its original sites. Hover over a marker or focus it with the keyboard to see output, rated capacity and review status. Click or tap to jump to the details. A numbered marker opens a list of nearby sites. Selecting a hidden card restores **Show all**. Sites without an investigation link to their row in **Site coverage**.

Each plant keeps its ID alongside the closest town in the [offline list](clients/dashboard/places.csv). The list uses approximate town centres and covers only some places in mainland Spain. Add local references when extending the fixture to a new region. The map uses an illustration for the northwest and simplified public-domain Natural Earth 1:10m v4.1 boundaries from the QGIS world map for wider views and the Spain inset. No internet connection is needed.

| Site | What the manager sees |
| --- | --- |
| Mérida · S01 | Investigate first. Actual output is 2.4 MW against 5.1 MW expected. The suspected frozen sensor has its own recovery rule. |
| Alcázar de San Juan · S02 | Six identical readings at the 12 MW limit. The sensor warning carries lower confidence because the site may simply be at capacity. |
| Tabernas · S03 | Maintenance interrupted an existing warning. The first complete five-minute interval after the scheduled finish ends at 11:20. |

The three sites report **17.6 MW** at 11:00 and **17.8 MWh** for the preceding hour. The operator fixture sees only S01 and S02. After the Python setup below, use a fresh path for the first command or run the second command and open [the operator view](http://127.0.0.1:8766/) locally. Stop the service with Ctrl+C.

```bash
uv run --offline --frozen --group analytics python -m simulator.portfolio --role manager --html /tmp/rei-solar-investigations.html
uv run --offline --frozen --group analytics python -m simulator.portfolio --role operator --serve
```

The service uses a synthetic identity and a fixed fixture. The file contains all sites visible to the selected role. Filters only change what is displayed. Keep both examples private. See the [developer checks and limits](specs/001-portfolio-operations/security/stage-5.md#multi-site-solar-development).

## Watch the solar replay

Download [solar-replay.html](examples/solar-replay.html) using **Download raw file** on GitHub and open it in a recent browser. The file contains only synthetic data for S01 and runs offline. At 60× the full replay takes 83 seconds. Use **Pause**, **Next** or **Jump to…** to inspect a moment. All times are in Madrid.

| Jump to | What to check |
| --- | --- |
| 09:50 and 10:05 | Underperformance opens first. A suspected frozen sensor then appears alongside it. |
| 10:17 | Weather expires just after 10:17. Generation stays at 6.2 MW. The warning becomes pending and recovery resets to zero. |
| 10:21 and 10:25 | Restored weather lets the 10:20 reading count once. The next eligible reading clears the warning. |
| 10:52 | The 10:50 report has missed its grace period. The last 6.2 MW is labelled outdated. |
| 10:58 | A late report and its retry restore 0.525 MWh once. The 10:55 reading of 6.46 MW stays current. |

Try **Disconnect** while the replay is running. The view becomes historical until **Reconnect** checks the current state. The browser never supplies generation or advances a recovery count.

### Run the local service

After the Python setup below, use the first command for browser polling. Open [the loopback address](http://127.0.0.1:8765/) when the terminal reports it is ready. Stop with Ctrl+C. The second command generates a fresh offline copy at a new path.

```bash
uv run --offline --frozen --group analytics python -m simulator.live --serve
uv run --offline --frozen --group analytics python -m simulator.live --html /tmp/rei-solar-replay.html
```

Both modes first compute a finite sequence using dbt, DuckDB and the local refresh worker. The service uses a simulated operator and its own clock. Each browser checks the latest authorized revision. Only the portable file lets you control the timeline. See [refresh tests and limits](specs/001-portfolio-operations/security/stage-5.md#solar-refresh-and-replay).

## Run the solar example

Use Python 3.12 and uv on a private workstation. Initial setup retrieves the pinned packages. The demonstration creates a temporary local DuckDB database, builds the dbt models, writes warning history and compares authorized reads. All generation and weather inputs are synthetic. No cloud account is needed.

```bash
uv sync --frozen --group analytics
uv run --offline --frozen --group analytics pytest -q
uv run --offline --frozen --group analytics python -m simulator.demo --role manager --html /tmp/rei-manager.html
uv run --offline --frozen --group analytics python -m simulator.demo --role operator --html /tmp/rei-operator.html
```

Choose new private output paths for repeat runs. Omit the HTML option for JSON alone. The generated pages are static snapshots of the fictional hour. The manager sees S01 with two simultaneous warnings and S02 at the 20% threshold. The operator sees S01 alone. Expand each calculation to inspect the weather and power evidence. The fixture role switch is a test harness, with no live authentication or access grants.

[Developer evidence and limits](specs/001-portfolio-operations/security/stage-5.md) · [dbt and MetricFlow reproduction](ops/compatibility.md) · [Task progress](specs/001-portfolio-operations/tasks.md)

## Check a delayed report

The dashboard's **Site coverage** section shows the current interval. A confirmed receipt awaiting warehouse validation is **Processing**. If the two-minute grace period has expired and delivery evidence is incomplete, the site is **Delayed**. Only verified absence or resolved rejection makes it **Unavailable**. An outdated reading stays separate from the current total.

The [six-site exercise](specs/001-portfolio-operations/security/stage-5.md#receipt-monitor-and-site-coverage) starts at 18 MW from three sites. A 4 MW reading brings it to 22 MW from four sites. It also checks a monitor restart, suspension during publication, expired grace and a one-second deadline miss. After the local setup, run the focused tests with the following command.

```bash
uv run --offline --frozen --group analytics pytest -q tests/contract/test_monitor.py tests/integration/test_overview.py
```

## Review the infrastructure

[Terraform setup and tests](terraform/README.md) cover scoped identities, independent Pub/Sub exports to BigQuery and Cloud Storage, a separate progress path and isolated replay. The six-site pilot uses direct reads. The optional Firestore cache is limited to the synthetic scale test. [Delivery and recovery evidence](specs/001-portfolio-operations/security/stage-5.md#terraform-and-replay) includes the full-day simulation. All cloud checks use mocks.

## Design records

| Start here | What to review |
| --- | --- |
| [Stage 3 decision](specs/001-portfolio-operations/security/decision.md) | Approved controls and the ten residual risks accepted for the simulated pilot, with review triggers |
| [Requirements](specs/001-portfolio-operations/spec.md) | Confirmed R1–R24, R50–R52, the R26–R27 solar benchmark, defaults and warning ranking, and the R25/R28/R29 decisions on outdated weather, missing or late generation, scheduled maintenance, night and low expected output. The remaining B1 settings are D1 defaults for review. |
| [Architecture and decisions](specs/001-portfolio-operations/architecture.md) | How H3 reconciles the GitHub record and earlier repository snapshot |
| [Low-level design](specs/001-portfolio-operations/plan.md) | Data, decisions, serving, failures and permissions |
| [Validation walkthrough](specs/001-portfolio-operations/quickstart.md) | Follow the three outcomes using worked examples |
| [Test plan](specs/001-portfolio-operations/test-plan.md) and [coverage](specs/001-portfolio-operations/traceability.md) | Expected results, evidence, work items and approval boundaries |

The [Stage 3 acceptance](specs/001-portfolio-operations/security/decision.md) covers the simulated pilot. Live infrastructure, credentials, spend, merge and release remain outside the approved work. See [project guidance](AGENTS.md).
