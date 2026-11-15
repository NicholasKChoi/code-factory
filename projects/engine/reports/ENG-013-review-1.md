# ENG-013 review 1

Verdict: REQUEST CHANGES

Branch eng-013-drive-loop-renewer-releases-stdio, tip a5cae5d. Scratch: review-eng-013-drive-loop-renewer-releases-stdio.

## Blocking findings

1. tests/acceptance/test_drive_loop.py:149-152 (`test_rerun_handoff_releases_output`) - test - flaky assertion. `drive` returns the log named by the last stdout line, and `scripts/drive-loop.sh` names each loop's log `reports/drive-$(date +%Y%m%d-%H%M).md`. The handoff runs two loops. When the minute rolls over between them, the fresh loop writes a second file holding one pass line, and `assertEqual(len(self.pass_totals(lines)), 2, lines)` fails, with no production defect behind it. The window is roughly the test's runtime divided by 60 s per run, which is a real flake in CI. Direction: do not count pass lines in the last log alone. The handoff is already proven by the "starting again" output line and by the stub counter == 2. Either drop the pass-line assertion, or read every `drive-*.md` under `<project>/reports` and assert the pass lines across them total 2.

## Acceptance criteria

- Pipe capture with a timeout well under 20 s, every CASES row passes: pass by reading. `capture_output=True`, `timeout=CAPTURE_TIMEOUT` (10 s). The implementer's mutation record shows all 7 rows failing with TimeoutExpired at the base. I did not run the suite (review does not run acceptance).
- Handoff test captured through a pipe, asserts the handoff first, fails at the base: pass on content, except for finding 1.
  - The flock stand-in fires on the first flock after counter == "1". The loop's earlier flock calls (`flock -n 9`, lock acquire, phase) all happen before the counter file exists, so the first such call is the release. That call queues the marker after the in-loop check and before the clean-exit check.
  - The test asserts the "starting again" line and counter == 2.
- Lease still renewed and released: pass. The renewer keeps the same loop and `CODE_FACTORY_LOCK_OWNER`, `|| true`, and `9>&-`. Only its stdout and stderr are redirected. No existing assertion changed.
- No file redirect and no "waits" comment in `test_drive_loop.py`: pass. The comment and the file workaround were removed. A `TIMEOUT` import was dropped.
- CHANGELOG Unreleased line: pass. The claim matches `scripts/drive-loop.sh:70`.
- No INVARIANTS regressions: pass.
  - Merging stays gated: no PR step touched.
  - Other invariants: paths not touched.

## Fix check

`exec 9>&- >/dev/null 2>&1` in the renewer subshell covers every exit path. The renewer's `sleep 20` no longer holds the loop's pipe whichever site kills the subshell. The `lock.sh renew` output was never needed by the loop. The comment on that line is accurate.

## Lint

`bash -n`, `py_compile`, and `shellcheck -S warning` are clean (run via commands.lint).

## Bot

REPO.md has no `reviewBot` block, so the step was skipped.

## Conventions

- `drive` now returns a 3-tuple. `test_cost_totals` is updated, and it is the only other caller.
- `FLOCK_STUB` follows the `STUB` pattern in the same file.
- Existing-test edits are limited to `drive` and the unpacking in `test_cost_totals`, both named in the ticket's Scope.

## Non-blocking notes

- `test_rerun_handoff_releases_output` hand-computes the rerun key with `sha1(...)[:16]` to mirror `sha1sum | cut -c1-16` in the script. It is correct, but it couples the test to the script's key format. Acceptable.

## Coverage

Reviewed the full diff (CHANGELOG.md, `scripts/drive-loop.sh`, `tests/acceptance/test_drive_loop.py`), `lock.sh` flock sites, the fixture, and the implementer report.

No UI, so no inspection. No REVIEW.md exists. Acceptance and unit tests were not run (not permitted).
