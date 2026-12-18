# ENG-244: Read the lock once per project per drive-end sweep and bound the lock.sh call

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: No owner answer is lost (bot/run.py is touched); Merging stays gated (scripts/** match; no gh call is added)
- **Unverified assumptions**: `subprocess.run(..., timeout=)` kills the `bash lock.sh` child when the timeout expires and raises `subprocess.TimeoutExpired`, but `lock.sh` may have spawned a `flock` grandchild that outlives the kill; a hung mutex holder is faked in tests
- **LOC estimate**: 40 (scripts/drive-end.py `live_locks`, `end_of`, `summarize`, `drive_stopped`; bot/run.py `drive_end_sweep`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG follow-up of ENG-226 (tech-lead report batch-ENG-226-ENG-226-tech-lead-3.md)

## Context

`scripts/drive-end.py` `live_locks` runs `lock.sh status` through `subprocess.run` with no timeout, and `lock.sh` waits on the per-user mutex without bound, so a stuck mutex holder blocks the caller for good; in the bot that stalls `request_loop` (no drive requests taken, `bot.alive` not rewritten) because `bot/run.py` `drive_end_sweep` awaits `summarize` via `asyncio.to_thread` with no bound. Separately, a log recorded interrupted never gets an `ended` line, so `drive_end_sweep` summarizes it every sweep, and `end_of` runs `lock.sh status` for each such log, about one call per crashed log per sweep (and `drive_stopped` in the footer path calls it a second time for the same project). The existing tests cover a failing lock call (`test_lock_failure_is_an_error_never_interrupted`) but none covers a hung one or counts calls, which is why neither showed.

Docs: `docs/guide.md` (the section on the question bot's drive-end posts and the prompt footer)

## Scope

- `scripts/drive-end.py` `live_locks`: pass a timeout to `subprocess.run` and turn `subprocess.TimeoutExpired` into a `DriveEndError` that names the project and the timeout, the same exit-1 / "never a guessed `end`" path as a failed call. Name the timeout as a module constant next to `OLD_SECONDS`; the implementer picks the value (bot/run.py `LOCK_READ_TIMEOUT` is the existing precedent for a bounded `lock.sh` read).
- Make one lock read serve every log of a project in one pass. `summarize` takes an optional argument that carries a reader or cached result of the project's lock status, so a caller summarizing several logs of one project reads the lock at most once, and only when some log needs it (the existing rule that an ended or fresh log never calls `lock.sh` stays). Without the argument `summarize` behaves as today, so `classify` and its output are unchanged. A failed or timed-out read is not cached as an empty lock list: every log that needed it still gets the error.
- `bot/run.py` `drive_end_sweep`: create that shared reader once per call (one call is one project's sweep) and pass it to every `drive_end.summarize` call in the loop, keeping the `asyncio.to_thread` wrap.
- `scripts/drive-end.py` `drive_stopped`: read the lock status at most once for the project across its `summarize` call and its own `not live_locks(project)` check (they read the same status within one call).
- Docs and comments that name the old behavior, to check and fix: the module docstring of `scripts/drive-end.py` (says `lock.sh status` "is run only in the second case" and lists exit-1 cases; add the timeout case and the once-per-project rule; the Importable line gives `summarize(log, board=None)`), the `drive_end_sweep` docstring and its "A thread: summarize runs lock.sh" comment in `bot/run.py`, and `docs/guide.md` where it describes `drive-end.py` failing or being slow. Fix each only if the statement became untrue.
- Tests: `tests/acceptance/test_drive_end.py` and `tests/acceptance/test_drive_end_sweep.py` assert today's behavior; a test of the changed behavior gets the new expectation, any other test keeps its expected value. No existing test found that pins the number of `lock.sh` calls or the absence of a timeout. The sweep harness in `tests/acceptance/test_drive_end_sweep.py` replaces `run.drive_end.summarize` with a stub (`summarize(log, board=None)`) that raises `TypeError` once the sweep passes the new argument: the stub must accept the new optional argument and forward it to the real `summarize`, and every other assertion in that file keeps its expected value. The hung-lock test copies `scripts/drive-end.py` into a scratch plugin tree with a stub `lock.sh` (so the real `lock.sh` is untouched), as `test_lock_failure_is_an_error_never_interrupted` in `tests/acceptance/test_drive_end.py` does.

**Out of scope:** the 120-second old-log rule, `LOCK_READ_TIMEOUT` and `bot/run.py` `lock_sh`, `lock.sh` itself (a `criticalPaths` file, unchanged), bounding the whole `to_thread(summarize)` with `asyncio.wait_for`, the footer hook's own timeout, and changing which logs the sweep re-reads.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A `lock.sh status` call that does not return within the timeout makes `drive-end.py classify` on an old log without an `ended` line exit 1 with a `drive-end.py:` message on stderr naming the lock call, and prints no `end` value; a test with a hung `lock.sh` (a stub that sleeps past the timeout, with the timeout constant lowered in the test) fails at the base, where the call blocks.
- [ ] One `drive_end_sweep` over a project with several old interrupted logs (no `ended` line, written more than 120 s ago) calls `lock.sh status` once, not once per log; a test counts the calls and fails at the base. A sweep where no log needs the lock (ended or fresh logs) calls it zero times.
- [ ] A sweep whose single lock read fails or times out records nothing for the logs that needed it (their entries stay as they were, retried next sweep) and posts nothing; a test fails if the failure is cached as "no live locks" and the logs are posted as interrupted.
- [ ] A sweep still reads the lock again in the next sweep (the shared read lives for one project's pass only); a test with a drive lock released between two sweeps fails if the first sweep's result is reused.
- [ ] `footer` for a project that needs both the log summary and the "no live lock" check calls `lock.sh status` once for that project; a test counts the calls and fails at the base. Existing footer results (stopped part present or hidden by a live lock of any owner) are unchanged.
- [ ] `summarize(log, board)` called without the new argument and `classify` output behave as before: the existing tests of the eight keys, the lock-owner cases (`drive-` owner keeps an old log running, an interactive owner does not), and the failed-lock exit 1 pass with unchanged assertions.
- [ ] Docs and comments listed in Scope state the timeout and the once-per-project read, and no statement there says the lock is read per log or that a lock read cannot time out (review reads them against the code).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-17

- Underspecified: the sweep test harness stubs `summarize(log, board=None)` and would raise TypeError on the new argument; the hung-lock test setup was not named.
- Changed: Scope Tests bullet now requires the stub to forward the argument, keeps other assertions, and has the hung-lock test use a scratch plugin tree.
- No branch work exists yet.
