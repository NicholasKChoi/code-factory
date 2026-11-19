# ENG-111 implementer 14 (Rework 1)

- Branch eng-111-board-lock-state-dir, tip 84475c02ca861ab439b00f7fa77b5cad31d7c9d7 (on b6f84b0), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-111-board-lock-state-dir. Committed locally, not pushed.
- Own-commit check: the checkout existed and the script reported "reused" at the same tip b6f84b0 (no tip change, so no check needed).

## Files
- bot/tests/state_home.py (new): `isolate()`, the five-line temp XDG_STATE_HOME setup.
- bot/tests/test_board.py, test_intake.py, test_sync.py, test_discord.py: import `isolate` (`# noqa: E402`) and `setUpModule = isolate`; local copy removed. shutil/tempfile/mock imports are still used in each file, so left.

## Tests
- `python3 -m unittest discover -s bot/tests`: 111 run, OK, 37 skipped (discord.py not installed locally; expected per REPO.md).
- `python3 -m unittest discover -s tests/acceptance`: 518 run, OK.
- Lint: `bash -n`, `py_compile`, `shellcheck -S warning`: clean.
- No assertions changed. No pre-existing test edited beyond the setUpModule replacement. No mutation checks: pure refactor, no new test logic. isolate() is exercised by every module using it (the pre-change lock-path tests would write into the real state dir otherwise).
- The Rework 1 checkbox in the ticket file is ticked.

## Out-of-scope findings
None.

Status: needs_review
