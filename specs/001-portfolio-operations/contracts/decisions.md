# D1 · Operator decisions

[Requirements](../spec.md) · [Data model](../data-model.md) · [Worked examples](../quickstart.md)

**Review status.** R1–R24 and R50–R52 are confirmed. R52 confirms the two detectors, investigation groups, configurable dbt rules, separate BigQuery history, the frozen sensor opening and recovery defaults and lower confidence at zero or rated capacity. Within R25–R49 the owner confirmed the R25, R28 and R29 response to outdated observations, missing or late generation, scheduled maintenance, night and low expected output, the R26 capped benchmark with a default factor of 0.85 and per-plant overrides, the daylight classification at the interval midpoint and the R26–R27 solar detection and recovery defaults and the R27 ranking of active underperformance warnings. Use the remaining B1 settings as [D1 defaults for bulk review](../review.md). Examples illustrate simulated decisions only. They convey no operating safety limits.

## Shared calendar and evidence

Use one evaluation instant and one immutable set of eligible inputs for a response. Select records actually available by that instant. An input may be used for a later historical reassessment without rewriting the answer previously shown. Keep the two results separately.

Construct each day from Madrid midnight to the next Madrid midnight. Enumerate in UTC. The slot ending at 00:00 belongs to the preceding day. Repeated local hours carry different offsets. A skipped hour contributes no expected slots. Today's full-day coverage uses the entire expected day under R21. Label a separate elapsed-only query explicitly. For slots still ahead, exclude them from missing-site alarms. Show the previous authorized value and original time as outdated when required. With no history use “No previous reading” and “—”. A complete measured zero remains a valid result.

## US1 · Solar investigation · R4, R22, R24–R29

