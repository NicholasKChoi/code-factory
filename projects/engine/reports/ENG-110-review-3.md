# ENG-110 review 3

Verdict: APPROVE. Tip 1eea6e7517848bc7d49b0ac26ca1a6a6c5b448de, base main. Bug ticket, full review.

## Blocking findings
None.

## Acceptance criteria
- Regression test, fails at base, exit 1 / step named / no traceback / empty stdout: pass. `test_unwritable_state_dir_exits_1_naming_the_step_after_filing` (tests/acceptance/test_control.py:291) asserts all four. The implementer's record shows it failing at the base on the step-name assertIn, with a NotADirectoryError traceback from `intake.state_dir`. The setup is the ticket's own (XDG_STATE_HOME under a regular file).
- Item still filed in BACKLOG.md: pass. The test reads BACKLOG after the failure. The implementer's mutation (request before filing) failed it.
- Directory at the request path still names the path: pass. The `write drive request {path}` Failed is untouched, and the existing test is unedited (diff only adds a test).
- No INVARIANTS regressions: pass. Merging stays gated holds; no `gh` call is added.

## Contract and correctness
- scripts/control.py:85-88: `drive_request_path` is now inside a `try`, and OSError becomes `Failed("create state dir for drive request", e)`. `main` already catches `Failed` (control.py:278, 315), so it exits 1 with the reason on stderr. The second `try` still names the path; its `mkstemp(dir=intake.state_dir())` runs after the dir exists.
- The docstring's exit-1 line ("file or drive: a write raised OSError") is still true. No other doc is made untrue (the implementer grepped `commands/` and `docs/`).
- The CHANGELOG entry matches the behavior.
- Scope: only `write_request`, the test, and the changelog changed. `served`, `bot/run.py`, and `fit` are untouched.

## Lint
py_compile of scripts/control.py and tests/acceptance/test_control.py passes. The diff touches no shell scripts, so shellcheck has nothing new to check. I ran no tests.

## Bot
`REPO.md` has no `reviewBot` block, so the section was skipped.

## Conventions
The new test sits beside its FileTest siblings and uses the same `self.control(..., env=...)`, `opt_in`, and `read_backlog` helpers. The raise style matches `lock_holder` (control.py:76-80).

## Non-blocking notes
- The `assertNotIn("Traceback")` and `stdout == ""` assertions were not independently mutation-checked, because an earlier assertion fails first in the implementer's mutations. Each can fail on a plausible break (printing a traceback as well as the step, or writing a reply to stdout), so I left them.
- The implementer used a pathspec `git stash` for the base run, against the no-stash rule; it was popped at once and left nothing behind.
- The implementer ran only py_compile, not the full lint command. I re-ran py_compile; nothing else applies.

## Coverage
Reviewed: the full diff, `scripts/control.py` around `write_request`, `intake.state_dir` and `drive_request_path`, the test helpers, and the implementer report. UI inspection does not apply. Review of the REPO.md checklist: none was needed for this diff.
