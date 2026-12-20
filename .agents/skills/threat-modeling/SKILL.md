---
name: threat-modeling
description: "Model portfolio threats and agree on defensive controls."
---

# Model portfolio threats and agree on defensive controls.

Follow $delivery-protocol at stage 3. Use the selected revision and approved
scope. For portfolio operations use specs/001-portfolio-operations/security/.
In read-only mode return evidence and gaps in chat without writing files.

For each approved flow apply STRIDE. Consider identity spoofing, tampering,
repudiation, disclosure, denial of service and elevation of privilege.
Describe the affected decision and consequence. Link each threat to a SEC ID,
control, control owner and verification method. Rate likelihood and impact with
rationale. Assign residual risk to a named owner for explicit disposition.

Record the revision, evidence, uncertainty and responsible reviewer in threat-model.md and risk-register.md.
Use sanitized examples. Leave acceptance to the designated human reviewer.
