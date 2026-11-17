# ENG-068 implementer report 1

- Branch eng-068-spec-gate-untested-hotspot-bar, tip d52915fd19a21dc8b035f000dc52bad913a4a566, base 43376d65869e21fda2a36a67cd28bc7f9a5b5a3e (origin/main, ENG-067 merged; ticket.md re-read there, Explore first untouched).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-068-spec-gate-untested-hotspot-bar

## Files
- agents/spec-gate.md: new Check item 16 (high risk only).
- agents/ticket.md: Write by-eye-logic bullet extended.
- CHANGELOG.md: Unreleased entry.

## Base prose (at 43376d6)
- spec-gate Check: last item 15 "Unverified assumptions"; no hotspot item.
- ticket.md Write bullet ended: "Do not dictate a test's setup or starting state: making the test able to fail is the implementer's job (common.md, Tests)."

## Changed prose
spec-gate item 16: "**Untested hotspots (`high` risk only).** List every entry tech-lead would write under Review focus for the change, by the definition in `${CLAUDE_PLUGIN_ROOT}/agents/tech-lead.md` "Merge risk and review focus" ... A criterion met only by a reviewer reading the change ("review confirms by reading X") is a gap. When the logic lives in text no test can run ..., the proposed fix is to move the decision into code the text calls, with the test on that code. Offer no waiver ... A `standard` or `low` ticket is not held to this item."

ticket.md appended: "On a `high` risk ticket "review reads it" does not meet this rule, and the logic it covers is every entry tech-lead would write under Review focus (...), not only the examples above. When that logic would live in text no test can run ..., Scope puts the decision in code the text calls (a script, with its arguments, output lines, and exit codes stated) and the criterion names the test on that code that fails when the decision breaks."

Scenario (manage.md merge decision, criterion "review confirms by reading"): base item list has no check that rejects it; item 16 makes it a gap with a move-to-code fix; ticket.md now yields a script in Scope plus a test criterion.

## Doc claims
Each sentence matches tech-lead.md "Untested hotspots" (test that fails if logic breaks; running the code does not count; NEEDS_SPEC, no waiver) and "Merge risk and review focus". Docs grep of docs/, README.md, pipelines/, commands/ for by-eye or spec-gate check enumerations: none found, no edit.

## Tests
No tests authored (prose only; no mutation checks applicable). Not a Bug ticket. bot unit: 74 ran, OK (21 skipped, discord.py absent). Acceptance: 324 ran, OK. No pre-existing test edited. Lint (bash -n, py_compile) untouched files; build/codegen unset.

## Invariants
Rules agree across agents: tech-lead.md untouched; terms match. No unverified assumptions added. Out-of-scope findings: none.

Status: needs_review
