# ENG-114 spec gate (report 2)

**Verdict: READY**

ticket-lint printed no errors or warnings.

Checked against origin/main:
- Scope grounding: `bot/run.py:36` defines `STATE_DIR` with `os.environ.get("XDG_STATE_HOME", "~/.local/state")`. `state_path` (line 77) and `start_drive` (line 83) read `STATE_DIR` at call time. `board.state_dir` (board.py:276) uses `... or "~/.local/state"`. The ticket quotes all of these correctly.
- The set/empty/unset table the ticket names exists in `bot/tests/test_intake.py` (`test_state_dir_follows_xdg_state_home_else_home`).
- The existing `test_discord.py` tests replace `run.STATE_DIR` directly, so they are unaffected. Tests that set `XDG_STATE_HOME` go through `intake` and `board`.
- The docstring line "~/.local/state/code-factory/ ($XDG_STATE_HOME)" stays true. Scope handles this correctly.
- Criteria are observable. None pins a count or list, and none searches code.
- Risk `standard` is right: `run.py` is not a criticalPath, and no strongModelTrigger applies. The invariant is named.
- Docs: grep of README.md and docs found no stale `XDG_STATE_HOME` mention.

Notes (non-blocking):
- `run.py` imports `discord` at the top. `test_discord.py` imports it in a try/except, so a test that imports `run` is skipped when discord is not installed (CI installs it). Reloading `run` in-process would rebind its classes and constants for the other tests. A subprocess that imports `run` with a patched environment is safer. The test has to say this itself, since the ticket allows either.
- An empty-value test would be placed in `test_discord.py` (guarded the same way), since `test_intake.py` cannot import `run`.
