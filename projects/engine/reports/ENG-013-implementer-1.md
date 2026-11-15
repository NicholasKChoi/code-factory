# ENG-013 implementer report 1

Status: needs_review
Branch: eng-013-drive-loop-renewer-releases-stdio, tip a5cae5d3009ba7af03216a1370c3089377f5d332
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-013-drive-loop-renewer-releases-stdio

## Files
- scripts/drive-loop.sh: renewer subshell now `exec 9>&- >/dev/null 2>&1`, so its `sleep 20` holds no loop stdio on any exit path.
- tests/acceptance/test_drive_loop.py: `drive` captures through a pipe with `CAPTURE_TIMEOUT = 10`, file workaround and its comment removed (returns code, log lines, stdout lines); new `test_rerun_handoff_releases_output` with a `flock` stand-in.
- CHANGELOG.md: Unreleased line.

## Tests
- Acceptance: 235 run, OK (1 expected failure, pre-existing). Unit (bot/tests): 71, OK (18 skipped).
- CASES rows (7) cover EXIT-trap (failed-pass, pass-cap) and clean-exit paths via bounded pipe capture.
- Handoff test: flock stand-in touches the rerun marker once, on the first flock after pass 1 (the loop's release). Asserts the "starting again" output line, stub counter == 2 (fresh loop ran a pass), exit 0, and two pass lines in the log.

## Mutation checks
- Reverted the drive-loop.sh fix: all 7 CASES rows and the handoff test fail with TimeoutExpired at 10 s (base behavior). Restored.
- tests/acceptance/test_drive_loop.py FLOCK_STUB `open(marker, "w").close()` replaced with `pass`: handoff test fails on `assertIn("an answer arrived as the loop ended; starting again", out)`. Restored.

## Doc claims
- CHANGELOG: "the lock renewer runs with stdout and stderr on `/dev/null`" is true of `scripts/drive-loop.sh` line 70.
- Comment in drive-loop.sh: "hold neither the loop's flock nor its stdout and stderr past the loop" matches `exec 9>&- >/dev/null 2>&1`.
- Test comments on FLOCK_STUB and CAPTURE_TIMEOUT describe the stand-in and the 20 s renew interval in drive-loop.sh.

## Build / lint
- `bash -n`, `shellcheck -S warning`, `py_compile` clean. No codegen/build configured.

## Other
- Pre-existing tests edited: none besides `DriveLoopTest.drive` and the unpacking in `test_cost_totals`, both named in scope.
- Invariants: Merging stays gated upheld (no PR step touched).
- Unverified assumptions added: none. Pinned outputs: none. Bug regression: covered by the pipe capture, which fails at the base as shown above.
- Out-of-scope findings: none.
