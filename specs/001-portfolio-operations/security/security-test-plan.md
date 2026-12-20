# Security test plan

## Generation identity

**D1 a7cd8dc · 20 December 2026 · Planned, unrun.** The project owner confirmed [SEC-01](security-requirements.md). Use isolated synthetic identities and a recording transport for these proposed [CTRL-01](security-architecture.md) checks. Keep sanitized evidence by test and revision. Extend [C05, C06 and C78](../test-plan.md) without changing their expected results.

| Test ID | SEC ID | Control ID | Fixture and role | Action | Expected result | Evidence location |
| --- | --- | --- | --- | --- | --- | --- |
| ST-01A | SEC-01 | CTRL-01 | Six site identities | Each sends 4.2 MW for 10:05, corrects to 3.9 MW with a new submission ID, then retries the original after credential rotation. | Six matching pairs accepted after publication. One winner per site, 23.4 MW total and 1.95 MWh for the interval. Preserve origin and order. | Attempt and winner comparison |
| ST-01B | SEC-01 | CTRL-01 | Six senders, collector, test identity and scheduler | Exercise all 30 wrong-site pairs for originals, retries and corrections. Try generation under each unrelated identity. | Deny all mismatches before publication. No winning change, hidden site information, tokens or payloads in denial details. | Denial and publication counts |
| ST-01C | SEC-01 | CTRL-01 | Six active senders | Suspend S01, reuse its unexpired token after suspension takes effect. Separately interrupt permission verification. | Reject S01 and allow the remaining five. Measure cutoff delay. When verification is unavailable, publish nothing for unverifiable requests and signal service disruption. | Timed receipt and denial log |
| ST-01D | SEC-01 | CTRL-01 | Each sender | Inspect effective permissions and exercise the [denied resource actions](access-control-matrix.md) in isolation. | No cross-site impersonation, direct publication, storage or grant access. No secrets in audit evidence. | Permission review and sanitized denials |
| ST-01E | SEC-01 | CTRL-01 | Incident tabletop | Flag a plausible S01 correction, suspend only that producer and trace in-flight receipts. Review recovery with a replacement principal. | Demonstrate the [incident procedure](security-architecture.md#proposed-incident-procedure), identify affected decisions and retain previous evidence. Record the human resumption decision separately. | Tabletop timeline and review record |
