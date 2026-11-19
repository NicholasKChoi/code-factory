# ENG-110: control.py file names the failed step when the state dir cannot be created

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (Paths match `scripts/**`; the change adds no `gh` call)
- **Unverified assumptions**: none
- **LOC estimate**: 5 (`scripts/control.py` `write_request`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "scripts/control.py:71: the request path is computed outside the try" (review follow-up of ENG-100)

## Context

`scripts/control.py` documents that a failed write in `file` or `drive` exits 1 with the reason on stderr, naming the step.

### Cause

`write_request` computes `path = intake.drive_request_path(project)` before its `try`. `drive_request_path` calls `intake.state_dir()`, which runs `os.makedirs(..., exist_ok=True)` and raises `OSError` when the per-user state dir cannot be created (for example `XDG_STATE_HOME` under a regular file). That `OSError` is outside the `except OSError` that wraps it in `Failed`, so `main` does not catch it and Python prints a traceback; the exit code is 1 by accident, but no step is named.

`drive` never reaches this: `lock_holder` runs `lock.sh status` first and fails with a `Failed("lock.sh status", ...)` (the existing test `test_lock_status_failure_exits_1_naming_the_step`). `file` with PROJECT.md `driveOnAnswer: true` has no such earlier step and reaches `write_request` directly, after the item is already filed. The existing tests cover a request path that is a directory (inside the `try`) and the `drive` lock failure, so none reaches this line.

Other callers of the same helpers: `served` already wraps `alive_path()` in `except OSError`; `bot/run.py` is out of scope.

## Scope

- `scripts/control.py`: `write_request` computes the request path inside the `try`, so an `OSError` from creating the state dir becomes a `Failed` that names the step. The step name cannot include the request path when it was never computed; it names the state dir (or the request write) instead. A failure after the path is known keeps naming the path as today (the existing directory-at-request-path case).
- `tests/acceptance/test_control.py`: add the regression test below. Existing tests keep their assertions.
- Docs made untrue: none; the module docstring's exit-1 line already lists "file or drive: a write raised OSError". Re-grep `commands/` and `docs/` for the exit-1 wording before finishing.

**Out of scope:** `fit` and the exit-4 tail (ENG-109 changes `waiting` and its callers; this ticket touches only `write_request`, so no dependency); `bot/run.py`; `served`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Regression test (fails at the base): `file` with `driveOnAnswer: true` and a state dir that cannot be created (`XDG_STATE_HOME` beneath a regular file) exits 1, stderr names the failed step and carries no traceback, and stdout is empty.
- [ ] The same test checks the item is still filed in BACKLOG.md (filing precedes the request), so a fix that reorders the request before the filing fails it.
- [ ] A request path that is a directory still exits 1 naming that path, with no temp file left (existing test unchanged).
- [ ] No INVARIANTS.md regressions

## Open questions

none
