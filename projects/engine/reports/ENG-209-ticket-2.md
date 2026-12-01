# ENG-209 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-209-handoff-delete-skips-answered.md

Summary: Bug, component scripts, milestone none, priority low, risk high (changes delete behavior in `bot/board.py`, which the "No owner answer is lost" invariant guards). About 40 lines of business logic, no dependencies, On merge none.

- Cause: `retro-gather.sh` `handoff` checks and deletes in two separate board operations, `handoff_decision` ignores the answer, and `board.py` `delete` removes an answered item.
- Fix: `board.py delete` gets an opt-in flag that refuses an answered item inside the locked update. It leaves the board unchanged and exits with a distinct code. `handoff` prints `keep` for an item answered at read time and for one answered between read and delete, and it passes the flag on the delete. Plain `delete` keeps its behavior, because the manager's other deletes act on answered items after routing.
- Docs: `retro-gather.sh` and `board.py` headers, the `commands/manage.md` retro handoff paragraph, and the `docs/guide.md` retro-gather row.
- Criteria: a flag test that fails at the base, a lock-ordering test, an already-answered handoff test, a test where the answer lands between the read and the delete, and a regression check on the clear path and on exit 1.
- Diagrams: none (the one-line sentence).
- Open questions: none. No overlap with ENG-208 or other tickets. Size is well under 400 lines.
- Lint: `ticket-lint.py --graph --spec` exits 0 with no warnings. Lint first flagged the Invariants field for a `templates/QUESTIONS.md` mention in Scope, so I reworded that line.
- The `Docs:` line is present. Docs exist, so there is no `## Proposed docs item`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-209-handoff-delete-skips-answered.md
risk: high
questions: 0
