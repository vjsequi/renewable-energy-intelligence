# Choosing six locations for the offline pilot

**21 December 2026 · Stage 5 · Option C · Owner review by vjsequi pending**

Use one portfolio overview for reporting, then switch to solar investigations or wind planning. The two selectors control the same view. Each site retains its ID, rating, local calendar and access rules. The portfolio remains 30 MW solar and 60 MW wind.

**Recommendation.** Keep all six areas for the simulation. Start any later source assessment with Mérida and La Muela, one inland example of each workflow. Check the harder coastal and upland cases separately. No site has passed live qualification.

## Location choices

These are fictional points near towns. Distances are great-circle estimates to the closest entry in the [local list](../../clients/dashboard/places.csv). The terrain and weather descriptions are reasons to test each area. There is no assertion of a real facility, suitable parcel, measured climate or economic return.

| Site | Town and province | Approximate point, latitude and longitude | Distance to listed centre | What the operator can investigate | Main uncertainty before using public data |
| --- | --- | --- | ---: | --- | --- |
| S01 · 10 MW | Mérida, Badajoz | 38.905, −6.397 | 5.2 km | Southwest inland solar. A sustained shortfall and a flat meter trace can occur together. | Check local cloud changes against a nearby pyranometer. A station across a cloud edge can generate false warnings. |
| S02 · 12 MW | Alcázar de San Juan, Ciudad Real | 39.410, −3.155 | 5.2 km | La Mancha plateau. A flat trace at rated output should carry lower confidence. | Verify the station measures global irradiance in W/m² and identify the averaging period and quality flags. |
| S03 · 8 MW | Tabernas, Almería | 37.092, −2.320 | 7.8 km | Dry southeast basin. Planned maintenance holds an investigation pending. | Local horizons, dust and soiling can separate station irradiance from array output. A shortfall alone cannot identify its cause. |
| W01 · 20 MW | As Pontes, A Coruña | 43.495, −7.817 | 5.7 km | Atlantic uplands. Compare rain interruptions, missing inputs and a revised gust. | A sheltered station can understate ridge exposure. Confirm grid height and rain accumulation period. |
| W02 · 24 MW | La Muela, Zaragoza | 41.550, −1.150 | 4.4 km | Ebro corridor. Sustained wind can rule out a window even with acceptable gusts and no rain. | Verify how a grid cell represents local channelled wind and the plateau edge. |
| W03 · 16 MW | Tarifa, Cádiz | 36.075, −5.615 | 6.9 km | Strait of Gibraltar. Short gusts can rule out work even when hourly mean wind passes. | Check for a land cell at an appropriate elevation. Offshore and inland values can diverge sharply. |

The old map stepped 0.2° north and 0.2° west at each ID. Keeping all six sites in Galicia would simplify a single-provider trial, but the original candidates have only one recorded nighttime check. Galicia can support solar. Its cloud variability could make a useful later stress case. The national mix adds contrasting settings and exposes the need to check sources independently. Clustering every solar plant in the southeast would also reduce the geographical diversity of forecast errors we can test.

