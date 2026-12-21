# Local capacity exercise

**21 December 2026 · [implementation 9c0a586](https://github.com/vjsequi/renewable-energy-intelligence/commit/9c0a58652103130f167acd0f24d66c28fa30cb01) · C23, R7, R45 and R51** · [Full counters](capacity.json) · [Test driver](../tests/load/portfolio.py) · [Validation limits](validation.md)

**All six isolated traces completed.** Across both routes and three workload sizes, 24,258 synthetic submissions were each observed through the dashboard, chat and MCP adapters. The longest observed delay from just before intake to receiving the relevant authorized page was **894.512 ms**. No measured submission exceeded 60 seconds. Each route replays the same scenario, so this total includes repeated scenarios. A synthetic hour is a series of clock steps. These results do not prove sustained production concurrency, end-to-end rendering or real cloud performance.

## Timings

Run `python -m tests.load.portfolio` from the repository root in the locked Python 3.12 environment. The measured run began at 21:20:30 UTC and finished at 21:27:05 UTC on a shared development machine alongside other tests. Latencies below are milliseconds. The three channel columns are nearest-rank p95 per authorized page including the first cold query. Reconnect p95 also includes local queue time. Worst visibility is the maximum over every report and channel, independent of the p95 checks.

| Sites | Viewers | Route | Reports | Largest burst duration | Dashboard | Chat | MCP | Reconnect | Worst visibility |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 10 | direct | 127 | 18.378 | 0.441 | 0.342 | 0.268 | 5.874 | 18.842 |
| 6 | 10 | cache | 127 | 17.961 | 0.653 | 0.445 | 0.59 | 3.481 | 21.368 |
| 500 | 500 | direct | 6001 | 151.437 | 0.627 | 2.583 | 3.108 | 296.663 | 192.649 |
| 500 | 500 | cache | 6001 | 426.448 | 3.211 | 8.879 | 9.257 | 332.788 | 660.196 |
| 500 | 550 | direct | 6001 | 572.071 | 2.383 | 7.316 | 5.662 | 435.95 | 698.407 |
| 500 | 550 | cache | 6001 | 494.87 | 3.721 | 9.801 | 10.342 | 501.25 | 894.512 |

| Viewers | Route | CPU s | Wall s | Projections built | Reads reusing a result | Peak queued reports | Revocation check µs |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | direct | 0.55 | 0.56 | 2956 | 0 | 6 | 32 |
| 10 | cache | 0.72 | 0.72 | 253 | 2703 | 6 | 49 |
| 500 | direct | 28.25 | 28.31 | 123564 | 0 | 500 | 42 |
| 500 | cache | 124.3 | 126.76 | 120009 | 3555 | 500 | 41 |
| 550 | direct | 82.47 | 83.1 | 137774 | 0 | 500 | 76 |
| 550 | cache | 152.59 | 153.64 | 120249 | 17525 | 500 | 60 |

**Interpretation.** At ten viewers the cache reused 2,703 of 2,956 reads. At 500 it reused only 3,555 of 123,564. Most operator scopes were distinct and the cache lifetime equaled the refresh period. Recomputing a small in-memory sum was cheaper here than serializing, checking and copying cached data. A real warehouse could change that trade-off. Keep direct reads for the six-site pilot pending authorized pricing and deployed measurements. Neither route reached a measured service threshold failure on the final trace. There was no search for a breaking point above 550 logical viewers.

## What was measured

- The virtual clock starts at 09:00 UTC on 18 June 2026. Twelve five-minute boundaries include 15-second staggered dashboard checks and chat and MCP probes. The pilot opens with six current readings plus 54 corrections to previously seeded slots. An additional correction arrives in the second period. The scale trial uses a process-local 500-site roster, 500 distinct grant sets, then a further 50 viewers sharing existing scopes.
- The first scale boundary deliberately withholds one site. Manager, affected operator and unaffected operator see 499/500, 9/10 and 10/10 respectively. Backfill yields 500/500, 10/10 and 10/10. Later boundaries deliver all 500. The prior slot remains traceable when superseded. The peak queue drains before the next read. There are no normal transport retries. The separate [recovery drill](recovery.md) includes retries.
- Each submission passes local signed-token verification, a current sender binding, body validation, serialized evidence, staging and deterministic winner selection. Viewer sessions are synthetic. Each read checks the actual authorization, quota, page, audit and revision logic. Reconnect discards the cache, gates all requests together and drains them through 12 worker threads. Ordinary polls run serially against virtual time. No run used 550 simultaneous browser processes.
- The thresholds were 60 seconds for every accepted report, 3 seconds for dashboard and MCP p95 and 10 seconds for chat p95. The test stops on missing observations, unexpected refusals or scope differences. The [JSON](capacity.json) records per-channel page counts, intake and response payload bytes, serialized evidence volume, projection calls and modeled scan allowances. The 4,096 bytes per site per query allowance is a budget proxy. It cannot measure billed bytes. One deliberate revocation denial per run is excluded from successful latencies. Its measured time covers local mutation and denial.
- The [contention checks](../tests/load/test_portfolio.py) refused a fifth distinct rebuild during four active builds and refused work beyond the caller quota before projection. A [separate test](../tests/integration/test_refresh.py) observed one build across 500 identical requests. These bounds apply to one process.

## Failure and retest

The first 500-site direct run stopped at the 120-request rolling limit. The driver read the same incomplete ten-page manager result twice through all three channels before backfill. This generated 30 redundant requests. The two pilot traces had completed. The run was recorded as failed, without a completed visibility distribution for the scale case. Removing the duplicate probe preserved the incomplete and corrected assertions, all 500 sites and the admission limit. A six-trace run alternating channels passed. The final run above polled the dashboard for every viewer with additional chat and MCP probes and simultaneous reconnect submission.

## Outstanding measured evidence

A separate Chromium 156 offline check at 1,280 × 920 advanced the [precomputed day replay](../examples/portfolio-replay.html) through all 288 slider positions. Each input event was timed through two animation frames. The check observed 288 distinct clock labels and six markers throughout, with a p95 of 71.3 ms and a maximum of 169.4 ms. This measures local replay interaction only. The browser and service clocks were separate, so adding those numbers would give a misleading end-to-end delay.

For the separately authorized qualification, agree a cost ceiling and isolation boundary first. Use the complete transport, managed identity, durable evidence, warehouse and optional Firestore. Exercise each path for a wall-clock hour with active dashboards and time receipt, each visible report and the first rendered frame using the same trace. Measure concurrent ingestion under overload, actual retries and backlog, grant propagation, cache read and write counts, billed scans, network, CPU, storage and cost per hour. Record the first failed level and every missed deadline. The [planning estimates](qualification.md) do not authorize a paid run.