For each active solar site, process slots in measurement order. Resolve the [primary station at slot start](../data-model.md#station-assignments). Select the latest radiation sample measured at or before slot end and available by assessment under the [revision policy](events.md#observation-and-forecast-revisions). Require original-valid quality. A newer measurement explicitly marked invalid or derived interrupts assessment until valid radiation returns. Keep the prior valid observation labelled as historical. Another station or a fresher temperature reading cannot replace missing or outdated radiation. If a newer reading for that instant corrects an older one, use the valid correction at the requested revision. Never substitute forecast or synthetic driver data.

- Live eligibility uses actual assessment time minus observation time. At exactly 900 seconds it is current. Beyond 900 seconds mark it **Outdated**, show the time, suspend new warnings and show **Insufficient current weather data**. No eligible observation means insufficient evidence. A newer observation after the interval cannot explain that interval.
- For historical reassessment use the original assessment instant for the slot, or its recorded R9 absence deadline when the report was missing. Test observation age against that clock and record the time of reassessment separately. Honor original availability for selecting the observation being corrected. Apply an explicit correction or withdrawal to that same sample in revised history. If the original clock or observation evidence is missing, mark the assessment indeterminate. A retrospective result is labelled revised. Live resumption requires eligible current evidence. A renewed download cannot extend age.
- Apply the [night and low light rule](decisions.md#night-and-low-light) and [scheduled maintenance rule](decisions.md#scheduled-maintenance) independently. Show the reason for exclusion.

### Weather integrity

For each assigned primary station compare successive **original-valid daylight radiation samples** using their measurement instants, before rounding. Require the same station and assignment, exactly ten minutes apart with no intervening invalid or withdrawn sample. Use the site daylight classification at each sample instant for this diagnostic. Start a new series after a gap, darkness or reassignment. Never count reuse of a sample in two five-minute slots as a pair. Recompute affected adjacent pairs on correction.

Flag the later sample when the absolute change meets or exceeds the [reviewed threshold](operations.md#reviewed-settings), initially **500 W/m²**. Carry the flag into dependent explanations and qualification counts. A plausible flagged value remains eligible subject to normal age, quality and daylight checks. A failed download never renews the previous sample or invalidates it on its own. Preserve measured generation on loss of trust. A withdrawal interrupts assessment, resets counts and leaves open warnings pending with a reason.

This flag cannot itself open or resolve a detector. The separate R52 default still requires **six identical unrounded five-minute generation readings** and a radiation range of at least **200 W/m²** across those eligible slots. Changing the diagnostic alone leaves both detector histories intact.

### Expected solar power

**Confirmed R26 pilot benchmark.** For an eligible station observation, calculate the expected power for the plant’s five-minute interval.

**Expected MW = min(rated MW, rated MW × (observed solar radiation ÷ 1,000 W/m²) × plant performance factor)**

Use observed radiation in W/m² and the [factor effective at slot start](../data-model.md#logical-entities), default 0.85. The 1,000 W/m² reference scales the full observation, including values above 1,000 W/m². Cap only the resulting power after applying the factor. Retain the original observation for the frozen sensor check.

Use the capped, unrounded result for the shared eligibility minimum and for shortfall = (expected − actual) ÷ expected. Check eligibility before dividing. A valid actual zero counts. Use the [confirmed ranking](decisions.md#solar-warning-ranking) for active warnings. Keep measured generation and energy independent of the estimate.

This simple benchmark omits explicit adjustments for panel temperature, orientation and shading. An R27 warning highlights a sustained deviation for investigation. [C65](../test-plan.md#solar-capacity-cap) checks when the cap changes the decision. Expose the [calculation and its inputs](reads.md#solar-calculation) for each eligible assessment.

### Solar detection settings

The owner approved these five independently configurable defaults. Use the effective version of the solar rule. Compare unrounded values, count one winning reading per site and slot and retain the applied settings with the assessment.

| dbt setting | Default | Qualification |
| --- | ---: | --- |
| `min_expected_fraction` | 0.10 | Both solar detectors require daylight and expected MW of at least 10% of site rating. |
| `opening_shortfall_fraction` | 0.20 | Actual MW must fall at least 20% below expected MW for the slot. |
| `opening_readings` | 3 | Open once on the third consecutive qualifying slot. Duration is count × five minutes. |
| `recovery_shortfall_fraction` | 0.10 | Count a slot toward recovery only when its shortfall is strictly below 10% of its expected MW. |
| `recovery_readings` | 2 | Clear on the second consecutive qualifying slot (10 minutes). This count belongs to the solar rule and is independent of the frozen sensor count. |

The expected power floor uses rated capacity as its denominator. Recovery uses the expected MW for each slot. Changing the floor leaves the recovery threshold unchanged. The table uses the approved opening and recovery defaults. R25 and R28 confirm the response to outdated observations, missing generation, scheduled maintenance, night and low expected output. Use the confirmed [pending warning details](reads.md#pending-warning-details) throughout the pending period. Show [recovery progress](reads.md#recovery-progress) for both detectors when confirmation is outstanding. The other interruptions use the D1 defaults below.

| Prior state | Eligible new evidence or event | Result |
| --- | --- | --- |
| Clear | Eligible slot | At or above the shortfall threshold, increment the opening count. Open once when the required count is reached. A smaller deficit resets the count. |
| Active | Shortfall below the recovery threshold | Increment the recovery count once per eligible slot. Clear only when the configured count is reached. |
| Active | Shortfall at or above the recovery threshold | Reset recovery to zero and stay active. Exactly 10% resets the count at the default setting. |
| Active or pending | Radiation observation becomes older than 15 minutes | Keep the same warning **Pending reassessment** and reset recovery to zero. Generation stays visible. Resume automatically with fresh eligible evidence. |
| Clear | Radiation observation becomes outdated | Pause new warnings under R24. Restart the opening count with fresh evidence. |
| Clear or open | Generation confirmed missing at the [two-minute deadline](events.md#report-clock) | Mark the interval **Unavailable**. Break the consecutive sequence. Keep an existing warning **Pending reassessment** with recovery at zero. The gap cannot open or clear a warning. |
| Clear or open | Scheduled maintenance starts | Suspend new warnings. Keep open warnings pending. Reset both counts. Resume automatically with eligible evidence after maintenance. |
| Clear or open | Night or expected output below the minimum | Keep open warnings pending, reset both counts and continue recording generation. Resume with eligible daylight readings. |
| Clear or open | Invalid weather or unknown daylight | Reset both counts. Keep an existing warning pending with its last assessment time. A gap cannot clear or create one. |
| Pending | Fresh eligible result | At or above the recovery threshold restore active and reset recovery. Below it, increment the recovery count. Remain pending until the configured count is reached, then clear. |

**Missing and late generation.** Wait for the R9 deadline before declaring a slot missing. A receipt exactly at the deadline counts. Resume automatically on the next eligible slot, even if an earlier gap is still open. If a valid report fills the gap, replay from the last stable state before that interval in measurement order. Apply the weather and configuration appropriate to each slot. A complete revised sequence can restore consecutive readings across the former gap. Recompute later states until they and their counters converge. Keep the original display and the time of reassessment alongside the revised history. A late report cannot remove a weather expiry, bridge a maintenance interruption or displace newer generation.

**Expiry during recovery.** Apply the reset on the weather deadline even when no report arrives. Preserve the interruption in live history. The first eligible post-expiry slot can earn recovery credit immediately. Reassessing a slot already counted before expiry cannot restore that credit. Never carry a pre-expiry credit across the interruption. A refreshed page or repeated download cannot earn credit. If the warning is already pending and weather expires again, reset any new progress.

Progress explains the existing active or pending state. It does not change the case status, ranking or group. Advance at most once per slot, including when a screen is refreshed. On a correction, replay from the preceding stable state. Preserve the earlier warning, revised sequence and reasons. Prevent duplicate warnings on replay. Show evidence in the product only.

### Solar warning ranking

**Confirmed for R4 and R27.** Compare active underperformance warnings by the latest eligible percentage shortfall, largest first. When percentages match, rank the plant with the longest duration of underperformance first. Use the stable site ID to break a remaining tie. A separate meter warning leaves the underperformance rank unchanged.

**D1 comparison details.** Compare unrounded shortfalls before display formatting and use ascending site ID for exact ties. For an uninterrupted run, include the qualifying five-minute readings that opened the warning. Three consecutive qualifying intervals already represent 15 minutes at opening. Repeated reads and retries add no time. Use the same evidence revision for each comparison.

In [C57](../test-plan.md#solar-warning-ranking), S03 at 45% for 15 minutes leads S01 at 30% for 45 minutes and S02 at 30% for 20 minutes. S03 and S02 each fall 2.448 MW short. The percentages distinguish the impact relative to each plant’s expected output.

### Solar investigation groups

**Confirmed for R4, R25, R27 and R52.** Give each affected plant one entry. Use the first matching group below. Show every open reason with its own status. When both warnings are active the plant appears in the first group with both reasons.

| Priority | Group | Sort within the group |
| --- | --- | --- |
| 1 | Active underperformance | [R27](decisions.md#solar-warning-ranking) · Largest current percentage shortfall, then longest underperformance, then site ID. |
| 2 | Suspected frozen sensor is the only active warning | Highest sensor confidence, then longest duration of the frozen readings. |
| 3 | Pending reassessment with no active warning | Longest time pending first. |

**D1 details for mixed states and ties.** When one reason is active and the other pending, the active reason determines placement. Keep the pending reason visible. Use ascending site ID for exact ties in groups 2 and 3. Within group 2, standard confidence precedes lower confidence. Measure an uninterrupted frozen run from the start of its first qualifying interval. Within group 3, use the earliest start of a still-pending period among the site's open reasons. Reactivation ends that period. Repeated reads and additional interruption reasons cannot restart it.

A pending warning retains its own [last valid assessment and pending start](reads.md#pending-warning-details) regardless of its group. A new valid assessment can update the evidence while recovery is still incomplete. Retain the pending start until that warning reactivates or resolves.

Recompute placement from the selected revision when a reason changes state. Resolving one reason leaves the other visible. When neither reason is active or pending, remove the site from the current list and preserve its history. [C58–C60](../test-plan.md#solar-investigation-groups) exercise these transitions and ordering rules.

### Night and low light

**Confirmed for R25, R26, R28 and R52.** Both solar detectors require daylight and expected power at or above the configured fraction of rated capacity. Compare unrounded expected MW with rating × `min_expected_fraction`. Use the same minimum for both detectors. A low actual reading alone never triggers this pause.

- If the interval is classified as night or expected output is below the minimum, pause opening and recovery for both rules. Keep valid readings, including measured zeros, in generation, energy and coverage. A pause cannot create or resolve a case.
- Keep open cases **Pending reassessment** with the same IDs and original frozen MW where applicable. Reset all opening and recovery counts and discard both the identical-reading and radiation windows. No sequence spans an excluded slot.
- Resume automatically on the first eligible daylight reading at or above the minimum, once all other checks pass. That reading can begin a new sequence or count towards recovery. At a 10 MW site with the default minimum, 1 MW expected qualifies. Zero actual MW then gives a 100% shortfall and can start a new meter window. See [C54 and C55](../test-plan.md#night-and-low-light).

**Confirmed daylight rule.** For both detectors, classify each five-minute interval once using the sun’s elevation at the plant at the midpoint of the measurement interval. Use that result for the entire interval, even when sunrise or sunset falls within it. Keep the minimum expected power and other eligibility checks separate.

**D1 calculation details.** Subtract 150 seconds from the measured interval end in UTC. Use the site coordinates effective for that interval and a versioned local astronomical calculation. A station reassignment, report delay or change to the display time zone cannot move the midpoint or the plant. D1 treats unrounded elevation strictly above 0° as daylight and 0° or below as night. If the site position is missing, mark daylight unknown and pause assessment while preserving valid generation.

If the sun rises above the horizon at 07:03, the interval ending at 07:05 counts as night because its midpoint is 07:02:30. If the sun drops below the horizon at 19:03, the interval ending at 19:05 counts as daylight because its midpoint is 19:02:30. See [C56](../test-plan.md#night-and-low-light).

### Scheduled maintenance

**Confirmed for R25, R28 and R52.** At the affected site, keep collecting generation throughout planned maintenance. Include each valid winning reading once in power, energy and coverage. Apply the usual missing-report rules if a report is absent. Other sites continue normally.

- At maintenance start, pause both solar underperformance and frozen sensor detection. Keep each open case **Pending reassessment**. Reset all opening and recovery counts and discard the rolling radiation and identical-reading windows. Keep the original frozen MW as the reference for an open meter case.
- During maintenance, readings cannot open, reactivate or resolve a case. A retry or late delivery of a maintenance reading can update generation history without earning warning credit.
- At maintenance end, resume assessment automatically. Count only eligible post-maintenance readings. The first can earn recovery credit against the same case. The end of maintenance alone cannot clear it.

**Confirmed interval boundary.** Compare the full five-minute measurement interval with each scheduled maintenance period for the same site, regardless of report arrival time. Both intervals include their start and exclude their end. Any positive overlap excludes the entire reading from detection and recovery for both rules. Keep the full measured energy and coverage. Apply the same rule during replay.

A slot ending exactly when maintenance starts can count towards the preceding sequence. The maintenance start still resets the counts. A slot starting exactly when maintenance ends can count towards the new sequence. All other eligibility checks still apply.

For maintenance from 10:02 to 10:12, exclude the slots ending at 10:05, 10:10 and 10:15. Although maintenance has ended by 10:15, that reading includes two minutes of work. The first full slot after maintenance ends at 10:20. See [C51–C53](../test-plan.md#scheduled-maintenance).

## Anomaly detection

**R52.** Use only the winning valid reading for each site and five-minute interval after corrections, duplicate handling and unit conversion. Every valid slot contributes to production once. A detector can flag it for investigation without changing eligibility, quarantine, coverage, forecasts or scores. Keep simulator fault labels outside the models.

**Configuration.** A versioned dbt seed supplies the enabled detectors, eligible technology and parameters. Select one version per rule and technology at the UTC slot start. Require aligned, non-overlapping effective periods, integer counts, explicit units and valid bounds before activating a release. Retain the last verified release on failure. Save the selected versions with each assessment. A new version starts a fresh window. Replay uses the original versions unless explicitly reassessing a new revision.

**Approved frozen sensor defaults.** Both opening conditions must hold over the same rolling window. Configure the two opening thresholds and the recovery count independently in [the rule version](../data-model.md#physical-organization-in-bigquery).

| dbt setting | Default | Meaning |
| --- | ---: | --- |
| `consecutive_readings` | 6 | Require this many consecutive five-minute slots with identical MW before display rounding. Six slots cover 30 minutes. Derive duration from count × five minutes. |
| `min_radiation_range_w_m2` | 200 | The highest eligible radiation observation minus the lowest in those slots must reach or exceed this many W/m². The peak and minimum can occur anywhere in the window. |
| `recovery_readings` | 1 | Resolve on the first subsequent eligible reading that differs from the frozen MW by default. Require a positive integer. |

| Detector | Evidence | Operator action |
| --- | --- | --- |
| Solar underperformance | Use the existing US1 assessment above, including the approved opening and recovery settings and the exclusions above. Derive the history from its transitions. | Investigate why reported generation is below the weather benchmark. |
| Suspected frozen sensor | Apply both opening conditions at each slot end, including zero and rated power. Limit the pilot to the generation meter at each solar site. The radiation test has no equivalent at wind farms. | Check the meter, reporting path and any output limit. A constant reading alone cannot establish a hardware fault. |

**Confidence in a frozen sensor.** Once both conditions hold, compare the repeated MW before display rounding with zero and the site's rating effective for the measurement window. At exactly either value, assign **lower** confidence. A plant can stop generating or reach its output limit while sunlight varies. For readings between these values, use **standard**. Neither label establishes a hardware fault. Record the reason alongside the label. Keep the same thresholds and warning visibility for both levels. Confidence sets priority only within the second [investigation group](decisions.md#solar-investigation-groups). Underperformance ranking, energy and coverage stay unchanged.

**Frozen sensor example for review.** S01 reports 4.2 MW in each interval ending 10:05 through 10:30. The first interval starts at 10:00. Fresh primary station readings are 400, 440, 480, 520, 560 and 600 W/m². The range is 200 W/m². Expected output changes from 3.4 to 5.1 MW. Flag the meter when the slot ending 10:30 is assessed. The largest shortfall is below 20%, so the shortfall warning stays clear. The six readings contribute 2.1 MWh.

**Approved recovery.** For an active or pending case, compare each subsequent eligible slot with the frozen MW before rounding. With the default of one, a different value resolves the case immediately, including a change to or from zero or rated power. Recovery needs no new opening window or minimum radiation range. Record the resolving slot and retain the opening evidence. The default one-reading rule resolves immediately on a qualifying change. Only a higher recovery count can leave an open meter warning with partial progress. R27 governs solar shortfall recovery independently.

For a recovery count above one, require consecutive eligible five-minute slots that each differ from the original frozen MW. They may equal each other. A return to the frozen value or a gap in eligible slots resets progress. Count each slot once, even on retry. For example, with a frozen value of 2.4 MW and a recovery count of two, readings of 5.1 MW in two successive slots resolve the case. Retrying the first slot cannot resolve it.

**Meter lifecycle**

- Apply the confirmed [maintenance](decisions.md#scheduled-maintenance) and [daylight and minimum power](decisions.md#night-and-low-light) rules to the meter. Use the same observation eligibility checks as US1. Require one primary station assignment and site configuration throughout the window. Each slot uses only observations eligible at its own assessment. Retrieving the same observation again cannot create a change in sunlight.
- Before opening, a changed reading starts a new run. A gap, stale weather, exclusion or change of assignment breaks the run. An observed zero can qualify for underperformance as well as a lower-confidence meter warning. A missing reading cannot stand in for zero.
- After opening, continuing evidence updates the same case. If the evidence becomes insufficient, retain it as pending and rebuild the qualifying window before reactivation. Check for recovery as soon as eligible evidence resumes. A gap alone cannot resolve the case. Track any new constant run from the first changed slot. A correction replaces the affected slot during replay.
- Keep both rule results independent. Apply the confirmed [investigation groups](decisions.md#solar-investigation-groups). At zero, explain that the plant could have stopped and the operator should check both plant status and the meter.

**History for both rules.** Append transitions to the [history table](../data-model.md#physical-organization-in-bigquery). On correction, replay from the last stable state including the preceding window. Append a revision superseding any affected transition. Withdraw a disproven opening explicitly, preserve what the operator originally saw and invalidate affected summaries. Replaying unchanged evidence or polling a page cannot add a transition.

### Changes during an investigation

Apply a new station assignment, site rating, factor or shared eligibility version at slot start. Begin new sequences for both detectors so that a change in station cannot create an artificial radiation range. A detector-specific version change resets just that detector. Preserve each open case as pending, its last assessment and the original frozen value. Use the first eligible new slot immediately, including for recovery. A reset without evidence never resolves a case. Disabling a rule suspends assessment with a visible reason. On reactivation apply the same reset. No repeated credit for the boundary slot.

For ranking, count the five-minute qualifying run through opening. While active, add eligible intervals up to the latest assessment, including incomplete recovery. Freeze duration across a pause. On reactivation start the displayed continuous duration with the new active run, keeping the original case age separately. A meter that remains unchanged after a pause needs a complete qualifying window again. A changed value can still resolve it on the first eligible reading. See [C36–C42](../test-plan.md#anomaly-detection) and [C66–C67](../test-plan.md#solar-evidence-and-revisions).

## US2 · Wind maintenance · R5, R20, R30–R34

Evaluate a fictional three-hour ground inspection in the interval from evaluation time through 48 elapsed hours later. Start at the first whole hour at or after evaluation. Include only windows that finish within the horizon. Step by one elapsed hour. Convert to local time and offset for the user.

1. Apply [forecast selection](events.md#observation-and-forecast-revisions) at evaluation time. Use a single version for the comparison. Age ≤6 hours qualifies. If the run is too old or unavailable, return unknown with the reason.
2. For each of three elapsed hours require mean 10 m wind ≤8 m/s, maximum gust ≤12 m/s and precipitation ≤0.5 mm. Preserve the margin for each criterion. A threshold equality passes. Unknown units or missing required values give **Unknown**. If a violation is also known, show the first violating hour and reason alongside the gap.
3. Complete windows with any excess are **Failed**. Others are **Candidate**. Rank candidates by lowest maximum gust, earliest UTC start, then site. An empty candidate list gives counts and reasons for failures and unknowns. Never present a work authorization.
4. Pin an open comparison to its run. Signal supersession when a newer run appears. Explicit refresh produces a new comparison with changed hours and preserves the previous one. Expired comparisons remain historical only.

### Window evidence and refresh

Generate overlapping windows from the calendar even where forecasts have gaps. At 10:00, 48 complete hours give 46 starts per site. At 10:10 the first possible start is 11:00 and 47 full hours give 45 starts. Work in UTC. For the Madrid autumn change a window starting 01:00 +02:00 ends at 03:00 +01:00 and covers both 02:00 hours. A missing repeated hour cannot be filled with the other one.

For each required hour and variable, store limit minus value in its own units. For a complete window the smallest margin per variable gives the closest approach or largest excess. For an incomplete window label any available margins as partial. List every gap and breach, ordered by UTC hour, then wind, gust, rain. Distinguish the first breach from the worst margin. Never combine margins in different units. Rank all candidates before paging. Allow overlapping candidates because each is a separate possible start. State the fictional task and limits on each comparison.

Pin site, evaluation instant, horizon, run, rule release and result under a comparison ID. A later eligible version marks the pinned comparison superseded. Show its original ranking as historical until explicit refresh. A passed start or expired run removes its current recommendation even on a pinned screen. Preserve the original finding with a historical label. Refresh uses the current horizon and eligible run. Compare on site and UTC start and distinguish changed inputs, changed status, newly visible and elapsed starts. [C69–C70](../test-plan.md#forecast-selection-and-wind) exercise both limits and time changes.

## US3 · Tomorrow’s energy · R6, R20, R33–R38

Freeze one estimate for the next local day at 16:00 Europe/Madrid. The job checks the local due date and is idempotent by cutoff and target day. Use every elapsed delivery hour (23, 24 or 25). Partition forecasts by site, version and technology.

**As-of selection.** Apply [forecast selection](events.md#observation-and-forecast-revisions) independently for each site at cutoff. Use one run per site, retain the list of contributing runs and leave uncovered hours missing. Reject future issues. If a job runs late, reconstruct only from contemporaneous evidence. Where the original state cannot be demonstrated, return unavailable. Later updates use a distinct latest estimate.

**Projection.** Use mean forecast radiation and the R26 capped formula for solar. Use the factor effective for each delivery interval from the configuration known at the forecast cutoff. If it changes within an hour, weight each segment by elapsed available time. Preserve that configuration with the frozen estimate. Later changes can inform a new estimate. Require a valid hourly mean even for a night hour. For an hour with all twelve site midpoints at or below the horizon use zero. For mixed hours the hourly mean already includes the dark portion. Do not apply a second daylight discount or the R26 investigation floor. For wind use forecast hub-height wind in m/s with this illustrative curve for all three fictional farms.

| Hub-height speed v | Fraction of installed MW |
| --- | --- |
| v < 3 or v ≥ 25 | 0 |
| 3 ≤ v < 12 | (v³ − 3³) ÷ (12³ − 3³) |
| 12 ≤ v < 25 | 1 |

Require the correct variable for each technology. Cap power at rating. Multiply power by the available fraction of the delivery hour, using the union of planned outages known by cutoff. Ignore later outage notices for a frozen estimate. Missing weather remains missing. Illustrate sensitivity by rerunning the same eligible hours with sunlight multiplied by 0.8 and wind by 0.9, then by 1.2 and 1.1. Label by input direction. Wind cut-out means higher input can reduce output. These are illustrative cases without probabilities.

### Frozen and latest estimates

1. At cutoff bind the next Madrid date, expected site-hours, site configurations, selected runs, rules and known outage revisions in a manifest. Build central and both sensitivity cases together. Publish once by target and cutoff after checking each expected key appears once per case. Until complete show **Awaiting cutoff** before 16:00 or **Delayed** once due. Preserve a documented finding of no eligible forecasts as **Unavailable**. A retry of the same freeze returns the original evidence. Conflicting repeats block replacement.
2. As a separate query, evaluate **Latest** against the request clock for the next local day. Return the target day explicitly. Preserve previous estimates by reference and never roll yesterday’s estimate onto a new target. For a frozen result show age at cutoff, even after its run expires for live use. Compare changes only on a common target, scope and case.
3. For each site-hour split at effective configuration and outage boundaries. Select the most recent revision of each outage known by evaluation, discard cancellations, clip to the hour and merge overlaps. Sum capped MW × available seconds ÷ 3,600 across segments. Count one site-hour per active site with any active segment. Require all active segments to be assessable. Missing required weather or configuration excludes the entire site-hour, even during an outage. A verified full outage with valid inputs yields a covered zero.
4. Hold coverage, selected run, configuration and outage intervals fixed across sensitivities. Apply each multiplier to the input before the cap or curve. For W01 at 24 m/s, the central case yields 20 MWh in a full available hour, while 26.4 m/s in the higher-input case reaches cut-out and yields zero.

### Coverage and scoring

**Coverage.** Sum eligible site-hours for each technology and the authorized portfolio. Show counts, missing sites and hours. Partial data yields **Partial**. No eligible data yields **Unavailable**.

**Daily errors.** Compare the frozen central case with complete simulated actuals for the same scope and periods. For a full site-hour require all twelve winning slots. For a partial active hour require every expected five-minute slot in the active portion.

Use the 30 dates ending on the last completed Madrid day, without extending the period to replace excluded days. Fix a common authorized site set for each daily pair. Compare expected site and interval membership before comparing counts. A missing wind slot can exclude the wind and portfolio scores while leaving solar eligible. For each eligible day compute error as the sum of forecast MWh minus the sum of actual MWh. Average absolute daily errors for MAE and signed daily errors for bias, equally weighting eligible days. A positive bias means overprediction. No eligible dates gives a null score.

For each group choose one baseline date, the most recent completed local day with complete simulated actuals for every site in the group available before the 16:00 cutoff. Preserve those then-current revisions. Require the same sites and local hour sequence including repeated-hour occurrence. If the chosen day has a different shape, exclude the pair from the comparison. Never search for an easier match. Display the primary score and the common-day comparison with separate date lists, denominators and exclusion reasons. A correction to target actuals revises the scores, while the original comparison input, forecast and earlier results remain reproducible. See [C71–C74](../test-plan.md#outlook-and-scoring).

## Withdrawn evidence

A dispute about an input's origin or integrity differs from a routine newer forecast or normal expiry. Append an [integrity notice](../data-model.md#integrity-and-access-records) and invalidate all dependent results immediately. Exclude the disputed input while reassessing, preserving prior decisions with a visible warning. Apply these rules by actual input membership, even when the underlying numbers have not changed.

- **Solar and wind.** Reassess solar history under the original clocks. Keep valid production. Mark affected wind starts **Unknown** if a required check is unverifiable, preserving independently verified breaches. Flag the original pinned comparison and show the new assessment separately. No field authorization follows.
- **Outlook.** Exclude unverifiable site-hours from Latest and from a freeze being made now. Show Partial or Unavailable as coverage dictates. After freezing, keep the 16:00 Madrid manifest, MWh and original coverage immutable. Display a warning on the affected historical estimate and every dependent total. Never insert a later run into the frozen result.
- **Accuracy.** Suspend each affected group and date pair immediately. A disputed frozen input excludes the date from both the primary and common-date comparison, including the persistence pair. A baseline-only dispute affects just the comparison. Record the exclusion once per series with its reason and return null daily errors. Recompute over unaffected eligible dates without extending the 30-day window. Show null for an empty set. Keep unaffected groups available.
- **Disposition.** Confirmed compromised evidence stays excluded. A reviewed clearance requires independently verified original evidence. Append a new revision and recalculate eligible pairs from the preserved cutoff and applicable actuals. Preserve earlier scores and notices. A declared compromise also requires [human authorization to resume](operations.md#incident-recovery). Routine late arrivals, expiry and corrections retain their existing rules.
