# Risk and remediation register

[Stage 3 review](review.md) · 20 December 2026 · Baseline 70f8b91 · [Threats](threat-model.md) · [Control definitions](security-architecture.md) · [Planned checks](security-test-plan.md)

**Decision status.** [Accepted for the simulated pilot](decision.md) on 20 December 2026 by the project owner (vjsequi) at reviewed revision `372b8a4`. Assessments are qualitative estimates before safeguards. Critical impact means a decision or its history can be silently reversed across sites. High impact includes unauthorized disclosure, loss of a workflow or unreliable evidence. High likelihood reflects a repeated exposure in ordinary use, medium a plausible error or compromise, low an uncommon failure involving protected evidence. No incident rates or measured risk reduction are assumed.

## Priority and treatment

Treat the three critical integrity risks first. Protect the shared read path and time boundaries next. All ten controls belong to the pilot. Control owners are roles. Name the operators and independent reviewers and resolve conflicts before assigning access or duties. Runtime evidence and retests are due for independent Stage 6 assurance before QA.

| Risk ID | Threat | Initial likelihood and impact with rationale | Treatment | Control owner | Verification |
| --- | --- | --- | --- | --- | --- |
| RISK-02 | TH-02 | Medium / Critical. A shared weather source can mislabel a variable or supply a believable error across decisions. | CTRL-02 · Validate origin and conventions, flag unusual values, isolate disputed inputs and preserve run availability. | Data lead | ST-02A through ST-02D |
| RISK-03 | TH-03 | Medium / High. Multiple roles, paging and shared caches create opportunities for scope mistakes. | CTRL-03 · Verify identity and current site permission at every disclosure. | Access administrator | ST-03A through ST-03C |
| RISK-04 | TH-04 | Medium / Critical. Small parameter changes can reverse multiple answers without obvious errors. | CTRL-04 · Require independent review, effect examples, versioning and reversible activation. | Data lead | ST-04A through ST-04C |
| RISK-05 | TH-05 | Medium / High. Ambiguous requests and third-party text can confuse adapters. | CTRL-05 · Delegate the user, constrain queries and preserve the no-control boundary. | Application lead | ST-05A through ST-05C |
| RISK-06 | TH-06 | High / High. Timers, new evidence and revoked permissions can overlap on every refresh. | CTRL-06 · Fence publication, enforce deadlines and compare with authorized direct results. | Platform owner | ST-06A through ST-06D |
| RISK-07 | TH-07 | Medium / High. Bursts and retries compete for a 60-second allowance with no slack. | CTRL-07 · Isolate ingestion, bound work, measure cost and rehearse replay. | Platform owner | ST-07A through ST-07D |
| RISK-08 | TH-08 | Medium / High. Inherited grants or a leaked key can authorize several resources. | CTRL-08 · Separate environments, remove persistent keys and rotate exceptions. | Platform owner | ST-08A through ST-08C |
| RISK-09 | TH-09 | Low / High. Restricted evidence writers narrow exposure, but loss or excessive retention can undermine accountability. | CTRL-09 · Separate duties, minimize records and enforce deletion on restore. | Evidence custodian | ST-09A through ST-09D |
| RISK-10 | TH-10 | Medium / High. A shared transitive dependency can alter all clients at once. | CTRL-10 · Pin inputs and verify provenance, checks and approval before promotion. | Release maintainer | ST-10A through ST-10D |

## Generation identity

**20 December 2026 · D1 a7cd8dc.** The project owner confirmed [SEC-01 · independent site identities](security-requirements.md). The [Stage 3 decision](decision.md) covers the exposure below.

| Risk ID | Threat or finding | Likelihood and impact | Mitigation | Owner | Due date | Retest evidence |
| --- | --- | --- | --- | --- | --- | --- |
| RISK-01 | [TH-01A through TH-01D](threat-model.md) | Medium likelihood because shared simulator code and policy changes can misassign site scope. Critical impact because a valid-looking correction can change the investigation, energy history and scores. | [CTRL-01](security-architecture.md) isolates senders and verifies the active site binding. Keep original receipts and audit decisions. | Platform owner | Verify before Stage 6 sign-off | [ST-01A through ST-01E](security-test-plan.md) planned, unrun |

