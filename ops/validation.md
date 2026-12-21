# Pilot validation record

**Stage 5 in progress · 21 December 2026 · [implementation 9c0a58652103130f167acd0f24d66c28fa30cb01](https://github.com/vjsequi/renewable-energy-intelligence/commit/9c0a58652103130f167acd0f24d66c28fa30cb01)**

Codex ran these developer checks on `codex/001-portfolio-lld` following [52735b3](https://github.com/vjsequi/renewable-energy-intelligence/commit/52735b37c0f2664c18dd86f28244e0b18a15d8e6). The owner is vjsequi. The work spans [shared controls](https://github.com/vjsequi/renewable-energy-intelligence/issues/1), [solar](https://github.com/vjsequi/renewable-energy-intelligence/issues/2), [wind](https://github.com/vjsequi/renewable-energy-intelligence/issues/3) and [outlook](https://github.com/vjsequi/renewable-energy-intelligence/issues/4). All inputs were synthetic or came from the locked repository. No deployed revision exists.

**Decision pending.** The simulated checks support further review. T045 remains blocked on independent evidence for a release candidate. T039 has the handoff index below and awaits that candidate evidence. No live performance, supplier, monthly cost, recovery or availability target has been certified. No independent review, new risk acceptance, stage change or release has taken place.

## Follow-up security evidence

The [7b20d84 evidence packet](evidence/7b20d84/README.md) adds actual developer scans, a fresh build and a detached integrity check. It retains all six failed Terraform policies, the source warnings and the GitHub review gaps. This follow-up covers the same executable code and locks with a new archive digest. Earlier results below describe their original revision. Independent disposition, build authentication and human acceptance remain pending.

## Reproduce the local checks

Use the [offline environment](compatibility.md), a fresh working directory for each generated fixture, the [mock Terraform setup](../terraform/README.md) and the committed HTML examples. The optional accessibility smoke check requires a separate environment with Playwright and local Chromium. The load test runs in its own process because the synthetic roster temporarily replaces the in-memory site configuration.

```bash
pytest -q
node --test tests/dashboard/*.mjs
ruff check .
ruff format --check analytics clients collectors ops simulator services tests
python -m tests.load.portfolio
python tests/browser/qualify.py
terraform -chdir=terraform fmt -check -recursive
terraform -chdir=terraform validate
terraform -chdir=terraform test
(cd terraform && tflint)
```

| Evidence | Observed result and limits |
| --- | --- |
| Python 3.12.14, uv 0.13.9 | 271 tests passed in 282.45 seconds from 21:23:24 UTC. The earlier run before launcher qualification passed 270 in 290.98 seconds. Pytest socket access disabled. The dbt subprocess used local DuckDB and disabled usage reporting. |
| Node 24.22.3, Chromium 156.0.8078.79 | 26 dashboard tests passed. Offline keyboard checks passed at 1,280 px and 390 px with forced colors on the narrower viewport. Hour selection moved focus and updated the live text. The wind marker displayed La Muela on focus, Escape dismissed it and Enter opened details. No network request or page error was observed. Manual assistive technology review remains open. |
| C19–C22, C76–C80, C83 | A manager saw 47.5 MW on six sites. A separate operator saw 13 MW on two sites. A grant change during disclosure denied the old request and page. With identical facts a fresh read showed 6 MW for S01 only. All three channels and both routes were exercised. An unavailable grant service or failed audit prevented disclosure. |
| C23 and R51 | [Capacity measurements](capacity.md) include all six completed local traces, first failure and rerun. [Recovery](recovery.md) records the deliberately incomplete archive, correction, grant change and simulated late review. |
| C25–26 and C75 | [Qualification](qualification.md) covers both Madrid clock changes, missed checks, thresholds, shorter expiry and restored evidence. Effective cloud permissions, deletion, regional billing and actual weather coverage remain open. |
| Build and release | [Measured inputs, findings and retests](release.md). Ruff 0.17.8 standard lint and the 116-file project formatting check passed. A whole-tree formatting check also selected four bundled skill documents and the Spec Kit Markdown helper. Those five pre-existing differences remain untouched. The extra security rules retained eight findings for review. Terraform 1.17.3 validation, eight mock plans and TFLint 0.66.0 passed. |

### Failure history

The prior [Stage 5 record](../specs/001-portfolio-operations/security/stage-5.md) retains earlier failures. This increment started with a failing inventory check, three missing load-harness checks, a missing decoder guard, thirteen unavailable calendar and alert checks and a missing offline launcher. The targeted checks passed after the changes. The first 500-site load run exhausted the manager's quota. The [trace correction](capacity.md) removed duplicate measurements and kept the quota. A separate run deliberately exceeded quota and denied work. The release scanner findings and unverified evidence remain visible in the [release record](release.md).

## Security case index

This index maps all 37 [security test definitions](../specs/001-portfolio-operations/security/security-test-plan.md) to developer evidence. Each row inherits the implementation revision above and links to the corresponding control and risk by number. An exercise can cover only part of a case. Every row still needs independent assessment. The [risk register](../specs/001-portfolio-operations/security/risk-register.md) assigns responsibility.

| Case | Local evidence | Outstanding verification |
| --- | --- | --- |
| ST-01A | [Intake](../tests/contract/test_intake.py) and [ordering](../tests/contract/test_schema_evolution.py) exercise retries after correction. | Real sender identity lifecycle |
| ST-01B | [Six senders and 30 wrong pairs](../tests/contract/test_intake.py) | Effective collector, scheduler and environment permissions |
| ST-01C | [Suspension and verification outage](../tests/contract/test_intake.py) | Revocation lag for issued credentials |
| ST-01D | [Sender permission simulation](../tests/contract/test_controls.py) | Inherited IAM, private storage and route isolation |
| ST-01E | [Disputed S01 receipt and containment](recovery.md) | Human tabletop, notification and resumption decision |
| ST-02A | [Original observations, changes and flags](../tests/integration/test_metrics.py) | Supplier-specific false alarm review |
| ST-02B | [Identity, conventions and incomplete forecasts](../tests/contract/test_source_inputs.py) | Live origin, terms and variable definitions |
| ST-02C | [Age and timer boundaries](../tests/integration/test_refresh.py), [forecast parts](../tests/integration/test_source_parts.py) | Managed timer delivery and real outages |
| ST-02D | [Disputed frozen input and scores](../tests/integration/test_outlook.py) | Owner review of incident handling |
| ST-03A | [47.5 MW manager and 13 MW operator](../tests/integration/test_clients.py) | Real identities and MFA |
| ST-03B | [Separate grant administration](../tests/contract/test_evidence.py) and [page scope](../tests/contract/test_scoped_reads.py) | Effective role separation |
| ST-03C | [Revocation during disclosure, expiry and outage](../tests/integration/test_clients.py) | Distributed revocation latency |
| ST-04A | [Versioned solar factor and rollback](../tests/integration/test_control_release.py) | Independent release review |
| ST-04B | [Invalid settings](../tests/contract/test_controls.py) and [overlap](../tests/unit/test_station_assignments.py) | Real publisher write isolation |
| ST-04C | [Atomic settings and audit failure](../tests/contract/test_settings.py) | Deployed rollback rehearsal |
| ST-05A | [All six delegated reads](../tests/contract/test_outlook.py) and [ambiguous intent](../tests/contract/test_reader_safety.py) | Live client delegation |
| ST-05B | [Unsupported writes and wrong scope](../tests/contract/test_scoped_reads.py) | Host and tool isolation |
| ST-05C | [Evidence loss](../tests/contract/test_evidence.py) and [expired grants](../tests/integration/test_clients.py) | Managed writer outage |
| ST-06A | [Weather expiry, retries and reruns](../tests/integration/test_refresh.py) | Cross-worker timers |
| ST-06B | [Older publication](../tests/integration/test_summary.py) and [revoked pages](../tests/integration/test_clients.py) | Distributed publication ordering |
| ST-06C | [Missing and corrupt pages](../tests/contract/test_scoped_reads.py) | Managed store interruption |
| ST-06D | [Pending reports, silence and ambiguity](../tests/integration/test_overview.py) | Real queue lag and reconciliation |
| ST-07A | [Direct and cached traces](capacity.md) and [alerts](qualification.md) | Sustained concurrency, active render, billed usage |
| ST-07B | [Admission limits](../tests/load/test_portfolio.py) and [query bounds](../tests/contract/test_scoped_reads.py) | Enforced warehouse ceilings and HTTP retry behavior |
| ST-07C | [Reconnect sharing](../tests/integration/test_refresh.py) and [archive failure](recovery.md) | Distributed fallback and intake isolation |
| ST-07D | [Repeated hour, old grant and late review](../tests/integration/test_recovery.py) | Timed end-to-end restoration including human review |
| ST-08A | [Version cutover and TLS gate](../tests/contract/test_controls.py) | Actual encryption and key access evidence |
| ST-08B | [Workload boundaries](../tests/contract/test_workloads.py) | Effective IAM and egress policy |
| ST-08C | [Revocation and issuer outage](../tests/contract/test_controls.py) | Independent service continuity |
| ST-09A | [Correction references and integrity holds](../tests/contract/test_evidence.py) | Production evidence completeness and minimization |
| ST-09B | [Separated journal roles](../tests/contract/test_controls.py) | Tamper protection in actual storage |
| ST-09C | [Writer failure during a read](../tests/integration/test_clients.py) | Operational evidence outage process |
| ST-09D | [Expiry and isolated backup restore](../tests/integration/test_retention.py) | Physical expiry and prevention of re-exposure in every store |
| ST-10A | [Lock inventory and source digest](release.md) | Authenticated build, SBOM, scans and provenance |
| ST-10B | [Changed digest and self-review](../tests/contract/test_provenance.py) | Actual builder and release permissions |
| ST-10C | [Missing reports and mismatched inventory](../tests/contract/test_provenance.py) | Independent evidence verification service |
| ST-10D | [Advisory, compromise and review clock](../tests/integration/test_recovery.py) | Real advisory process and independent replacement retest |

## Separate review records

### Stage 6 security assurance

Use the [independent assurance report](../specs/001-portfolio-operations/security/security-assurance-report.md) after Stage 5 acceptance. A reviewer independent of the implementer must verify the exact candidate, record each outcome, retain failures, document fixes and rerun affected cases. Identify risk owners and obtain explicit residual decisions and human approval before QA. Reviewer, evidence and decision are pending.

### Stage 7 independent QA

Use a fresh record against the [business test plan](../specs/001-portfolio-operations/test-plan.md) and [traceability](../specs/001-portfolio-operations/traceability.md). Recreate the six-site baseline independently, then check replay order, coverage, Madrid periods, warning history, wind comparisons, forecast issue times, disputed inputs and direct versus cached results in dashboard, chat and MCP. Record revision, operator scopes, UTC inputs, independent expected results, observed differences, duration, retests and approval. No QA outcome has been entered.

### Stage 8 operator validation

Use a separate owner record for each [business outcome](../specs/001-portfolio-operations/spec.md). Have the solar operator choose an investigation and explain recovery, the wind planner compare windows and recognize missing safety inputs, and the portfolio manager compare frozen and latest estimates and explain the historical score. Record the decision actually made, evidence visible, usability, uncertainties, operational and business risks, owner and decision date. The owner has yet to validate those decisions. Release requires its own authorization.
