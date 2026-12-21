# Recovery exercise

**Stage 5 developer exercise, 21 December 2026.** See the [revision, test results and outstanding reviews](validation.md). This run used synthetic receipts and isolated state. There is no live recovery authorization or measured service recovery time.

## Run and compare

From the repository root in the locked analytics environment run the following checks.

```bash
pytest -q tests/integration/test_recovery.py tests/integration/test_delivery.py \
  tests/integration/test_control_release.py tests/integration/test_outlook.py \
  tests/integration/test_refresh.py tests/contract/test_replay.py \
  tests/contract/test_source_inputs.py tests/contract/test_schema_evolution.py
```

| Exercise | Observed in the fixture | Reason to keep a hold |
| --- | --- | --- |
| C24, ST-07C/D | From 24 October 2026 at 22:00 UTC, 24 elapsed hours include both Madrid 02:00 hours. Six sites × 288 periods gave 1,728 slots. The 1,730 accepted attempts included a correction and a retry. The warehouse copy also repeated a delivery. | An omitted archive attempt prevented reconciliation. A broker acknowledgement alone cannot establish complete membership. |
| C32–33 | With the archive restored in reverse order, a 6,000 kW correction replaced 3 MW once. A later retry of the original left **432.25 MWh** across the portfolio, up 0.25 MWh. The first deadline stayed fixed. A separate two-site replay yielded 0.825 MWh before a distinct S01 correction restored 4.2 MW. | The missing v1 decoder raised an error even with v2 installed. Live retirement still requires completed migration and drained retries. Generation v1 was refused while observation v1 and generation v2 remained available. |
| C78–80, ST-01E | A disputed S01 correction retained its receipt and policy reference. Suspension prevented further submissions under the old identity. S02 continued. Only an isolated replacement binding accepted the new sender. An observation without verified rights was withheld. | Track every downstream warning, score and operator affected by the suspect interval. A trusted origin, current rights and human authorization remain necessary. |
| C79, C83, ST-07D | After losing the summary and removing S01 access, the original operator token failed on both routes. A fresh authorized view returned S02 alone at 3 MW. [Retention exercise](qualification.md) records expired backup exclusions. | A previous successful read cannot reauthorize recovery. Loss of the evidence writer blocks new decisions. |
| C84, ST-02D, ST-10D | The incident fixture recorded two holds and seven refusals before a verified fixture with a separate owner decision. At 55 simulated minutes review finished inside one hour. Repeating at 61 minutes recorded a miss. [Settings](../tests/integration/test_control_release.py) and [frozen outlook](../tests/integration/test_outlook.py) have separate regression checks. | A missing review, incomplete scan result, stale grant, missing settings or absent writer keeps the hold. Do not silently substitute a newer forecast for disputed frozen inputs. |

## Procedure for a separately authorized exercise

1. Start the UTC incident clock at detection. Freeze promotion in the affected scope. Record the last valid revision, expected attempts, policy revision, decision references, outstanding deadlines, responder and owner notification in a separate restricted incident log. Preserve the previous pointer. If the normal journal is down, use the authorized independent incident channel.
2. Contain only the implicated producers, sources or digest. Trace in-flight and previously disclosed results. Preserve original timestamps, release history and integrity notices. Determine whether unaffected data can still be verified.
3. Restore retained messages or archived Avro into isolation. The configured message retention is 48 hours. Reconcile all three copies against the independently closed intake interval, including ambiguous acknowledgements. Verify schema decoders and source rights. Apply the earliest applicable expiry before considering any replay output.
4. Compare canonical slots, units, per-site energy and coverage, warning transitions, planning periods, forecast inputs and score histories under the original versions. Rebuild lost summaries from verified warehouse data. Test direct and cached reads with current permissions and rejected former scopes. Check deadlines, evidence continuity and incident notices at each interface.
5. Keep serving the last verified state only where rights and integrity permit. On any difference retain the hold and document affected periods. Require independent evidence for the exact artifact and settings, a working writer and an explicit owner decision after compromise. Only an authorized operator may perform a switch. Recheck scopes and totals afterward, reverting to the preserved verified pointer on failure.
6. Stop the recovery clock after review and validated resumption. Record elapsed time, missed deadlines and lost reproducibility. Count every scheduled minute for monthly availability, including missing probes as failures. A verified no-data answer counts as a success. Report each channel and their intersection.

**Still open.** No real incident notification, managed storage restore, service switch, human review duration, monthly availability or full recovery of all business products from the same raw archive was observed. The 55/61 minute inputs test classification only. The assigned platform owner needs a separately authorized timed rehearsal with an independent reviewer.
