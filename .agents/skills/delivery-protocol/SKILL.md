---
name: delivery-protocol
description: Guide the Renewable Energy Intelligence project through requirements, architecture, detailed design, testing and validation. Use when discussing the portfolio, reviewing a delivery decision, or investigating a discrepancy between a metric and its approved meaning.
---

# Renewable energy delivery

Read the local constitution and the relevant specification. Use the linked GitHub issue to
recover the last reviewed decision. Start with the portfolio issue if the scope spans solar
performance, wind maintenance and tomorrow's expected energy. Use the in-app browser first
when browser interaction is needed.

## Decide where to resume

Identify the earliest unresolved decision for the user's change. Separate confirmed facts,
examples under review and open questions. A checked task, generated file or board movement
does not constitute human approval. Reuse valid decisions and state any inconsistency instead
of resolving it by assumption.

At each review identify the artifact, revision, decision, evidence, risks and reviewer.
Pause for explicit acceptance before advancing. No skill grants authority to publish, spend
money, alter access, merge or deploy.

## Work at one stage at a time

1. **Requirements.** Use $speckit-specify or $speckit-clarify. Ask one concrete question at
   a time. Recommend an answer with its effect on one operator's decision. Keep public weather,
   forecasts and simulated site output distinguishable. Check units, time boundaries, missing
   data and revisions. Use $speckit-checklist to find gaps before asking for approval.
2. **High-level design.** After approval, compare alternatives with $google-cloud-solution-architecture
   and $c4-architecture. Use $architecture-decision-records for decisions with material consequences.
   Evaluate expected latency, cost, reliability, access and recovery. Review the design before
   generating detailed contracts.
3. **Low-level design and test plan.** Use $speckit-plan, $qa-test-planner and $speckit-tasks.
   Link each outcome to event fields, metric definitions, failure behavior and independently
   derived test examples. Use $speckit-analyze and compare the architecture and test plan manually.
4. **Implementation and tests.** Only work on approved tasks on a branch. Use $speckit-implement
   with $test-driven-development. Preserve unrelated edits and run checks on isolated examples.
5. **Independent QA.** Use $data-quality-frameworks and $verification-before-completion. Verify
   completeness, replay, forecast issue times, site permissions and consistency across interfaces.
   Retain failed checks as well as passes with their inputs and revision.
6. **Business validation.** Demonstrate the original decision to its user. Record observed results,
   limitations and approval. Hand the draft change to the human reviewer. Keep release separate.

## When evidence contradicts expectations

Return to the affected requirement first. Preserve the counterexample and current revision.
If the intended outcome changes, secure renewed approval and revisit dependent design and checks.
For an unchanged outcome, use $systematic-debugging and correct the faulty layer. Flag faulty
tests for independent review. Never change acceptance criteria just to obtain a passing result.
