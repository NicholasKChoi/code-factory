# ENG-244 spec-gate report 2

Read at origin/main. Lint: 0 errors, 2 warnings. The review-only warning on the docs criterion is fine, because it covers doc and comment text no test can run. The sibling-overlap warning with ENG-242 is on `docs/guide.md`; see Notes.

Checked against the code:
- `live_locks`, `end_of`, `summarize`, `drive_stopped` and `OLD_SECONDS` exist in `scripts/drive-end.py` as the ticket describes.
- `drive_end_sweep` and `LOCK_READ_TIMEOUT` exist in `bot/run.py`.
- The `docs/guide.md` footer paragraph still holds ("fails or is slow" gives `idle`), so Scope's "fix only if untrue" is right.
- Risk standard is right: `lock.sh` is unchanged and none of the `criticalPaths` symbols change.
- Item 15 is covered. `subprocess.run` kills the bash child on timeout and then calls `wait()`, not `communicate()`, so a flock grandchild that keeps the pipes open does not hang the caller.

## Notes

- ENG-242 and ENG-244 both edit `docs/guide.md`. The edits should land in different sections (this one is the drive-end footer paragraph), so they can run in parallel. Expect a trivial rebase if they touch adjacent lines.
- The hung-lock test needs a stub `lock.sh`. `PLUGIN` in `drive-end.py` is derived from `__file__`, so the test has to copy the script into a scratch plugin tree, as the existing failed-lock test at `tests/acceptance/test_drive_end.py:202` does. Follow that test.

## Spec gaps

- Scope, Tests - `tests/acceptance/test_drive_end_sweep.py` lines 76-97 replace `run.drive_end.summarize` with a stub `summarize(log, board=None)` that calls `real_summarize(log, board)`. Once `drive_end_sweep` passes the shared reader, this stub raises TypeError, `drive_end_sweep` logs "not read", and every sweep test in that file breaks. That is a pre-existing test depending on the changed call signature. Scope's "no existing test found that pins the number of calls" does not cover it, and an implementer could change the call shape (positional vs keyword) without knowing the stub must change. Proposed fix: add the stub to the Tests bullet. It must accept and forward the new optional argument, and every other assertion in that file keeps its expected value. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
