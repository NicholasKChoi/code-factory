# ENG-013: Stop the drive loop's lock renewer from holding the loop's stdout and stderr open

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (Paths `scripts/**`; adjacent only, the change touches no PR step)
- **Unverified assumptions**: none
- **LOC estimate**: ~3 (`scripts/drive-loop.sh` renewer subshell), plus test changes in `tests/acceptance/test_drive_loop.py` and a CHANGELOG line
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item: `scripts/drive-loop.sh` killing the background lock renewer leaves its `sleep 20` child holding the loop's stdout and stderr open (found in ENG-009 review)

## Context

`scripts/drive-loop.sh` starts a lock-renewal loop as a background subshell and kills that subshell when the loop ends. A subshell's `sleep 20` child is a separate process: killing the subshell does not kill it, and it keeps the loop's inherited stdout and stderr open for up to 20 more seconds. A caller that reads the loop's output through a pipe (a `$(...)` capture, `subprocess.run(capture_output=True)`) waits for that `sleep` before it sees end of file, so a finished loop looks hung.

### Cause

`scripts/drive-loop.sh`, the `( exec 9>&-; while sleep 20; do bash "$lock_sh" renew ...; done ) &` subshell. It closes fd 9 (the flock) but not fd 1 and 2. Two sites kill only the subshell's PID (`kill "$renewer"`): the EXIT trap, which a failed-pass stop and a pass-cap stop go through, and the clean-exit block before the `--from-answer` rerun `exec`, which every clean exit goes through whether or not it hands off. On the handoff, the `exec`'d fresh loop keeps the same stdout, so the old renewer's orphaned `sleep` holds the caller's pipe on that path too. `grep` of `scripts/` for `sleep` finds no other background loop with this shape (the other sleeps are foreground). Nothing caught it because `tests/acceptance/test_drive_loop.py` works around it: `DriveLoopTest.drive` writes output to a file instead of a pipe, with a comment saying a captured run would wait; and the fixture's `TIMEOUT` (60 s in `tests/acceptance/fixture.py`) is longer than the renew interval, so even a pipe capture bounded only by it would pass at the base.

## Scope

- `scripts/drive-loop.sh`: make the renewer leave nothing holding the loop's stdout and stderr once the loop ends, on every exit path (EXIT trap, clean exit, and the rerun handoff). Either detach the renewer's stdio from the loop's (it prints nothing the loop needs) or end its `sleep` child along with it; the implementer picks. Renewal behavior is unchanged: it still renews every 20 s with `CODE_FACTORY_LOCK_OWNER`, still does not hold the flock fd, and a failed renew still does not stop the loop.
- `tests/acceptance/test_drive_loop.py`:
  - `DriveLoopTest.drive` captures the loop's output through a pipe, bounded by a timeout well under the 20 s renew interval rather than the fixture's `TIMEOUT`, and the comment explaining the file workaround is removed because it becomes untrue. The existing `CASES` table then covers both kill sites: the failed-pass and pass-cap rows end through the EXIT trap, the others through the clean-exit block.
  - A new case for the rerun handoff, bounded the same way. The handoff branch runs only when the rerun marker (`drive-<key>.rerun` in the state dir) appears after the last pass's in-loop rerun check and before the clean-exit block checks it; a marker written during a pass makes the loop run another pass in place instead. The implementer picks how the test lands the marker in that window (for example, a stand-in on the scratch `PATH` for a command the loop runs after its last pass).
- `CHANGELOG.md`: a line under `## Unreleased`.

**Out of scope:** the lock lease length or renew interval; `scripts/lock.sh`; `bot/run.py` start_drive; the loop's pass logic and rerun rules.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) `DriveLoopTest.drive` reads the loop's output through a pipe with a timeout well under the 20 s renew interval, and every `CASES` row passes; at the base every row fails on that timeout because the capture waits for the renewer's `sleep`. This bounded pipe capture is the check that no renewer process holds the loop's stdout or stderr after the loop exits, on both the EXIT-trap and clean-exit paths.
- [ ] (respec 1) A test runs the loop so it ends, finds the rerun marker, and `exec`s a fresh loop, captured through a pipe with the same bound. It first asserts the handoff happened (the fresh loop ran a pass after the first loop ended), so it fails if the handoff branch is not reached, and it fails at the base on the timeout.
- [ ] The lock lease is still renewed while the loop runs and the lock is released at exit; the existing drive-loop and lock acceptance tests keep their assertions.
- [ ] `DriveLoopTest.drive` no longer redirects output to a file to avoid the renewer, and no comment in `tests/acceptance/test_drive_loop.py` says a captured run waits on it (doc-wording search scoped to that file; it matches today).
- [ ] `CHANGELOG.md` has an `## Unreleased` line for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the pipe test had no bound under the 20 s renew interval (the 60 s fixture timeout let it pass at the base), the handoff path had an escape clause, and the process-gone criterion was an either/or with no check.
- Changed: `drive` is bounded well under the renew interval and is the one stdio check for both kill sites; a bounded handoff test is required and must first prove the handoff ran; the process-gone criterion is dropped in favor of the pipe check.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-15 (review)

### Findings
- tests/acceptance/test_drive_loop.py:149-152: test_rerun_handoff_releases_output asserts two pass lines in the last log, but each loop's log is named by minute, so a minute rollover between the two loops flakes it.

### Required fixes
- [ ] Drop the len(pass_totals)==2 assertion (the 'starting again' line and stub counter == 2 already prove the handoff), or sum pass lines across every reports/drive-*.md.
