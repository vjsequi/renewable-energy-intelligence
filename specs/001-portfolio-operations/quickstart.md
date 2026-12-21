# D1 · Review walkthrough

Start with the [bulk review](review.md), then follow [H3](architecture.md) and the [D1 decision rules](contracts/decisions.md). Use the examples below for a desk review. All dates use Europe/Madrid. The data are fictional. No credentials, weather calls or cloud resources are needed.

## Check the document set

Run from the root of the design branch with PowerShell 7 and Python 3.

```powershell
$env:SPECIFY_FEATURE_DIRECTORY = 'specs/001-portfolio-operations'
$env:SPECIFY_FEATURE_NO_PERSIST = '1'
pwsh -NoProfile -File .specify/scripts/powershell/check-prerequisites.ps1 -Json -RequireSpec -RequireTasks -IncludeTasks
```

Expect the feature directory and available documents including `tasks.md`. Review [coverage](traceability.md) to follow any requirement to its test and future task. The command checks document presence only.

## Three decision walkthroughs

| Step | Evidence to supply | Expected decision under D1 |
| --- | --- | --- |
| 1 · Solar | S01 is rated 10 MW. For three consecutive daylight slots with timely 800 W/m² observations supply 5.44 MW each time. | Expected 6.8 MW. The deficit equals 20%. Open one investigation on slot three. A comparable 10 MW fixture at 640 W/m² and 5.44 MW has no shortfall. |
| 2 · Existing warning | Let the observation age past 15 minutes. Restore eligible observations with expected 6.8 MW and supply consecutive readings of 6.12, 6.2 and 6.2 MW. | While weather is stale, keep the warning pending, show generation and reset any recovery credit. The fresh 6.12 MW reading restores active status. Exactly 10% below expected gives no recovery credit. The next two readings clear it. |
| 3 · Wind | Fix one forecast version. Compare two nonoverlapping three-hour blocks. Use winds 7, 8, 6 m/s, rain 0.2, 0.5, 0 mm and gusts 10, 12, 11 m/s in both. Change only the second block's middle gust to 13. | The first qualifies. The second fails at hour two. Remove the first block's middle gust in a new run. On refresh that block becomes unknown and the old comparison remains reproducible. |
| 4 · Outlook | At 16:00 use a complete 40 MWh solar and 60 MWh wind estimate. A replacement issued at 15:55 first appears at 16:01. | Preserve 100 MWh as the frozen total. Keep any later revision separate. For a 23-hour day with one missing forecast site-hour show 137/138 and Partial. |

## Solar underperformance walkthrough

