# Threat model

[Stage 3 review](review.md) · 20 December 2026 · [Flows and controls](security-architecture.md#trust-boundaries) · [Risk owners and rationale](risk-register.md) · [Tests](security-test-plan.md)

**Scope.** Baseline 70f8b91 includes the approved H3 architecture, the D1 review copy and the site identity decision. Model external providers, valid users outside scope, compromised workloads, administrative mistakes, delayed messages and untrusted releases. These are potential events in a fictional portfolio and have no observed incident count. The project owner [approved this threat model](decision.md) for the simulated pilot.

## Effects on operator decisions

| Threat ID | Flow | Primary STRIDE concerns | Consequence | SEC ID | Control ID | Risk ID | Verification |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TH-02 | F02 | Spoofing, tampering | A false 640 W/m² instead of 800 makes 5.44 MW appear on target. A substituted gust can also create a false candidate. | SEC-02 | CTRL-02 | RISK-02 | ST-02A, ST-02B, ST-02C, ST-02D |
| TH-03 | F03 | Disclosure, elevation | An operator inherits the manager's 47.5 MW total instead of their authorized 13 MW, even if names are hidden. | SEC-03 | CTRL-03 | RISK-03 | ST-03A, ST-03B, ST-03C |
| TH-04 | F04 | Tampering, repudiation | Changing the factor from 0.85 to 0.80 makes a 20% shortfall 15% and suppresses an opening. | SEC-04 | CTRL-04 | RISK-04 | ST-04A, ST-04B, ST-04C |
| TH-05 | F05 | Elevation, disclosure | An adapter returns another site's evidence or presents a simulation as an authorization. | SEC-05 | CTRL-05 | RISK-05 | ST-05A, ST-05B, ST-05C |
| TH-06 | F06 | Tampering, denial | An older cache entry restores a recovery credit after weather expiry or labels delayed generation missing. | SEC-06 | CTRL-06 | RISK-06 | ST-06A, ST-06B, ST-06C, ST-06D |
| TH-07 | F07 | Denial of service | Mass reconnection starves ingestion. Incomplete replay duplicates generation or loses a correction. | SEC-07 | CTRL-07 | RISK-07 | ST-07A, ST-07B, ST-07C, ST-07D |
| TH-08 | F08 | Spoofing, elevation | A test workload gains pilot credentials, giving synthetic inputs the appearance of pilot evidence. | SEC-08 | CTRL-08 | RISK-08 | ST-08A, ST-08B, ST-08C |
| TH-09 | F09 | Repudiation, disclosure | Lost evidence makes the 16:00 estimate unverifiable. Recovery reintroduces expired data. | SEC-09 | CTRL-09 | RISK-09 | ST-09A, ST-09B, ST-09C, ST-09D |
| TH-10 | F10 | Tampering, elevation | A substituted dependency changes shared metrics across every client. | SEC-10 | CTRL-10 | RISK-10 | ST-10A, ST-10B, ST-10C, ST-10D |

## STRIDE review by boundary

Each cell describes a scenario to check. The corresponding threat row identifies the principal harm and links the control, risk rationale and planned evidence. F01 is expanded below.

| Flow | Spoofing | Tampering | Repudiation | Disclosure | Denial of service | Elevation of privilege |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | False sender | Changed correction | Missing origin | Token in log | Broad suspension | Acting for another site |
| F02 | False provider | Changed units or timestamps | Lost acquisition record | Provider key in diagnostics | No current samples | Collector submits power |
| F03 | Expired session | Changed site selector | Unrecorded grant | Hidden counts exposed | Grant lookup unavailable | Administrator gains data access |
| F04 | False reviewer | Altered threshold | Missing change history | Exposed private schedule | Bad release interrupts assessments | Author self-approves |
| F05 | Missing delegated user | Untrusted text changes request | Missing tool decision | Foreign evidence returned | Unbounded query | Adapter attempts writes |
| F06 | Unverified publisher | Mixed page versions | Lost input manifest | Reused foreign result | Missed deadline | Builder edits policy |
| F07 | Unregistered replay | Duplicate receipt | Missing recovery approval | Overbroad restore scope | Exhausted quota | Recovery worker promotes results |
| F08 | Stolen workload identity | Altered bindings | Missing rotation audit | Secret in output | Key service unavailable | Test identity reaches pilot |
| F09 | False audit writer | Deleted evidence | Missing actor | Personal data in logs | Writer unavailable | Expiry worker changes policy |
| F10 | False builder | Replaced package | Missing provenance | Build logs expose secrets | Verification unavailable | Build worker releases code |

## F01 · Generation intake

**20 December 2026 · D1 a7cd8dc.** The project owner confirmed [SEC-01](security-requirements.md) for site identity. The following STRIDE assessment covers the producer boundary only. See [CTRL-01](security-architecture.md), the [risk assessment](risk-register.md) and [planned checks](security-test-plan.md).

| Threat ID | Flow | STRIDE category | Impact | SEC ID | Control ID | Risk ID | Verification |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TH-01A | F01 | Spoofing and elevation of privilege | If S01 could submit as S02, a false reading could misdirect an investigation. | SEC-01 | CTRL-01 | RISK-01 | ST-01B, ST-01D |
| TH-01B | F01 | Tampering and repudiation | An untraceable correction changes historical energy and scores. An authorized sender can still report a plausible false value. | SEC-01 | CTRL-01 | RISK-01 | ST-01A, ST-01E |
| TH-01C | F01 | Information disclosure | A denial exposes another site's configuration or a log discloses a token. | SEC-01 | CTRL-01 | RISK-01 | ST-01B, ST-01D |
| TH-01D | F01 | Denial of service | An overly broad suspension disrupts unrelated senders. A shared policy outage can interrupt the whole portfolio. | SEC-01 | CTRL-01 | RISK-01 | ST-01C, ST-01E |

## Limits

Identity checks cannot certify the physical accuracy of a plausible value. A single trusted weather provider and a shared software release remain common dependencies. Account for those limits in the [remaining exposure](risk-register.md#remaining-exposure). An operational plant connection, personal dataset, new external processor or material change to shared access requires a fresh review.