| Risk ID | Residual exposure | Accountable owner | Decision and rationale | Revision | Date | Review by |
| --- | --- | --- | --- | --- | --- | --- |
| RISK-01 | A compromised sender can still submit credible false data for its own site. Common software or authorization outages can affect multiple sites. Revocation timing is unmeasured. | Project owner (vjsequi) | [Accepted for simulated pilot](decision.md). Isolated simulated producers limit direct consequences. Retain evidence and verify shared failures. | `372b8a4` | 20 December 2026 | By Stage 6 and on changes to producer scope |

## Remaining exposure

**Disposition.** The [same owner, revision, rationale, date and review deadline](decision.md) apply to each entry below. These conditions also trigger earlier review. A missing test, failed criterion or unapproved data use blocks the affected activity. It cannot be treated as an accepted limitation.

| Risk ID | What can still go wrong | Condition for reconsideration or suspension | Owner decision |
| --- | --- | --- | --- |
| RISK-02 | An approved source can provide plausible but false measurements. | Reopen on a confirmed discrepancy or new supplier. Suspend disputed evidence and identify downstream decisions. | [Accepted for simulated pilot](decision.md) |
| RISK-03 | A user may retain information they saw legitimately before revocation. | Any new disclosure outside active scope blocks use of the affected path. Review any new export feature. | [Accepted for simulated pilot](decision.md) |
| RISK-04 | Two reviewers could still approve the wrong assumption. | Reopen the requirement when expected operator outcomes change. Preserve prior evidence. | [Accepted for simulated pilot](decision.md) |
| RISK-05 | Correctly scoped chat text can still misstate a result. | Disable misleading answers and fall back to verified structured evidence. Reassess new tools or processors. | [Accepted for simulated pilot](decision.md) |
| RISK-06 | Late independent delivery can force a delay even with a healthy cache. | Reopen ADR-0004 if order or absence cannot be proven under normal conditions. Retain every deadline miss. | [Accepted for simulated pilot](decision.md) |
| RISK-07 | A regional outage may exceed one hour. Budget alerts can arrive after spend. | No paid trial without a separate price and limit decision. Reassess sustained scale or failed recovery. | [Accepted for simulated pilot](decision.md) |
| RISK-08 | A privileged administrator or managed identity outage could affect multiple services. | Reassess privilege changes, new data classes or contractual key requirements. | [Accepted for simulated pilot](decision.md) |
| RISK-09 | Shorter source retention can limit future reproduction. Restricted identifiers may still be linkable. | Reopen R33 and R47 on a rights conflict. Stop use of unapproved sources or processing. | [Accepted for simulated pilot](decision.md) |
| RISK-10 | A verified, previously trusted dependency may later be found unsafe. | Quarantine affected releases on material advisory or provenance loss. Rebuild and recheck before reuse. | [Accepted for simulated pilot](decision.md) |

## Owner record

The [owner decision](decision.md) records acceptance of RISK-01 through RISK-10. Preserve each prior decision. Record superseding decisions by risk ID with the reviewed revision, accountable person, rationale, conditions, date and next review.