Use the [approved solar benchmark](contracts/decisions.md#expected-solar-power) and [detection and recovery defaults](contracts/decisions.md#solar-detection-settings). Assume daylight, no planned outage and a fresh primary station observation of 800 W/m² for each five-minute interval. For a 10 MW site with the approved default performance factor, expected output is 10 × 800 ÷ 1,000 × 0.85 = 6.8 MW. Compare the shortfall against this weather benchmark. Recalculate it for every slot.

| Interval ending in Madrid | Actual MW | Shortfall | Operator view |
| --- | ---: | ---: | --- |
| 10:05, 10:10 | 5.44 each | 20% each | Two qualifying intervals. No warning yet. |
| 10:15 | 5.44 | 20% | The third consecutive interval opens one warning. |
| 10:20 | 5.78 | 15% | Stay active. Improvement alone does not clear the warning. |
| 10:25 | 6.12 | 10% | Still active. Recovery requires strictly less than 10% shortfall. |
| 10:30 | 6.20 | 8.82% | First recovery interval. |
| 10:35 | 6.46 | 5% | Second consecutive recovery interval. Clear the warning and retain the history. |

Try the same 5.44 MW with 640 W/m². The benchmark drops to 5.44 MW, so the shortfall is zero. A change in sunlight can explain a change in production. A warning prompts investigation and leaves measured energy and coverage intact.

**If weather expires after 10:30**, the first recovery credit is lost. The warning becomes **Pending reassessment** and generation stays visible. If current observations return for 10:35, the 6.46 MW reading earns the first new credit. A second eligible reading below 10% shortfall is still needed.

**If the 10:35 generation report is missing instead**, at 10:37 show **Unavailable** and the 10:30 reading separately as outdated. The warning becomes pending with zero recovery credit. If 6.46 MW for 10:35 arrives at 10:38 and the original weather was eligible, reassessment restores the two consecutive recovery readings. The revised history shows recovery at 10:35 and retains the pending status seen at 10:37.

**If maintenance runs from 10:30 to 10:40**, reset the 10:30 recovery credit and keep the warning pending. The 10:35 and 10:40 readings still count towards generation. With expected output of 6.8 MW, eligible readings of 6.46 MW at 10:45 and 10:50 clear the warning at 10:50. [C52](test-plan.md#scheduled-maintenance) also follows an open frozen sensor case.

Now vary only the plant's factor. At 800 W/m² a hypothetical override of 0.80 gives 6.4 MW expected. With the same 5.44 MW actual, the shortfall is 15% instead of 20%. Starting clear, three such readings would leave the site clear under the R27 opening defaults. The reported production is unchanged.

**Check the capacity cap.** At 1,200 W/m² and the default factor of 0.85, the calculation gives 10.2 MW. The plant is rated at 10 MW, so use 10 MW as the benchmark. Reported output of 8.1 MW gives a 19% shortfall. See [C65](test-plan.md#solar-capacity-cap).

## Wind and outlook walkthroughs

**Wind · C69.** At 10:00 use five consecutive hours with gusts 11, 10, 10, 10 and 11 m/s, all other checks passing. Compare the three overlapping starts. Their peak gusts are 11, 10 and 11 m/s. The 11:00 start ranks first, with 2 m/s of room below the limit. Change the middle hour to 13 m/s, then remove the 11:00 wind value. All three windows include the excess. The two starting at 10:00 and 11:00 now have missing evidence as well. They show **Unknown** with the breach. The 12:00 start shows **Failed**. See [the full horizon](test-plan.md#forecast-selection-and-wind).

**Outlook · C71.** For tomorrow's 10:00–11:00 hour S01 has 800 W/m² forecast radiation. Its factor changes from 0.85 to 0.80 at 10:30. Combine outages 10:15–10:30 and 10:20–10:45. This leaves 15 minutes on each side. At cutoff the forecast is (6.8 + 6.4) ÷ 4 = **3.3 MWh**. Cancel the second outage later and **Latest** becomes 6.8 ÷ 4 + 6.4 ÷ 2 = **4.9 MWh**. The frozen score still uses 3.3 MWh for that hour. See [outlook and scoring](test-plan.md#outlook-and-scoring).

## Independent numerical cross-check

These standard-library checks calculate expected values from the fixture inputs. They do not execute the product.

```bash
python3 - <<'PY'
from datetime import datetime, timedelta, timezone
from fractions import Fraction as F
from zoneinfo import ZoneInfo
madrid = ZoneInfo("Europe/Madrid")
for month, day, count in [(3,29,1656), (7,1,1728), (10,25,1800)]:
    start = datetime(2026,month,day,tzinfo=madrid)
    finish = start + timedelta(days=1)
    elapsed = finish.astimezone(timezone.utc) - start.astimezone(timezone.utc)
    assert 6 * (elapsed // timedelta(minutes=5)) == count
assert (F("4.2") - F("3.9")) / 12 == F("0.025")
expected = min(10, 10 * F(800,1000) * F(85,100))
assert expected == F("6.8") and F("5.44") / expected == F(4,5)
raw = 10 * F(1200,1000) * F(85,100)
capped = min(10, raw)
assert raw == F("10.2") and capped == 10
assert (capped - F("8.1")) / capped == F("0.19")
assert (raw - F("8.1")) / raw > F("0.20")
errors = [100-90, 120-125]
assert sum(map(abs,errors))/2 == 7.5 and sum(errors)/2 == 2.5
print("Reference arithmetic passed")
PY
```

## Review the control boundaries

Use [C81–C84](test-plan.md#combined-control-cases) as a desk exercise. Compare trusted sunlight rising by 499 and 500 W/m². Withdraw the evidence behind the 100 MWh freeze and recalculate accuracy from the remaining 120 versus 125 MWh day. Revoke S02 on a warm view without changing production. Finally try a rollback that would reinstate the old grant. Expect a flag only at the boundary, a preserved freeze with a −5 MWh bias on the remaining day, a newly scoped S01 result and refusal of the unsafe restore.

## Local implementation

The isolated harness must provide an isolated seed, a controllable UTC clock, a recording transport, synthetic identities and a local read-service double. The target commands after the referenced files exist are `python3 -m pytest tests/contract tests/unit` followed by `python3 -m pytest tests/integration`. Require no network for these suites. The SQL, authenticated cloud, provider and capacity trials have separate prerequisites in the [test plan](test-plan.md). Report blocked checks as blocked. The [offline run instructions](../../README.md) cover the initial subset. Review the [evidence and limits](security/stage-5.md).
