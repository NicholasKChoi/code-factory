# ENG-027 implementer report 1

Status: needs_review
Branch: eng-027-close-source-issue-on-merge, tip 8415a7133f16aa8228a0b47992281f9259d95883
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-027-close-source-issue-on-merge

## Files
- agents/tech-lead.md: template line in `## Summary`; "Issue line" bullet in PR body rules (matching, scan of tickets/, Fixes/Refs rule, tiebreak, update regenerates).
- agents/ticket.md: bullet saying Source carries `GitHub issue #<n>`, also with an RCA path.
- templates/ticket.md: indented comment under Source stating the same form.
- CHANGELOG.md: Unreleased entry.

## Tests
Prompt text only; no unit tests or mutation checks apply. Ran `python3 scripts/ticket-lint.py` on ENG-007 and ENG-028: exit 0. Build/codegen unset. Lint and unit not run (no scripts or bot code changed).

## Greps run
`grep -n -i "PR body"` and `grep -n -i source` over agents, commands, pipelines, templates, references, docs; `grep "Fixes #\|Refs #"`. Only pipelines/debug.md says "Source the RCA path"; it does not contradict the rule (ticket agent adds the issue form). docs/guide.md says only that PR bodies carry the stack list.

## Doc claims
- templates/ticket.md Source comment, agents/ticket.md bullet: "Tech-lead reads only that exact form" -> agents/tech-lead.md Issue line bullet.
- tech-lead rule text mirrors ticket Scope; no ticket ids in what tech-lead writes.

## Unverified assumptions
Ticket's list is unchanged: GitHub close keywords, stacked PR retarget, Refs linking. Nothing added.

## Invariants
Rules agree across agents: ticket, template, tech-lead state the same form. No field or format change, so no migration.

## Out-of-scope findings
None. Caveat: the worktree's tickets/ scan needs `$PROJECT_DIR`, which tech-lead already receives.
