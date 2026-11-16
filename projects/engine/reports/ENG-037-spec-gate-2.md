# ENG-037 spec gate 2

Verdict: READY

All five gaps from gate 1 are closed (checked against origin/main after `git fetch`):

1. RCA bullet: now in Scope and criterion 3. agents/ticket.md lines 48-52 exist as quoted.
2. Scratch checkout: Scope and criterion 5 say a prose-only Bug creates no `regress-<id>` and uses `git show <base>:<path>`. commands/manage.md line 469 has the quoted row `implementer (Bug regression check)`. agents/implementer.md lines 71-77 hold the scratch steps.
3. First criterion: now requires the three elements (a), (b), (c) in each of the four statements. A reviewer can confirm this by reading.
4. Finding type: criterion 4 names `test`. agents/review.md line 92-94 already uses `test` for a missing record.
5. Chore: a "Why Chore" paragraph is in Context.

Other checks:
- Quoted text matches the base ("A criterion names the case a regression test must cover, one that fails at the base"; "On a Bug ticket, also run the regression test ...").
- Docs: grep of agents, commands, templates, README, docs, pipelines, and references for regression and base-failing wording finds only the files in Scope, plus the historical CHANGELOG line 231, which is not to be edited. The doc-search criterion is wording-only and allowed.
- No test reads these prose files. The only ticket-lint test (bot/tests/test_ticket_lint.py) runs the script on its own fixtures. The "pre-existing tests keep assertions" criterion is satisfiable.
- Risk low is right. None of the files are in `criticalPaths`. Invariants none, On merge none, Unverified assumptions none are consistent for a prose-only change. LOC 30 is small. Milestone none with Type Chore is allowed. No open questions.
- Out of scope names ticket-lint.py. No other open ticket removes or replaces these sections (not exhaustively checked in TASK-GRAPH.md).

## Notes (non-blocking)

- The review.md Chore check says no behavior the owner sees changes. Review may still question the Chore type, since the gates now accept a different record. The Context paragraph answers this; if review files a `contract` finding, Type Bug would be the alternative.
- When editing templates/ticket.md, keep the new rule inside the existing comment style so `scripts/ticket-lint.py` structure checks on the template still pass. Run `python3 scripts/ticket-lint.py templates/ticket.md`.
- The rule says the ticket's Context states "prose only". Review should still confirm from the diff that no runnable file changed. The ticket's criterion 2 (any runnable code means a regression test) covers this.
