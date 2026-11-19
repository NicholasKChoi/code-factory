# ENG-111 ticket (4) - re-spec 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-111-board-lock-state-dir.md

## Summary

"Key the board lock in the per-user state dir, not TMPDIR" (Bug, bot, Risk high, ~15 LOC, no dependencies). This re-spec folds in both gaps from reports/ENG-111-spec-gate-3.md:

1. Scope has a new item, tagged `(respec 1)`. When the state dir cannot be created or the lock file cannot be opened, `board.locked` raises and the caller's write does not happen. It never falls back to TMPDIR or `/tmp`, and it never runs the body without the lock.
2. A new criterion, also tagged `(respec 1)`: with `XDG_STATE_HOME` pointing at a path under a regular file, `board.update` raises and the board file stays byte-for-byte unchanged. The test fails if `locked` falls back to another dir or writes without the lock.
3. Unverified assumptions now also lists that a sandboxed session can create and write `~/.local/state/code-factory`. Tests only fake this with a temp `XDG_STATE_HOME`.

The other criteria are unchanged: the two-process regression test, the unset or empty XDG default, the dir being created and keyed per board, no import cycle with `intake.state_dir`, the docstring fix, and existing tests changing only their `XDG_STATE_HOME` setup. I checked `locked` and `intake.state_dir` at origin/main, and they still match the Scope.

I appended `## Re-spec 1 - 2026-11-18`. There is no branch work yet: the TASK-GRAPH row is `needs_spec` with no branch.

## Lint

ticket-lint passed with exit 0, no errors and no warnings. The spec-gate self-check was skipped because the ticket is high risk, so spec-gate runs on it.

## Diagrams

None. The ticket keeps its "no diagram required" sentence because it changes one component outside the core loop.

## Open questions

none

## Overlap

None. `scripts/serve.sh` TMPDIR state stays out of scope.

## Notes carried from spec-gate (not folded into the ticket)

- After merge, the owner should restart the bot so it stops using the old `/tmp` lock.
- `bot/run.py` `STATE_DIR` treats an empty `XDG_STATE_HOME` differently from `intake.state_dir`. This is a BACKLOG candidate.
