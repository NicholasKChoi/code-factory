# ENG-115 review 3

Verdict: APPROVE (tip 852e30ffb5ef3348160a8a832e3ee53de043a498)

## Blocking findings
None.

## Acceptance criteria
- Write commands with XDG_STATE_HOME under a regular file: pass. `bot/tests/test_board.py` test_cli_write_with_unusable_state_dir_prints_one_line covers add/set/answer/delete: exit 1, empty stdout, exactly one stderr line containing the blocker path, no Traceback. Bug record: implementer reverted the handler (ZeroDivisionError stand-in) and all 7 subtests failed on the line-count assertion (traceback), which names the bug.
- Board unchanged, no stdout: pass (assertEqual on read(path) and stdout == "").
- Read commands: pass. The handler wraps the whole dispatch (`bot/board.py:393`); chmod 0 test covers list/free/get, skipped as root only.
- Existing KeyError/ValueError output and codes unchanged: pass; handlers untouched, existing assertions untouched (diff only widens `run_cli` with an optional `env`).
- INVARIANTS (No owner answer is lost): holds. `locked` and `update` unchanged, so no fallback dir and no unlocked write; the failure is only reported.

Chore/Docs checks do not apply (Type Bug). CHANGELOG entry matches the code (format `<cmd> failed: <error>`, exit 1, no fallback).

## Checks run
- `python3 -m unittest discover -s bot/tests`: 113 run, OK, 37 skipped (discord not installed).
- Lint: `py_compile bot/*.py scripts/*.py` passes. The shell portion is untouched by the diff.
- No reviewBot block in REPO.md. No UI. REVIEW.md absent.

## Non-blocking notes
- The "board unchanged" assertion was not mutation-isolated (implementer says so); it only fails if a write runs unlocked.
- Implementer used a brief `git stash` mid-run (against common.md); nothing was left in the stash.

## Coverage
Reviewed `bot/board.py`, `bot/tests/test_board.py` and `CHANGELOG.md` in full. I compared against the neighbouring handlers in `main`. The REPO.md Review checklist "Every diff" steps apply only as far as the CHANGELOG entry, which is present. The Engine prompts and Scripts sections do not touch these paths.
