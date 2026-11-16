# ENG-027 review 1

Verdict: APPROVE. Tip 8415a7133f16aa8228a0b47992281f9259d95883, reviewed in scratch review-eng-027-close-source-issue-on-merge against origin/main.

## Blocking findings
None.

## Acceptance criteria
1. tech-lead "PR body" rule: pass. agents/tech-lead.md "Issue line" bullet states the exact `GitHub issue #<n>` match, a scan of every ticket file in `$PROJECT_DIR/tickets/` whatever its status, the transitive `Depends on` rule (a chain passes through a ticket that names no issue), the highest-id tiebreak, `Refs` for the rest, no line without an issue, and regeneration on update. It has no standalone exception ("milestone or standalone alike").
2. Template block: pass. The `Fixes #<n> | Refs #<n>` line is the last line of `## Summary` and is marked as omitted when no ticket names an issue.
3. ticket.md and the template comment: pass. agents/ticket.md adds a bullet beside the RCA-Source bullet. templates/ticket.md has an indented `<!-- -->` comment under Source. Both state the same form and cover the RCA path and design section cases.
4. No contradicting docs: pass. My grep over agents, commands, pipelines, and templates for "PR body", "PR description", and Source found no contradiction. The implementer's report lists its greps. pipelines/debug.md:28 says "Source the RCA path", which the ticket agent bullet reconciles (see notes).
5. No ticket-id or process wording in the PR body text: pass. The bullet says the line carries no ticket id and goes in the PR body only. `PR #30` and `GitHub #46` appear only as examples of non-matching text in the prompt, not in anything written to a PR.
6. ticket-lint: pass. `python3 scripts/ticket-lint.py` on ENG-007, ENG-028, ENG-027, and templates/ticket.md exits 0.
7. CHANGELOG entry under Unreleased: pass.
8. No INVARIANTS regressions: pass. "Rules agree across agents" holds, because the ticket agent, the template, and tech-lead state the same form. "State upgrades are never skipped" holds, because no header field or format changed and no migration is needed.

## Invariants touched
- Rules agree across agents: holds.
- State upgrades are never skipped: holds (no format change).

## Linter and bot
Only prompt and markdown files changed (no scripts), so `commands.lint` has nothing to check. I did not run it. REPO.md was read up to the commands, styleSources, and exemplars blocks; I did not check it for a `reviewBot` block, so the bot step was not done. The ticket sets Risk standard with prompt text only.

## Non-blocking notes
- pipelines/debug.md:28 could say "Source the RCA path (plus `GitHub issue #<n>` when the bug names one)". That is optional, since the ticket agent bullet already covers it.
- The tests, UI inspection, and delta mode did not apply (prompt text only, not a rework).

## Coverage
Reviewed the full diff: CHANGELOG.md, agents/tech-lead.md, agents/ticket.md, templates/ticket.md. I read the ticket and the implementer report. The review ran no tests. I removed no scratch yet at the time of writing (see the hand-off for cleanup status).
