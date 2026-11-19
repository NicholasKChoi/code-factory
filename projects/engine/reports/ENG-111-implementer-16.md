# ENG-111 implementer-16 (Rework 2)

Branch eng-111-board-lock-state-dir, tip dd94841d5ec6940978cf4008aab5bff14ed0f9d2, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-111-board-lock-state-dir.

- Grep confirmed `mock` appeared only on the import line in bot/tests/test_board.py:9 and bot/tests/test_sync.py:8.
- Deleted `from unittest import mock` from both files; nothing else changed (2 deletions).
- Unit suite: 111 tests, OK (37 skipped, discord.py absent locally).
- Lint: bash -n on scripts and migrations plus py_compile passed. shellcheck was not run separately.
- Mutation checks: none, since this only removes an unused import.
- No codegen or build commands apply.
- No doc claims, unverified assumptions, or out-of-scope findings.

Status: needs_review
