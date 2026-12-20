# D1 · Authorized decision queries

[Design](../plan.md) · [Data model](../data-model.md) · [Operations](operations.md)

## Request contract

All adapters call the same read service. Use `POST /v1/decisions/query` over HTTPS for a read-only structured request. Authentication travels outside the body. The browser checks the latest revision through this service. Chat maps a bounded intent to the same fields. MCP exposes the named read tools below with the same argument restrictions. No client can supply SQL, another user's identity, a grant or an arbitrary model name.

| Query / tool | Allowed selection | Additional result |
| --- | --- | --- |
| `generation_overview` | `end` or latest due instant, optional site list and technology | Power, coverage, missing sites, prior reading, current status and ordered detail pages |
| `generation_energy` | Local `from_day` and inclusive `to_day`, `grain` hour or day | MWh, counts and percentage at each elapsed grain |
| `solar_investigations` | Authorized solar subset, time, optional evidence reference | Ranked warnings, state, expected and actual MW, site performance factor, shortfall, underperformance duration, radiation time, streaks, exclusions and [anomaly reasons](decisions.md#anomaly-detection) |
| `wind_windows` | One wind site, comparison time, optional pinned comparison ID and explicit refresh | Local windows with offsets, margins, failure hour, gaps, rank, run time, age and revision change |
| `portfolio_outlook` | Target local day, frozen or latest, case, authorized scope | Solar, wind and combined MWh, site-hours, missing hours, issue and retrieval times, cutoff and sensitivity labels |
| `forecast_accuracy` | Last completed local day, technology or portfolio | Eligible counts, exclusions, MAE, signed bias, persistence comparison and actual revision |

Default dashboard period is today in Europe/Madrid. The overview reads the latest due interval and states its actual covered period, including the preceding day at midnight. Support site selection and date ranges. Propose at most 31 days per history request, with narrower periods on rejection. Default page size 25, maximum 50. Opaque page tokens bind scope, normalized request, order, version and expiry. Reject a mismatched token. On expiry restart from a newly authorized first page.

For `solar_investigations`, filter to the authorized selection, apply the [R27 order](decisions.md#solar-warning-ranking) to active underperformance warnings, then paginate. Show the current percentage shortfall and duration so the operator can explain the order. The dashboard, chat and MCP must agree for the same scope and revision. Keep a pending warning visible and label its previous assessment as historical.

D1 proposes one entry per affected site and appending sensor-only sites in site ID order. Placement of pending and sensor-only cases remains under review. Return each reason with its own status, time, rule version, measured values and evidence reference. A sensor-only case needs no shortfall warning. Describe the meter as **Suspected frozen sensor** and show the duration, observed radiation range and `sensor_confidence`. Explain lower confidence with the relevant reason, such as “The plant may have stopped generating” at zero or “The plant may have reached its output limit” at rated capacity. Show confidence only on the meter reason. Keep the independent shortfall visible. A reference to earlier evidence remains subject to current grants.

## Response contract

Example for a manager authorized for all six sites, immediately after the grace period. This is a fictional example with one absent site.

```json
{
  "query": "generation_overview",
  "sites": ["S01","S02","S03","W01","W02","W03"],
  "end": "2026-12-19T10:05:00+01:00"
}
```

```json
{
  "query": "generation_overview",
  "scope": "assigned-portfolio",
  "status": "Partial",
  "value": 42.5,
  "unit": "MW",
  "coverage": {"reported": 5, "expected": 6, "percent": 83.33},
  "missing": ["S03"],
  "period": {"start": "2026-12-19T10:00:00+01:00", "end": "2026-12-19T10:05:00+01:00"},
  "zone": "Europe/Madrid",
  "source": "simulated_generation",
  "evaluated_at": "2026-12-19T10:07:00+01:00",
  "next_change": "2026-12-19T10:10:00+01:00",
  "revision": "demo-0042",
  "release": "demo-v1",
  "reasons": ["REPORT_MISSING"],
  "evidence": "ev-0042"
}
```

Return measurement and observation instants separately. Supply forecast issue, first retrieval, availability, validity, cutoff and run references when applicable. Distinguish source age, last successful check and current platform delay. Include per-series units, count denominators and missing intervals for arrays. No eligible data uses a null numeric value. Keep prior values and times separately marked outdated. No prior history has null prior value and instant, displayed as “No previous reading” and “—”. On the dashboard, in chat and through MCP, distinguish the status of the interval from the status of the solar warning. Under R25 and R28, each interruption below keeps an existing underperformance warning **Pending reassessment** with recovery at zero.

- For outdated radiation show **Insufficient current weather data**, the outdated observation and its timestamp. Keep any available generation and its coverage visible.
- For missing generation at the [report deadline](events.md#report-clock), show **Unavailable** and a null current value. Show any last known value and timestamp separately as outdated. Exclude the missing slot from reported coverage. Show a weather message only if the weather itself is insufficient. If both inputs fail, show both reasons on the same warning.
- For [night or low expected output](decisions.md#night-and-low-light), show why both solar detectors paused. Keep both types of open warning pending. Show valid generation and coverage, including an actual zero. A pause alone cannot make a reading **Unavailable** or a current observation **Outdated**.
- For [scheduled maintenance](decisions.md#scheduled-maintenance), show the reason for the pause even when no warning is open. Keep each open solar underperformance or frozen sensor warning pending. If maintenance has ended but the latest interval overlapped it, explain why that reading was excluded and show that maintenance has ended. Show reported generation, energy and coverage as usual. A missing report still shows **Unavailable**.

## Identity, status and display

1. Verify signed identity, issuer, audience and expiry at the service. Validate the delegated end user on chat and MCP calls. Refuse unsigned identity headers and broad service-account substitutes. If verification or grant lookup fails, deny the data request.
2. Resolve permitted actions and the intersection of currently authorized sites and active sites at each measurement. Default to the authorized population. Reject explicit out-of-scope requests uniformly, without listing excluded sites. A restricted user's implicit overview is labelled “Assigned sites”. Recheck grants before serving any cached page, prior result or evidence reference.
3. Validate input and bound filters before querying. Use `400` for bad selection, `401` for unauthenticated, `403` for disallowed scope or action, `409` for mismatched revision, `429` for request limit and `503` for service disruption. Return a stable reason and safe request reference. A legitimate missing-data result is a successful query. Never include warehouse errors or hidden IDs.
4. Conditional requests include `known_version`, a service-issued token for the exact authorized response, including status and release. A verified unchanged result returns `200` with `unchanged=true`, evaluation time, next deadline and version only. The client may reuse only that matching body. Recheck access, status and deadlines before returning unchanged. A change in time-based status alone invalidates the version.
5. The overview shows current power, energy and completeness, then decision summaries and details. Make labels and explanations visible without color. Support keyboard navigation, visible focus, accessible names and text alternatives for charts. Preserve focus during refresh. Announce meaningful state changes without repeatedly announcing the entire page.
6. Chat requests clarification for an ambiguous site or period. Answer only from typed results and quote units, scope, coverage, version and time. MCP tools return the same facts and reason codes. Deny unsupported questions, writes and autonomous actions. No raw chat text in analytics or logs.
