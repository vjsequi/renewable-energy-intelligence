# Renewable Energy Intelligence Constitution

## Core principles

### Decisions come first

The project supports operating decisions for a fictional renewable energy portfolio.
For each decision, define the intended user, the action they can take and a verifiable
example. Resolve important uncertainties one question at a time.

### Keep sources and time visible

Use independently sourced public weather data and simulated generation. Distinguish observed
weather, forecasts and simulated plant output. Define units, time periods and freshness for
each metric. A forecast available later cannot be used to judge an earlier decision.

### Agree on what success means

Record requirements and examples before choosing services. Approve high-level design and then
security architecture and threat modelling before low-level design. Approve the detailed contracts and test plan before
implementation. Test during development and repeat the agreed checks independently.

### Protect the work

Keep data sources, attribution and usage restrictions reviewable. Keep credentials, local
configuration, private conversations and unapproved source material out of the project.
A change in visibility requires separate authorization and a review of the whole history.

### Protect people, assets and operational decisions

Analytics must have no authority to control plant equipment. Separate environments,
restrict human and service access by site and role, and keep secrets outside source
control. Verify weather and forecast provenance, label simulations, detect unauthorized
changes to generation records and audit sensitive actions without logging secrets.
Define privacy, retention, recovery and incident responsibilities before implementation.

Trace each security requirement through a threat, control, owner, test and result.
At stage 3 agree on mitigations and obtain explicit owner acceptance of remaining
design risks. At stage 6 require independent evidence against the approved criteria
before QA. Record findings, remediation and retests. Unmet criteria block progression.
Only the accountable human owner can accept residual risk for a specified revision.

## Scope and governance

Google Cloud Platform is the target environment. Specific services remain open until design.
Follow the eight stages in the delivery protocol. Obtain explicit human acceptance
before each transition. Approval of this process does not approve any project stage. Record the decision, reviewer,
revision and evidence when advancing. Human approval is required before merging or releasing.

When findings change the meaning of a requirement, amend the requirement first and review the
affected stages again. Preserve superseded decisions. Review changes to these principles separately.

**Version** 2.0.0 · **Originally adopted** 2026-12-18