The [original R33 candidates](spec.md#pilot-data-and-source-checks) remain separate from this simulation. The historical branch at `60a19ef` reproduces the original configuration. The [new assignment set](../../config/assignments.yaml) is a separate synthetic scenario from its first interval. Each site has one co-located simulated instrument under provider **REI simulation** with an ID such as **SIM-S01**. No reassignment was made on a running service. The six old station records remain unassigned for collector tests. A public reading from Xinzo cannot overwrite Mérida's evidence.

## Offline viability checks

Run the following command from the repository root with the locked Python environment. It uses the same [solar elevation](../../services/read/maintenance.py), [Madrid calendar](../../services/calendar.py) and [freshness rule](../../collectors/stations.py) as the pilot. It makes no network requests.

```bash
uv run --offline --frozen python -m simulator.site_screen
```

For 18–24 June and 18–24 December 2026, count five-minute slots with the sun above the geometric horizon at the midpoint. The minimum passing count rounds the 60% target up. Peak elevation is the highest sampled solar angle in the week.

| Site | June daylight slots | June minimum current | December daylight slots | December minimum current | December peak elevation |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 | 1,239 | 744 | 779 | 468 | 27.7° |
| S02 | 1,245 | 747 | 774 | 465 | 27.2° |
| S03 | 1,222 | 734 | 793 | 476 | 29.5° |
| W01 | 1,281 | 769 | 737 | 443 | 23.1° |
| W02 | 1,260 | 756 | 755 | 453 | 25.1° |
| W03 | 1,217 | 731 | 802 | 482 | 30.5° |

**Solar.** Tabernas has 56 more daytime checks than As Pontes in the December week, about 40 extra minutes per day. In June, As Pontes has 59 more. Day length alone cannot rank yearly production. Cloud, terrain, temperature, tilt and losses remain unmeasured. At the 11:00 Madrid demonstration interval on 19 December, the three solar midpoint elevations are about 19.0°, 20.0° and 22.3°. All pass the daylight gate. The radiation and output sequences deliberately force detector boundaries, including rated output on a winter morning. They are unsuitable for estimating yield or training a forecast.

**Station availability.** Assume an original valid reading every ten minutes on the clock, constant end-to-end delay, no outages and a check at every five-minute boundary. At nine minutes of delay the newest reading is 10 or 15 minutes old and every check passes. At twelve minutes it is 15 or 20 minutes old and only 49.7–50.0% pass across the six December cases. For example, a 10:00 reading arriving at 10:12 is current at 10:15. At 10:20 the 10:10 reading has yet to arrive. This fails the target even though every reading eventually arrives. The one historical observation of roughly twelve minutes of age cannot establish a typical delivery delay. Keep the 15-minute limit and measure availability at the decision time.

**Wind.** At the 11:00 Madrid snapshot, the 48-hour horizon yields 46 possible three-hour starts. The original and revised simulated runs have complete inputs for 45 and 46 individual hours respectively. Missing measurements can affect three overlapping windows. A missing input makes a window **Unknown**. Any known breach stays visible alongside the gap. Candidate counts may match even when reasons differ.

| Site | Deliberate stress case | Original candidate / failed / unknown | Refreshed candidate / failed / unknown |
| --- | --- | --- | --- |
| As Pontes | Rain over 0.5 mm in one hour, then a revised 14:00 gust | 25 / 12 / 9 | 22 / 18 / 6 |
| La Muela | Eight dry hours with mean wind 8.6 m/s and gust 11.5 m/s | 21 / 16 / 9 | 20 / 20 / 6 |
| Tarifa | Nine dry hours with mean wind 7.5 m/s and gust 14 m/s | 21 / 16 / 9 | 20 / 20 / 6 |

These patterns test the [existing decision rules](spec.md#requirements). Candidate windows cannot authorize work. The two runs cannot establish the fraction of complete forecasts available over seven days.

## Before live use

1. Confirm a candidate's actual coordinates, elevation, exposure, measurement type, units, timing, licence, attribution, retention, redistribution and quota. Review the R33 Galicia starting assumption with the owner before changing any live source scope. Keep the €0 target.
2. For each site separately, retain seven full Madrid days of evidence. Include failed requests, invalid and stale samples in denominators. Apply 60% to daytime checks and 95% to hourly checks of complete eligible forecasts. In a normal week this needs at least 160 of 168 forecast checks. Recompute the denominator across clock changes. Keep original issue, retrieval and decision times.
3. For maintenance, check 48 hours of hourly means at 10 m, maximum gust at 10 m and hourly precipitation totals. For tomorrow's energy, independently check next-day radiation and 100 m wind available by 16:00 Madrid. A valid maintenance feed can lack hub-height wind. Do not convert a 10 m value to hub height or substitute forecasts for missing measurements.
4. If coverage falls short, try another representative source or adjust the fictional location and retest. Keep historical assignments intact. The pilot has no live station fallback, access to equipment or permission to spend.
