# ENG-230 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-230-load-budget-ratchet.md

Summary: Chore, component scripts, Milestone none, risk low, about 30 LOC, no dependencies. Adds `tests/acceptance/test_load_budget.py`: a byte-size ratchet on `commands/manage.md` with a limit constant of 175146. I confirmed that is the file's byte size at origin/main, and that its character count is 175102, so the ticket says bytes. A helper takes a path and a limit so a test can cover the over, at, and multibyte cases. Criteria cover the real-file pass, the boundary and bytes-not-chars cases, a mutation check, and unchanged pre-existing tests. No diagram. Open questions: none.

Type: the launch Type was Chore and I wrote Chore. Spec-gate self-check items 1-15 and 17: I read each against the ticket and found nothing to change (all ok; items 2, 11, and 17 met by the searches below). The searches show no existing test or doc depends on the file's size, and no doc names the test.

Lint: no errors. Three `sibling-overlap` warnings stand (ENG-224, ENG-225, ENG-228). They name `commands/manage.md` in Scope, but ENG-230 only reads it and never edits it, so no merge conflict is possible.

Overlap needing the manager: ENG-224, ENG-225, and ENG-228 are `draft` M5 tickets that edit `commands/manage.md`. If any of them grows the file past 175146 bytes, this ratchet fails on whichever merges second. The ratchet is meant to force that. Either those tickets must stay at or under the limit, or the manager sequences ENG-230 first and has each growing ticket shrink something else. I did not set `Depends on`, because the limit is fixed at the ee92991 size.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-230-load-budget-ratchet.md
risk: low
questions: 0
