# ENG-209 ticket re-spec (4)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-209-handoff-delete-skips-answered.md

## Summary

Re-spec 1 of "Keep an answered retro handoff instead of deleting it unrouted" (Bug, scripts, Milestone none, Risk high, about 40 LOC, no dependencies). Both spec-gate-3 gaps are folded in, along with its note on which reason wins.

- Criterion 2 (lock ordering): Scope now describes a concurrency test in `bot/tests/test_board.py`. The test holds `board.locked(path)`, starts the guarded CLI delete, and makes sure the child is waiting on the lock before it writes the answer. It waits for an observable sign with a bound, for example a blocked FLOCK waiter in `/proc/locks`, and the test asserts it saw that sign. It then writes the answer straight into the file while it still holds the lock and releases the lock. The criterion requires a refusal exit and the answer left intact. It also says the test fails at the base, under check-before-lock, and under never-check. I added the waiting requirement because spec-gate's proposal on its own would still let a check-before-lock mutation pass whenever the child happened to read the board after the answer was written.
- Criterion 4 (late answer): Scope names the mechanism. The test replaces the scratch plugin's `board.py` copy with a wrapper. The wrapper must stay importable as `board`, because `handoff` imports the parser from that same file at origin/main; it does this by re-exporting the real module, copied under another name. When run as a script, the wrapper records an answer through the real locked write and then runs the real `main`. The test fails at the base and under a first-read-only mutation.
- Precedence: the answered reason wins over every other keep reason. The board is unchanged and `board.py` is not called. A new `(respec 1)` criterion covers an item that is answered and has no `retro` field; that test fails at the base, which prints the not-clear reason.

I appended a `## Re-spec 1 - 2026-11-30` section.

Diagrams: none ("no diagram required" line kept).

Open questions: none.

Overlap: ticket-lint warns `sibling-overlap` with ENG-208 on `bot/board.py`. I left the warning standing, as spec-gate-3 judged: ENG-208 lists changes to `bot/board.py` as out of scope and touches only migrations, so the two can run in parallel.

Lint: `ticket-lint.py --graph --spec` returns no errors and only the warning above. An earlier error for a non-existent `plugin/bot/board.py` path is fixed: that path now reads as the scratch plugin's copy.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-209-handoff-delete-skips-answered.md
risk: high
questions: 0
