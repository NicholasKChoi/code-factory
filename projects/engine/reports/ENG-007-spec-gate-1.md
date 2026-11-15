# ENG-007 spec gate 1

**Verdict: READY**

Checked at origin/main (after `git fetch origin`).

- Grounded scope: `scripts/ticket-lint.py` has `TYPES = {"Feature", "Bug", "Chore"}`, the legacy-type warning ("use Feature, Bug, or Chore") and the type error ("must be exactly Feature, Bug, or Chore"). They match the ticket's quotes. `templates/ticket.md` line 3 already lists Docs, and `pipelines/docs.md` defines Type Docs. The exemplar `bot/tests/test_board.py` and `tests/acceptance/` exist.
- Doc grep: no other file in scripts, agents, commands, pipelines, references, docs or templates restates the type list. The only other hit is the CHANGELOG history entry (line 128). The "only the two lint messages" claim holds.
- Criteria are observable. The fail-at-base test and the misspelling test are both possible. Nothing pins a count or a list. `templates/ticket.md` lints clean because the template is skipped for value checks.
- No tests depend on the change: no test runs the linter today.
- Risk low is right: ticket-lint.py is not in criticalPaths and there is no public surface change.
- Out of scope is explicit: the Docs milestone rule and LEGACY_TYPES. I did not check other open tickets for overlap with ticket-lint.py beyond a grep for the type list.

Notes (non-blocking):
- If the new test goes in `bot/tests`, the `commands.unit` comment "67 tests" goes stale. The ticket already allows updating it.
- A Docs ticket with a non-`none` Milestone still lints clean. This is deliberately out of scope; consider a BACKLOG item.
