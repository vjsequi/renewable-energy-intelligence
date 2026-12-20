---
name: security-assurance
description: "Independently verify security controls before QA."
---

# Independently verify security controls before QA.

Follow $delivery-protocol at stage 6. Use the selected revision and approved
scope. For portfolio operations use specs/001-portfolio-operations/security/.
In read-only mode return evidence and gaps in chat without writing files.

Use a reviewer independent of the change. Compare approved criteria with actual
results for the same revision using isolated fixtures. Check static analysis,
dependency analysis, secret and infrastructure scans, configuration, site and
role restrictions, logging, response and recovery. Retain failures, skipped
checks and retests. Require justified exclusions and named owner decisions.
Block progression for unmet criteria, missing evidence or unaccepted risk.

Record the revision, evidence, uncertainty and responsible reviewer in security-assurance-report.md.
Use sanitized examples. Leave acceptance to the designated human reviewer.
