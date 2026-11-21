# ENG-114 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-114-run-state-dir-empty-xdg.md

Chore, component bot, ~2 LOC, no dependencies, Risk standard (bot/** matches the "No owner answer is lost" invariant path). Cause: `bot/run.py` STATE_DIR uses `os.environ.get(..., default)`, so an empty XDG_STATE_HOME yields a relative `code-factory` dir. `bot/intake.py` state_dir is an alias of `bot/board.py` state_dir, which already uses `or`. Fix: make STATE_DIR use the same rule and keep it a module attribute, because tests patch `run.STATE_DIR`. Criteria: empty, set and unset cases covered by a test that fails if the empty value is honored; existing tests keep their assertions.

Diagrams: none. Open questions: none. Overlap: none. Lint: clean (no errors or warnings). Note: `git fetch` printed a ref-lock error for origin/code-factory-state only; origin/main was read fine.
