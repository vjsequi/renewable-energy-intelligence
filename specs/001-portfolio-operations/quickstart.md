# D1 · Review walkthrough

Read [H3](architecture.md), then the [D1 decision rules](contracts/decisions.md). Use the examples below for a desk review. All dates use Europe/Madrid. The data are fictional. No credentials, weather calls or cloud resources are needed.

## Check the document set

Run from the root of the design branch with PowerShell 7 and Python 3.

```powershell
$env:SPECIFY_FEATURE_DIRECTORY = 'specs/001-portfolio-operations'
$env:SPECIFY_FEATURE_NO_PERSIST = '1'
pwsh -NoProfile -File .specify/scripts/powershell/check-prerequisites.ps1 -Json -RequireSpec -RequireTasks -IncludeTasks
```

Expect the feature directory and available documents including `tasks.md`. Review [coverage](traceability.md) to follow any requirement to its test and future task. The command checks document presence only.

## Three decision walkthroughs

| Step | Evidence to supply | Expected decision under the B1 proposals |
| --- | --- | --- |
| 1 · Solar | S01 is rated 10 MW. For three consecutive daylight slots with timely 800 W/m² observations supply 5.44 MW each time. | Expected 6.8 MW. The deficit equals 20%. Open one investigation on slot three. A comparable 10 MW fixture at 640 W/m² and 5.44 MW has no shortfall. |
| 2 · Existing warning | Let the observation age past 15 minutes. Restore eligible observations with expected 6.8 MW and supply consecutive readings of 6.12, 6.2 and 6.2 MW. | Keep the pending warning with its last assessment. Exactly 10% below expected gives no recovery credit. The next two readings clear it. |
| 3 · Wind | Fix one forecast version. Compare two nonoverlapping three-hour blocks. Use winds 7, 8, 6 m/s, rain 0.2, 0.5, 0 mm and gusts 10, 12, 11 m/s in both. Change only the second block's middle gust to 13. | The first qualifies. The second fails at hour two. Remove the first block's middle gust in a new run. On refresh that block becomes unknown and the old comparison remains reproducible. |
| 4 · Outlook | At 16:00 use a complete 40 MWh solar and 60 MWh wind estimate. A replacement issued at 15:55 first appears at 16:01. | Preserve 100 MWh as the frozen total. Keep any later revision separate. For a 23-hour day with one missing forecast site-hour show 137/138 and Partial. |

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
expected = 10 * F(800,1000) * F(85,100)
assert F("5.44") / expected == F(4,5)
errors = [100-90, 120-125]
assert sum(map(abs,errors))/2 == 7.5 and sum(errors)/2 == 2.5
print("Reference arithmetic passed")
PY
```

## After separate build approval

The future harness must provide an isolated seed, a controllable UTC clock, a recording transport, synthetic identities and a local read-service double. The target commands after the referenced files exist are `python3 -m pytest tests/contract tests/unit` followed by `python3 -m pytest tests/integration`. Require no network for these suites. The SQL, authenticated cloud, provider and capacity trials have separate prerequisites in the [test plan](test-plan.md). Report blocked checks as blocked. No application or test suite is included here.