For findings retain the affected revision, expected and actual behavior, severity, owner, due date, original evidence, containment, fix revision and independent retest. Use the [assurance record](security-assurance-report.md) for results. [Initial Stage 5 checks at 7d97d1a](stage-5.md) and [Terraform and recovery checks at 0466d3f](stage-5.md#terraform-and-replay) record local evidence and failures. Review with the project owner (vjsequi). RISK-10 remains subject to [build and dependency verification](../../../ops/compatibility.md). Missing scan and provenance evidence blocks promotion. Independent assurance, named reviewer assignment and retests remain open. No new risk acceptance is inferred.

[Monitor evidence at b11ddbc](stage-5.md#receipt-monitor-and-site-coverage) records retry deadline drift and a confirmed attempt hidden by a timeout. RISK-01, RISK-03, RISK-06 and RISK-09 still require verification of registration, suspension timing, delivery proof, isolation and protected evidence. RISK-10 retains its existing treatment. Owner review by vjsequi and independent retests remain open.

[Solar refresh at 2af36e5](stage-5.md#solar-refresh-and-replay) records session expiry, response isolation, incomplete rendering and the grace boundary. The portable example is restricted to synthetic S01 data already included in the repository. Review any extension to user exports under RISK-03. Recheck delegated access, distributed timing and capacity under RISK-05, RISK-06 and RISK-07. RISK-10 still requires independent build verification. Owner review by vjsequi and independent retests remain open.

[Multi-site solar checks](stage-5.md#multi-site-solar-development) exercise permission loss, delegated reads, partial publication, retained evidence, reviewed changes and rollback. Recheck RISK-03 through RISK-07 and RISK-09 in the intended environment. RISK-10 requires independent candidate and scan evidence. The private manager file contains only simulated data for its selected scope. Owner review by vjsequi and independent retests remain open. No risk decision changes here.

[Site map 92ebd97](https://github.com/vjsequi/renewable-energy-intelligence/commit/92ebd97b1cb88583f8558151dc1433f60e84aa52) · RISK-03 and RISK-10. The isolated HTML contains coordinates only for registered sites present in both the supplied scope and the overview. The locator and regional illustration are original inline SVGs. No map provider, telemetry, token or new package is involved. The locked inventory remains unchanged. The downloadable snapshot stays private and retains the export limitation above. Review by vjsequi and independent retest remain open. See the [developer checks](security-test-plan.md).

[Adaptive site map 5964028](https://github.com/vjsequi/renewable-energy-intelligence/commit/5964028e4aedcf66d4a1860cf751ca12610cdc23) · RISK-03 and RISK-10. [Developer checks](security-test-plan.md) cover offline fitting, names, site scope and overlapping markers. Site markers require a registered location in the authorized overview. The curated town list provides approximate landmarks for synthetic sites. The national outline uses simplified public-domain Natural Earth Admin 1 v4.1.0 data from the local QGIS world map. No geocoding service or new runtime dependency was introduced. The lock and installed inventory checks passed with the previous inventory unchanged. Live advisory, release provenance and independent review remain outstanding. The private download retains its original scope. Owner review by vjsequi and independent retest remain open.

[Wind planning e56de20](https://github.com/vjsequi/renewable-energy-intelligence/commit/e56de200a1bd3d4ab67e91632ebede91a099364c) · RISK-02, RISK-03, RISK-05 and RISK-10. [Local checks and limits](stage-5.md#wind-maintenance-comparisons) cover forecast provenance, disputed values, isolated comparison references, delegated access and command denial. The offline exercise uses in-memory evidence and two fixed revisions. No provider, package, live grant or operational permission was added. The 119-entry inventory matched the previous check. Independent advisory, scan, build provenance and release checks remain outstanding. Review by vjsequi and independent retest remain open. No change to residual risk acceptance.

[National simulation 4c86150](https://github.com/vjsequi/renewable-energy-intelligence/commit/4c861504cb3bda5e4d42e5e7af4b8b821df4486f) · RISK-02, RISK-03 and RISK-10. New synthetic station IDs isolate the scenario from the original provider registry. Live coverage and rights remain unverified. Mixed scopes initially allowed a second investigation to appear in a one-site export. The corrected [scoped reads and regressions](stage-5.md#national-portfolio-and-shared-technology-selector) retain existing static export limitations. The offline lock export matched all 119 previously pinned versions including conditional dependencies. The Linux environment had 118 compatible installed packages. The conditional tzdata dependency does not apply on this platform. No new dependency, lock change, remote asset or provider access. Advisory scanning, signed provenance, review by vjsequi and independent retest remain pending. Existing risk decisions are unchanged.

[Site replay 664dc7a](https://github.com/vjsequi/renewable-energy-intelligence/commit/664dc7af1172e249d3721c866beb70efc61b33e6) · RISK-01, RISK-02, RISK-08 and RISK-10. The [local lab](stage-5.md#hourly-weather-replay-and-six-https-senders) uses ephemeral credentials, an independent sender process per site and loopback TLS on a shared host. The test issuer and shared OS user cannot prove production isolation. The weather input digest supports repeatability only. Live source trust, remote workload identity, package advisories, signed provenance and independent assurance remain open. No new dependency or change to residual risk acceptance. Project owner vjsequi reviews this increment.

[Day replay 69b433d](https://github.com/vjsequi/renewable-energy-intelligence/commit/69b433d49195409d1d86764155ae4beaf8e157c1) · RISK-01, RISK-02, RISK-03 and RISK-10. The [local day exercise](stage-5.md#six-site-day-replay) keeps the HTTPS senders and simulation on a shared machine. The loopback dashboard assumes a trusted local user. While the endpoint rechecks permissions on each read, a downloaded export keeps its original scope. The station channel uses separate synthetic readings with shared scenario assumptions. The lock and installed inventory were unchanged. Remote isolation, provider trust, live package advisories, signed provenance and independent review remain open. Project owner vjsequi reviews this increment. Existing risk decisions are unchanged.
