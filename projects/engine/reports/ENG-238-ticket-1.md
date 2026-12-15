# ENG-238 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-238-manage-limit-headroom.md

Chore, Milestone none, Component commands (`tests` is not in PROJECT.md components), Risk low, ~10 LOC, Depends on none. It changes only `tests/acceptance/test_load_budget.py`. It sets `MANAGE_LIMIT` to a round figure with a few percent of headroom over the file's size (the implementer picks and records it), rewrites the constant's comment, and fixes the `budget_failure` message that states the old ratchet. Criteria: the cap test passes with the limit strictly above the size, and the existing assertions are kept. No diagram. No open questions.

Chore check: the behavior the owner sees does not change (still a byte count, and a file exactly at the limit passes), so Chore stands.

## Overlap
- ENG-233 (spec_ready, a guide section on the budget) states the "only lowered, growing change must shrink the file" ratchet, which is false after this ticket. The manager should re-spec ENG-233 to the headroom rule. I did not make this ticket depend on ENG-233: its dependency chain is long and ENG-233 edits only the guide, not the test.
- Lint `sibling-overlap` warnings for ENG-233, ENG-234, ENG-236 and ENG-237 name the test file only. ENG-233 mentions it as the code its doc describes. The others mention it only in passing. None of them edits it, so the tickets can run in parallel.
- Base size of `commands/manage.md` at origin/main is 174518 bytes against a limit of 175146.

Lint: no errors, only the sibling-overlap warnings above.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-238-manage-limit-headroom.md
risk: low
questions: 0
