# ENG-111 review 15

- Branch: eng-111-board-lock-state-dir, tip 84475c02ca861ab439b00f7fa77b5cad31d7c9d7, base origin/main
- Mode: delta review of `b6f84b0..84475c0` (Rework 1: a test-helper refactor). Review 13 bounced b6f84b0. Risk high, Type Bug.
- Scratch: worktrees/review-eng-111-board-lock-state-dir (removed after this report)

## Verdict: REQUEST CHANGES

## Blocking findings

1. `bot/tests/test_board.py:9`, `bot/tests/test_sync.py:8` - convention (text) - The branch adds `from unittest import mock` to both files. Main does not have it in either file, as `git diff origin/main...HEAD` shows. The only user was the local `setUpModule`, which this rework moved into `state_home.isolate`, so the import is now dead in both files. Nothing else in either file uses `mock.` (grep finds 0 uses in each). The PR would add two unused imports that any human reader or pyflakes/ruff (F401) would flag. Implementer-14 says "shutil/tempfile/mock imports are still used in each file", which is false for `mock` in these two files. In `test_intake.py` and `test_discord.py`, `mock` is still used and imported at main, so those files are correct. - Direction: delete the line `from unittest import mock` from `bot/tests/test_board.py` (line 9) and from `bot/tests/test_sync.py` (line 8). Change nothing else.

No other blocking findings.

## Rework 1 required fix

- Add `bot/tests/state_home.py` with one `isolate()` holding the five lines: **landed**. Its body matches the removed copies exactly: mkdtemp, rmtree module cleanup, `mock.patch.dict(os.environ, {"XDG_STATE_HOME": state})`, start, and stop module cleanup.
- Each of the four files imports `from state_home import isolate  # noqa: E402` and has `setUpModule = isolate`: **landed** (test_board.py:13/16, test_intake.py:13/16, test_sync.py:14/17, test_discord.py:26/29).
- No assertion changes: **holds**. The delta touches only the import and setUpModule lines in the four test files, plus the new helper.
- The suites stay green: I ran the unit suite and lint myself (below). Implementer-14 records the acceptance run (518, OK). The delta touches no acceptance file and no production code.

The delta itself introduces nothing new apart from finding 1, which comes from removing the last user of `mock` in two files.

## Spec gaps

None.

## Acceptance criteria

The delta changes no production code and no assertion, so review 13's verdicts stand. Every criterion is **pass**: the regression test, the TMPDIR independence, the unset/empty default, the missing dir and per-board files, the no-fallback failure, the `intake.state_dir` and import-cycle check, the docstring, the existing-test rule, the `control.py file` carve-out, the CHANGELOG deletion, and no invariant regressions. Delta check for the existing-test rule: the four edited modules change setup only.

## Invariants touched

- No owner answer is lost (`bot/**`): **holds**. The delta touches no production code. `isolate()` still keeps tests out of the real state dir. I ran the unit suite with a fresh `HOME` and `XDG_STATE_HOME` unset, and the fake HOME stayed empty.

## Test files across the branch (delta mode)

I read `git diff origin/main...HEAD` over `bot/tests/` and `tests/acceptance/`. `test_lock_tmpdir.py` and the `test_control.py` carve-out are unchanged since review 13, which checked them against the Bar. The four bot modules gain only the shared setup. No test was deleted or weakened.

## Lint

`commands.lint` exits 0, with shellcheck present. The repo lint runs only `py_compile` and does not catch unused imports, so finding 1 comes from reading the code.

## Unit

`python3 -m unittest discover -s bot/tests` (HOME a fresh empty dir, `XDG_STATE_HOME` unset): 111 ran, OK, 37 skipped (discord.py is not installed locally). No files were written under the fake HOME, so the shared `setUpModule = isolate` takes effect in every module that reaches `board.locked`.

## Review bot

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Non-blocking notes

- Spacing after `setUpModule = isolate` still differs between files: two blank lines in test_board and test_intake, one in test_discord and test_sync. Now that it is an assignment rather than a `def`, both are valid PEP 8 (no E305), so this is cosmetic. Review 13's direction asked for two blank lines, but the ticket's Required fix does not.

## Coverage

Files reviewed: bot/tests/state_home.py, bot/tests/test_board.py, test_intake.py, test_sync.py, and test_discord.py (the delta and their import blocks against origin/main), and the whole-branch test diff. I ran lint and the unit suite. I ran no acceptance tests and relied on implementer-14's record. The discord tests skip locally, so their `setUpModule` was read but not executed.
