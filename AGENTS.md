# Renewable Energy Intelligence

Use the repository's **delivery-protocol** skill for project work. Begin with
[the protocol](.agents/skills/delivery-protocol/SKILL.md) and
[the constitution](.specify/memory/constitution.md). Use the in-app browser
first if browser interaction is needed.

## Requirements discovery

Read the [draft](specs/001-portfolio-operations/spec.md) and its
[checklist](specs/001-portfolio-operations/checklists/requirements.md).
[Issue 1](https://github.com/vjsequi/renewable-energy-intelligence/issues/1)
tracks shared decisions. Issues 2 through 4 cover solar, wind and the portfolio
outlook. State any discrepancy between GitHub and the selected revision.
Keep later decisions separate when reviewing a fixed snapshot.

For an independent requirements review, use the quality criteria in
[speckit-checklist](.agents/skills/speckit-checklist/SKILL.md) in read-only mode.
Report findings in the chat with requirement IDs, evidence, impact and an example.
Distinguish contradictions from decisions that are still open. Recommend one
question at a time. Leave files, issues, status fields and approvals unchanged.

Follow the eight stages in the delivery protocol. Require explicit human acceptance
at every transition. Review [security evidence](specs/001-portfolio-operations/checklists/security.md)
at each stage. Stage 3 precedes detailed design and stage 6 precedes independent QA.
During a read-only review, report gaps in chat and leave the checklist untouched.
No deployment, paid resources or live credentials are needed for this review.

## Working with a solo maintainer

Agents own the investigation, implementation, review coordination, tests and
evidence. Explain the decision, why it matters, the trade-off and what the
checks established. Bring the owner one concrete recommendation in chat.
Do not ask the owner to rerun checks, sign an agent's work as their own or
repeat a decision in GitHub.

For a decision that needs human approval, name the exact revision, target,
actions, evidence and outstanding risks. Explicit owner approval in chat
covers that scope only. Record the decision, owner role, UTC time and
evidence references without publishing private messages. Recheck changed
inputs and renew approval for a changed proposal. Keep stage transitions,
risk acceptance, access changes, spend and release decisions separate.

For Stage 5 delivery PRs use the [development build procedure](ci/README.md#solo-maintainer-development-builds).
Preserve GitHub protections, independent security assurance and independent QA.

## Working in a fresh checkout

The project skills are under `.agents/skills/`. Spec Kit 1.5.1 uses PowerShell 7
and Python 3. To resolve this feature without writing a local pointer, set
`SPECIFY_FEATURE_DIRECTORY=specs/001-portfolio-operations` and
`SPECIFY_FEATURE_NO_PERSIST=1` for the command. From the repository root, run
`pwsh -NoProfile -File .specify/scripts/powershell/check-prerequisites.ps1 -Json -PathsOnly`.
A document review can read the paths above directly.

Keep this snapshot private. Check third-party skill licenses and attribution
before any public release. Keep personal configuration and credentials out of Git.
