# Simplify pass: eng-111-board-lock-state-dir

Loaded common.md, styleSources (CLAUDE.md, references/common.md, commands/upgrade.md), LESSONS.md. Invoked /simplify in the task checkout; reviewed the diff inline against its four angles (reuse, simplification, efficiency, altitude) without spawning the four sub-agents (lean-credits preference).

Trim: `bot/intake.py` `state_dir()` was a one-line wrapper around `board.state_dir()` (the duplicate body had been moved to board.py); replaced by `state_dir = board.state_dir`. Callers and tests unchanged.

Skipped: nothing else found; the shared state_dir in board.py already is the reuse fix, the lock path is one makedirs per write (cheap), and test helper `state_home.isolate` is already shared.

Tests (XDG_STATE_HOME set to a scratch dir): bot/tests 111 OK (37 skipped), tests/acceptance/test_control.py 37 OK. Nothing pushed.

simplify-proof: eng-111-board-lock-state-dir commit 19e70cc
