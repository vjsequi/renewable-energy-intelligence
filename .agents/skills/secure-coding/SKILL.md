---
name: secure-coding
description: "Implement approved controls and isolated regression tests."
---

# Implement approved controls and isolated regression tests.

Follow $delivery-protocol at stage 5. Use the selected revision and approved
scope. For portfolio operations use specs/001-portfolio-operations/security/.
In read-only mode return evidence and gaps in chat without writing files.

Start with a failing test for the approved outcome. Validate inputs, units,
timestamps and provenance. Enforce site authorization on each data path, fail
closed on missing identity and redact logs. Check allowed and denied fixtures,
error handling and audit records. Preserve evidence of the original failure.

Record the revision, evidence, uncertainty and responsible reviewer in security-test-plan.md.
Use sanitized examples. Leave acceptance to the designated human reviewer.
