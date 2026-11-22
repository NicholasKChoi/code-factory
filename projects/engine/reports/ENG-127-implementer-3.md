# ENG-127 implementer report 3

Ticket ENG-127, branch eng-127-rule-exceptions-designed-out-or-scripted, tip f4d83629c3870224d34f13957ae2d18d7a050889
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-127-rule-exceptions-designed-out-or-scripted

## Files
- agents/ticket.md: new Write bullet (design out / script / list every statement; no unhonorable waiver) after the "text no test can run" bullet; Lint range now "items 1 to 15 and 17 (item 16 is high only)".
- agents/spec-gate.md: new item 17, all-risk, rule exceptions.
- commands/manage.md: Batch gate step 2 simplify brief forbids deleting or merging rule, exception, or pointer sentences in agents/, commands/, pipelines/, references/.
- CHANGELOG.md: Unreleased entry.

## Tests
No code change. Lint (bash -n, py_compile; shellcheck not run separately) ok. Unit: 114 tests OK (37 skipped, discord.py absent). Build/codegen: not set. No acceptance spec; no mutation checks (prose only).

## Prose-only scenarios
- Write: base had only the generic doc-grep bullet and the "logic in text no test can run" bullet (ticket.md); no instruction to remove the exception need. New bullet says to do so first.
- Simplify: base brief said only "never undoing a style-source or LESSONS rule" (manage.md, base origin/main 1e658cd), so deleting a second copy as a restatement was allowed; the changed brief forbids it.

## Doc claims
- spec-gate item 17 and ticket Write bullet: prose rules, no code claims. ticket.md Lint "item 16 is `high` only" matches spec-gate.md item 16 heading.
- Doc check: grep of agents/ commands/ pipelines/ references/ docs/ templates/ scripts/ found no other statement of which spec-gate items run (other hits cite item 16 by name only, still true). docs/guide.md lists no item ranges.

## Invariants
Rules agree across agents: ticket Write, spec-gate 17, and the manage.md brief state the same rule.

Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
