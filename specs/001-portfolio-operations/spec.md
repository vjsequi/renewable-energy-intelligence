# Renewable energy portfolio operations

**Requirements discovery · 18 December 2026**  
[Portfolio issue](https://github.com/vjsequi/renewable-energy-intelligence/issues/1) · [Review checklist](checklists/requirements.md)

The first version covers six fictional generating sites in mainland Spain. Public weather
observations and forecasts provide context for simulated generation. Operators need to
understand an unexpected drop in output, compare possible work periods and estimate tomorrow's
energy supply. These three decisions are in scope. Their detailed rules are still under review.

## Clarifications

### Session 2026-12-18

- Scope — Solar investigations, wind maintenance planning and portfolio forecasting are all included.
- Data — Combine public weather data with simulated generation from fictional assets.
- Weather observations — Keep the value and observation time visible and label the reading “Outdated” once it is more than 15 minutes old.
- Solar warnings — Pause new weather-based warnings for the affected site until current observations return. Keep generation visible and show “Insufficient current weather data” for the assessment.
- Weather costs — Prioritize free weather APIs. Only very low-cost alternatives are open for consideration.
- Geography — Limit the initial portfolio to mainland Spain.
- Size — Include three solar plants and three wind farms.
- Reporting — Each site reports generation every five minutes.
- Local time — Use Europe/Madrid and local midnight boundaries for reporting days and next-day forecasts, accounting for daylight saving changes.
- Measurement — Each timestamp marks the end of the preceding five minutes. The reading is average power in MW. Divide it by 12 to get the energy generated in MWh for those five minutes.
- Hourly energy — Sum available interval energy, label incomplete totals “Partial” with coverage, and recalculate the original hour when missing readings arrive.
- Daily portfolio energy — Apply the same rules across all six sites, using the expected number of readings for the local day, including clock changes.
- Freshness — All three interfaces must make generation reports available within 60 seconds of receipt under normal operating conditions.
- Missing reports — If a report has not arrived two minutes after it was due, show “Unavailable” and label the last known value and timestamp as outdated.
- Late reports — Restore the original interval, recalculate affected metrics and keep a record of the delay.
- Duplicates — Count an identical reading once and record each duplicate for monitoring.
- Corrections — For conflicting values with the same site and measurement timestamp, use the last value received and keep the prior value for audit.
- Measurement time — Use the timestamp of the reading to assign it to its original five-minute interval, even when the reading arrives two hours late.
- Partial totals — Sum the available site readings for the interval, label the total “Partial”, show coverage and identify the missing sites.
- No reports — After two minutes, show “Unavailable”, “0 of 6 sites” and “No data”. Mark the last known total and its timestamp as outdated.
- No history — When no earlier reading exists for the site or portfolio, show “No previous reading” with “—” for its timestamp.

## User scenarios and testing

### Solar operations · [Issue 2](https://github.com/vjsequi/renewable-energy-intelligence/issues/2)

A solar operations manager needs to decide which plants warrant investigation. A fall
in production can have different explanations. Compare the reported output with what the
weather would lead the manager to expect. If the weather is outdated, apply R24 to that site.

**Example for review.** Two similar plants report lower output. One saw a corresponding
fall in sunlight. At the other, sunlight stayed steady. The manager can identify the
second site as a candidate for investigation and see the evidence. The threshold and
required duration of the shortfall are undecided.

### Wind maintenance · [Issue 3](https://github.com/vjsequi/renewable-energy-intelligence/issues/3)

A wind farm planner needs to compare forecast periods for a maintenance task. The decision
is which period to examine further. The simulation does not authorize field work.

**Example for review.** Of two proposed periods, one exceeds an agreed limit partway
through the task. The other meets every agreed condition for the full duration. The planner
can distinguish these periods and identify what interrupted the first. The task, duration,
forecast horizon and limits need agreement.

### Portfolio outlook · [Issue 4](https://github.com/vjsequi/renewable-energy-intelligence/issues/4)

A portfolio manager needs an estimate of tomorrow's energy generation and the contributions
from solar and wind. The manager must be able to tell when the estimate was issued.
The forecast covers the next local calendar day in Europe/Madrid under R20.

**Example for review.** For the same forecast issue time, reporting period and complete
portfolio, 40 megawatt-hours (MWh) from solar and 60 MWh from wind total 100 MWh.
The forecast cutoff, treatment of partial coverage and accuracy measure are open.

### Edge cases to resolve

A solar warning might already be open when the weather observation becomes outdated.
A forecast might change while the planner is reviewing it.

## Requirements

| ID | Confirmed scope |
| --- | --- |
| R1 | Include three fictional solar plants and three fictional wind farms in mainland Spain. |
| R2 | Use public weather observations and forecasts, with generation simulated for the portfolio. |
| R3 | Each of the six sites reports generation once every five minutes. |
| R4 | Support a solar operator deciding which plants merit investigation. |
| R5 | Support a wind planner comparing potential maintenance periods. |
| R6 | Support an energy manager estimating next-day production across the portfolio. |
| R7 | Under normal operating conditions, each generation report must be available through the dashboard, chatbot and MCP server within 60 seconds of the platform receiving it. |
| R8 | When a site misses a five-minute generation report, the dashboard, chatbot and MCP server must show “Unavailable” for that interval. Show the last known value and its original timestamp together, clearly marked as outdated. |
| R9 | Mark a site’s generation for an interval as “Unavailable” two minutes after the scheduled arrival time if the platform has not received the report by then. Apply the display rule in R8. |
| R10 | When a generation report arrives after its interval was marked “Unavailable”, automatically restore the reading to its original site and interval, recalculate all affected metrics and retain a record that the report arrived late. |
| R11 | Count an identical generation report for the same site and five-minute interval only once. Record each duplicate for monitoring. |
| R12 | When reports for the same site and five-minute interval give different figures, use the latest figure as the correct reading. Only that figure contributes to the affected metrics. |
| R13 | Each site reports a reading and the timestamp when it was measured. Use the measurement timestamp to place the reading in its five-minute interval, regardless of arrival order or delay. |
| R14 | If a site sends different values with the same measurement timestamp, use the last value received for that timestamp. Recalculate affected metrics using that value alone and retain the previous value in the audit history. |
| R15 | When some but fewer than six sites report for a five-minute interval, sum only the readings for that interval. Label the total “Partial”, show how many of the six sites reported and name each missing site. Exclude outdated readings from the sum. |
| R16 | If none of the six sites reports for an interval by the end of the two-minute grace period, show portfolio generation as “Unavailable”, coverage as “0 of 6 sites” and status as “No data”. Show the last known total and its original timestamp separately, clearly marked as outdated. |
| R17 | When a site or the portfolio has never reported a reading and the two-minute grace period has expired, show “Unavailable” for current generation, “No previous reading” for the last known value, “—” for its timestamp and “No data” for status. |
| R18 | Each site reports its average power in megawatts (MW) over the five minutes immediately preceding the measurement timestamp. The timestamp marks the end of that interval. Multiply the average power by 5/60 of an hour to calculate energy in megawatt-hours (MWh). |
| R19 | When a site reports some but fewer than 12 readings for an elapsed hour, sum the energy in MWh from the available five-minute intervals only. Leave gaps unestimated. Show “Partial” with the number and percentage of expected readings received. Automatically recalculate the original hour and update coverage as late readings arrive. Remove “Partial” once all 12 intervals are present. |
| R20 | Display times in Europe/Madrid. Each reporting day runs from local midnight to the next local midnight. “Tomorrow” means the next local calendar day for the generation forecast. Use the actual 23, 24 or 25 elapsed hours. Count both occurrences of a repeated hour separately and expect no reports for a skipped hour. Under R18 the reading stamped 00:00 closes the preceding day. |
| R21 | For each Europe/Madrid reporting day, sum the available five-minute energy readings in MWh across the six sites. Leave missing intervals unestimated. Show coverage as a count and percentage of the expected site readings for that day under R20. Label incomplete totals “Partial”. Automatically recalculate the original day and its coverage as late readings arrive. Clear “Partial” when coverage reaches 100% by count. |
| R22 | For live generation reviews, a weather observation is current through 15 minutes after its observation timestamp. Once it is older than 15 minutes, keep the reading and its original timestamp visible and clearly mark it “Outdated” on the dashboard, in chatbot answers and through MCP. Receiving the same observation again does not reset its age. |
| R23 | Prefer free weather APIs for observations and forecasts. Consider a paid option only if it is extremely inexpensive. No paid service or spending limit has been approved. |
| R24 | When a solar site’s weather observation is more than 15 minutes old, pause new weather-based underperformance warnings for that site. Keep generation visible and show “Insufficient current weather data” for the performance assessment across the dashboard, chatbot and MCP. Resume the assessment when a current observation arrives. |

### Project direction

Use streaming ingestion and transformation on Google Cloud Platform. Shared metric definitions
should serve a dashboard, conversational analytics and a Model Context Protocol (MCP) server.
Access rules and forecast freshness targets remain open. R22 defines how to label an observation. Publication delays can leave periods without current observations.

## Success criteria

For a complete elapsed hour, six sites at twelve five-minute intervals produce **72 expected
site reports**.

**R7 · Example for review.** If the platform receives a report at 10:05:12, all three
interfaces must make it available by 10:06:12. If any one of them first makes it available
at 10:06:13, the report misses the target.

**R8 · Example for review.** A site reported 4.2 MW at 10:00. Once the 10:05 report is considered missing, each interface shows “10:05 · Unavailable” and “Last known · 4.2 MW at 10:00 (outdated)”.

**R9 · Example for review.** A report is due at 10:05. At 10:06:59 the grace period is still open. If the report is still missing at 10:07:00, all three interfaces show “Unavailable” for 10:05. If the platform received the report at 10:06:45, R7 gives it until 10:07:45 to make the reading available under normal conditions.

**R10 · Example for review.** The 10:05 report is marked “Unavailable” at 10:07. The 10:10 reading arrives on time. When the 10:05 report arrives at 10:12, it fills the 10:05 gap and the 10:10 reading remains current. If the other five sites already reported for 10:05, coverage for that interval rises from five of six sites to six of six. The record still shows that the 10:05 report arrived late.

**R11 · Example for review.** A site sends the same 4.2 MW reading for 10:05 twice. The interval contributes one reading of 4.2 MW, and monitoring records one duplicate.

**R12 · Example for review.** A site reports 4.2 MW for 10:05 and then corrects it to 3.9 MW. Both reports arrive in that order. The 10:05 reading becomes 3.9 MW, and the site still counts once for that interval.

**R13 · Example for review.** A site’s 10:05 reading arrives at 12:05, two hours late. The platform fills the 10:05 gap, recalculates the affected metrics and records the delay under R10. The 12:05 interval and any more recent readings are unchanged.

**R14 · Example for review.** For the same site and 10:05 measurement, the platform receives 4.2 MW at 10:06 and 3.9 MW at 12:05. The 10:05 interval now contributes 3.9 MW once. The audit history retains 4.2 MW. The 12:05 interval is unchanged.

**R15 · Example for review.** For 10:05, five sites report 6, 7, 8, 10 and 11.5 MW. Solar 03 is missing. Show “42.5 MW · Partial · 5 of 6 sites reporting · Solar 03 missing”. If Solar 03 later reports 5 MW for 10:05, update that interval to 47.5 MW with 6 of 6 sites reporting and remove the partial label.

**R16 · Example for review.** At 10:07, no reports have arrived for 10:05. Show “Unavailable · 0 of 6 sites · No data” and “Last known total · 47.5 MW at 10:00 (outdated)”. If all six sites instead report zero for 10:05, show 0 MW with 6 of 6 sites reporting.

**R17 · Example for review.** The first reports are due at 10:05. If none has arrived by 10:07, each site and the portfolio show “Unavailable” and “No data”. Each last known value reads “No previous reading” with “—” for the timestamp. Portfolio coverage is 0 of 6 sites.

**R18 · Example for review.** A report of 12 MW timestamped 10:05 covers 10:00 to 10:05. It contributes 1 MWh to that interval. Twelve consecutive five-minute reports averaging 12 MW each, timestamped 10:05 through 11:00, contribute 12 MWh to the hour from 10:00 to 11:00.

**R19 · Example for review.** For 10:00 to 11:00, a site reports 12 MW for 11 intervals. The 10:35 reading is missing. Show “11 MWh · Partial · 11/12 (91.67%)”. When the 10:35 report arrives with 12 MW, update the original hour to “12 MWh · 12/12 (100%)” and clear “Partial”.

**R20 · Example for review.** Each site contributes 276 expected five-minute readings on a 23-hour day, 288 on a 24-hour day and 300 on a 25-hour day. Across six sites that gives 1,656, 1,728 and 1,800 readings respectively. The two readings labelled 02:30 during the autumn clock change represent different instants. Both count. A reading stamped 00:00 covers 23:55 to midnight.

**R21 · Example for review.** On a 23-hour day, the available readings total 420 MWh. One reading is missing. Show “420 MWh · Partial · 1,655/1,656 (99.94%)”. The missing report arrives the following day with 12 MW for five minutes, adding 1 MWh. Update the original day to “421 MWh · 1,656/1,656 (100%)” and clear “Partial”.

**R22 · Example for review.** A station measures wind at 10:00 and the platform receives the reading at 10:12. At 10:15:00 the observation is still current. At 10:15:01 the reading remains visible with its 10:00 timestamp and the label “Outdated”.

**R24 · Example for review.** At 10:16, Solar 01 has a current generation reading of 3.9 MW. Its latest sunlight observation is from 10:00. Show 3.9 MW, keep the 10:00 observation visible as “Outdated” and display “Insufficient current weather data”. Issue no new weather-based warning for Solar 01. At 10:18, a sunlight observation timestamped 10:10 arrives. It is eight minutes old, so assessment resumes.

For each decision above, agree on the observable result, an exception and a measurable target.
Keep the examples labelled as drafts until accepted. No architecture or implementation decision
has been made.

### Weather source check · 18 December 2026

[MeteoGalicia](https://www.meteogalicia.gal/datosred/infoweb/meteo/docs/rss/JSON_ultimos10min_es.pdf) publishes ten-minute station measurements. Its [terms](https://www.meteogalicia.gal/web/aviso-legal?request_locale=gl) allow free use with attribution. Two checks of the [station feed](https://servizos.meteogalicia.gal/mgrss/observacion/ultimos10minEstacionsMeteo.action) illustrate why the observation timestamp matters. At 23:54:51 Madrid time, 121 stations had a 23:40 reading. At 23:55:30 the newest reading across 166 stations was still from 23:40, so none met R22. In the second check, 97 stations reported both wind speed and solar radiation with original valid readings. Two snapshots cannot establish typical delay or coverage at the six fictional sites.

Station data provided by MeteoGalicia and the Consellería de Medio Ambiente e Cambio Climático da Xunta de Galicia.

[Open-Meteo](https://open-meteo.com/en/pricing) offers a free non-commercial forecast tier. Its [current conditions](https://open-meteo.com/en/docs) come from weather models and must remain distinct from station measurements. Provider selection remains open.

## Assumptions and open decisions

- What should happen to an existing solar underperformance warning when the weather observation becomes outdated?
- Define freshness targets for forecasts.
- Check free sources for coverage, observation age, required variables, permitted use and attribution at all six sites. Estimate the monthly cost before considering any paid option.
- Agree on access, retention, outage recovery, cost limits and the scope of each interface.
- Review requirements before starting high-level design.
