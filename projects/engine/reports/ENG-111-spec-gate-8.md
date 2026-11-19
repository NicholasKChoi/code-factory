# ENG-111 spec gate 8

**Verdict: READY**

ticket-lint printed no errors or warnings. Code read at origin/main.

## Checks on the Re-spec 2 changes
- Grounded: `bot/board.py:locked` (line 275) uses `tempfile.gettempdir()` (line 278), and the module docstring (line 27) says "beside the system temp dir". `intake.state_dir` is at `bot/intake.py` line 100 and `intake.add` takes `board.locked` (line 70). The ticket's quoted behavior matches.
- Carve-out is correct. `control.py:file_item` wraps `intake.add` in `except OSError` and raises `Failed("append to BACKLOG.md")`, and that call comes before `write_request`. With the lock failing, filing stops at that step and nothing is filed. `drive` calls `write_request` with no board lock, so it still reports `create state dir for drive request`.
- `tests/acceptance/test_control.py:356` `test_unwritable_state_dir_exits_1_naming_the_step_after_filing` is the test the carve-out names. It currently asserts the item is filed and the step is `create state dir for drive request`.
- The other acceptance tests need no change from the rule:
  - The fixture sets `XDG_STATE_HOME` to a temp dir.
  - Tests that assert `os.listdir(XDG_STATE_HOME) == []` (lines 309 and 327) exit 2 before `intake.add`.
  - The `.drive-request-*` and `drive-*.request` globs do not match a `code-factory-board-*.lock` file.
- CHANGELOG lines 9-10 hold the entry that claims `create state dir for drive request` for `file`, so the reword is grounded. Checking that doc wording by search is allowed.
- No other doc or code mentions the lock location besides the `board.py` docstring.
- Risk `high` is fine (the lock is the owner-answer data-loss path). The hotspots (no TMPDIR fallback, no unlocked body, split lock across TMPDIR, default dir when `XDG_STATE_HOME` is unset or empty) each have a failing-capable test in the criteria.
- Unverified assumptions covers the shared flock and the sandbox-writable state dir. Open questions: none.

## Notes (non-blocking)
- `bot/run.py:36` computes `STATE_DIR` with `os.environ.get("XDG_STATE_HOME", "~/.local/state")`, with no empty-string handling. An empty `XDG_STATE_HOME` therefore resolves differently there than in `intake.state_dir`, `lock.sh` and `drive-loop.sh`. It is outside this ticket, but a candidate for BACKLOG.
- Criterion "implementer lists every test it edits" is a report requirement, so review checks it from the implementer report.
