# ENG-208 spec gate (round 2)

Read at origin/main. Ticket-lint: no errors. One warning, sibling-overlap with ENG-209 on `bot/board.py`.

## Notes

- Lint warning, sibling-overlap with ENG-209: the two can run in parallel. ENG-208 does not edit `bot/board.py`. It lists "changing `bot/board.py`" as out of scope and only imports `locked()`. ENG-209 edits only the `delete` command and its guard. Neither touches `locked()`, `state_dir()` or the lock key.
- Grounding holds. `migrations/015-board-followup.sh` and `migrations/016-board-retro.sh` read the file, insert the field, write `path.tmp` and `os.replace`, with no lock. Both headers say "Exit 0", which Scope updates. `bot/board.py` `locked(path)` is keyed by `realpath` in `state_dir()`, which honors `XDG_STATE_HOME`. It raises `OSError` when the lock cannot be taken, which matches the ticket. `commands/upgrade.md` has a "Writing a migration" section that does not state the lock rule.
- Test impact: only `test_board_followup_migration.py` and `test_board_retro_migration.py` run these migrations, and each uses a temp state dir. Scope's `XDG_STATE_HOME` pin covers them. No other test or doc names 015 or 016.
- Unspecified edge: when the lock fails on one board of several, the migration may stop or continue with the other boards. Both satisfy the criteria, because the failed board stays unchanged and the exit is non-zero.
- Criterion 2 leaves open how a test makes the lock fail. A state dir that cannot be created, such as `XDG_STATE_HOME` pointing at a file, raises `OSError` inside `locked()`. The implementer can pick that.
- The migrations are Python heredocs with no `__file__`. Scope says to find `bot/board.py` relative to the migration file, so the shell part must pass its own directory in. That is an implementation detail.
- Risk `high` is acceptable. The hotspots are read-after-lock ordering and a lock key identical to the bot's. Criteria 1 and 3 each name a test that fails if those break.
- No exception clause is added against a rule stated elsewhere (item 17).

## Verdict
verdict: READY
