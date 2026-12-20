---
name: software-supply-chain-security
description: "Check dependency provenance and build integrity for approved changes."
---

# Check dependency provenance and build integrity for approved changes.

Follow $delivery-protocol at stage 5. Use the selected revision and approved
scope. For portfolio operations use specs/001-portfolio-operations/security/.
In read-only mode return evidence and gaps in chat without writing files.

Inventory direct and transitive dependencies, versions and sources. Verify
lockfiles, signatures or checksums where applicable. Review dependency advisories,
build permissions, secret handling and artifact provenance. Record scanner
coverage and unresolved findings separately from successful checks.

Record the revision, evidence, uncertainty and responsible reviewer in risk-register.md and security-test-plan.md.
Use sanitized examples. Leave acceptance to the designated human reviewer.
