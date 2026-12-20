# Threat model

## F01 · Generation intake

**20 December 2026 · D1 a7cd8dc.** The project owner confirmed [SEC-01](security-requirements.md) for site identity. The following STRIDE assessment covers the producer boundary only. See [CTRL-01](security-architecture.md), the [risk assessment](risk-register.md) and [planned checks](security-test-plan.md).

| Threat ID | Flow | STRIDE category | Impact | SEC ID | Control ID | Risk ID | Verification |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TH-01A | F01 | Spoofing and elevation of privilege | If S01 could submit as S02, a false reading could misdirect an investigation. | SEC-01 | CTRL-01 | RISK-01 | ST-01B, ST-01D |
| TH-01B | F01 | Tampering and repudiation | An untraceable correction changes historical energy and scores. An authorized sender can still report a plausible false value. | SEC-01 | CTRL-01 | RISK-01 | ST-01A, ST-01E |
| TH-01C | F01 | Information disclosure | A denial exposes another site's configuration or a log discloses a token. | SEC-01 | CTRL-01 | RISK-01 | ST-01B, ST-01D |
| TH-01D | F01 | Denial of service | An overly broad suspension disrupts unrelated senders. A shared policy outage can interrupt the whole portfolio. | SEC-01 | CTRL-01 | RISK-01 | ST-01C, ST-01E |
