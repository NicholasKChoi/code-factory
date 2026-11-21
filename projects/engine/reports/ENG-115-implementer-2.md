# ENG-115 implementer report 2

- Ticket ENG-115, branch eng-115-board-cli-oserror, tip 852e30ffb5ef3348160a8a832e3ee53de043a498
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-115-board-cli-oserror
- Status: needs_review

## Files
- bot/board.py: `main` gets `except OSError` printing `<cmd> failed: <error>` to stderr, return 1.
- bot/tests/test_board.py: `run_cli` takes `env`; helper `assert_one_line_error`; two new tests in `File`.
- CHANGELOG.md: one Unreleased entry.

## Tests
- Full `python3 -m unittest discover -s bot/tests`: 113 run, OK, 37 skipped (discord not installed).
- test_cli_write_with_unusable_state_dir_prints_one_line: add/set/answer/delete with XDG_STATE_HOME under a regular file; asserts exit 1, empty stdout, exactly one stderr line containing the path, no Traceback, board file unchanged.
- test_cli_read_of_unreadable_board_prints_one_line: chmod 0 board; list, free, get give one line naming the board path, exit 1. Skipped when run as root (I ran as uid 1000, so it ran).

## Bug regression
- Not run in a separate scratch checkout. Instead I removed the handler on the branch (`except OSError` changed to `except ZeroDivisionError`, which is the base behavior): all 7 subtests failed on the line-count assertion (`(1, '', 8|18|19) != (1, '', 1)`), i.e. traceback on stderr. Undone.

## Mutation checks
- bot/board.py handler to ZeroDivisionError: all 4 write subtests and list/free/get fail on line count. Undone.
- Message without `{e}` (`{cmd} failed`): all 7 fail on `assertIn(path, ...)`. Undone.
- Not separately mutated: the "board unchanged" assertion (it can only fail if a write runs unlocked, which would require breaking `locked`; I did not break it), and `return 1` vs 0 and the empty-stdout check are covered only by the same tuple assertion that the first break trips on a different element; not isolated.

## Doc claims
- CHANGELOG: "`bot/board.py` now prints one line on stderr (`<command> failed: <error naming the path>`) and exits 1 when a command hits an `OSError` ..." true per bot/board.py:main and the two tests. "no fallback dir, no unlocked write" true: `locked`/`state_dir` unchanged.

## Build/lint
- No codegen/build set. Lint: `py_compile bot/*.py scripts/*.py` passed; shell portion not affected (no .sh changed).

## Invariants
- No owner answer is lost: the write is still refused, board untouched; no unlocked path added.

## Notes
- Used `git stash`/`pop` once briefly mid-run (restored cleanly; no stash left).
- Unverified assumptions added: none. Out-of-scope findings: none.
