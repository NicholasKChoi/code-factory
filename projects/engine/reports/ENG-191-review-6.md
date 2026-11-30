# ENG-191 review 6

- Branch `eng-191-take-request-crash-keeps-request`, tip `6438edbbbd6d916e7bba2f5aae81e0dd02ee89a9`, base `origin/main` (`7797143`). Full review (first review of this ticket).
- Diff: `bot/run.py`, `bot/tests/test_discord.py`, `docs/guide.md`.

## Blocking findings

1. `bot/run.py:286` - correctness (invariant: No owner answer is lost, as the ticket maps it) - `take_request` recovers (reads and removes) every dead leftover before it takes the request at the path. When the path's read raises anything other than `FileNotFoundError` (a `PermissionError`, EIO, EMFILE), the exception escapes the list comprehension after the leftovers' texts are already removed. `request_loop` logs it, and no drive starts for them. The leftover's request is gone for good: the scenario this ticket exists to fix, and the Scope bullet "a `<request path>.<pid>.taken` file left by a bot process that is no longer running is not lost". I reproduced it with a probe case in the review scratch: a dead-pid `LEAN_REQUEST` leftover plus a mode-0 request at the path, then `run_loop([b], sweeps=2)`. Result: `starts == []`, the leftover's content is `None`, and only `drive-....request.<this pid>.taken` remains (traceback at `run.py:286` -> `run.py:243`, `PermissionError`). Direction: take the request at the path before recovering the leftovers, e.g. `texts = [take(path, taken), *(recover(leftover, taken) for leftover in dead)]`. A path read that raises then leaves every leftover at its own name. On the next sweep the path is gone (its file sits under this live pid's name), so the leftover is recovered and started. The precedence line stays correct: a full text still wins in either position, and for all-lean texts only the logged `source` can differ. Add a `RequestLoopTest` case: write a dead-pid `LEAN_REQUEST` leftover and a request at the path, `os.chmod(path, 0)`, then `await self.run_loop([b], sweeps=2)` and `await self.stop_loop()`, and assert `[s[2] for s in self.starts] == [("--from-answer", "--lean")]`. Precondition: before the sweep the leftover exists with `LEAN_REQUEST` and nothing has started. Value before the fix (the current order at `run.py:286`): `[]`. After: one lean start. The production break it fails on is moving `take(path, taken)` back after the recoveries at `run.py:286`.

## Acceptance criteria

1. Dead-pid leftover acted on once with the right flags, and no files remain; fails at the base: **pass**. `test_a_leftover_of_a_dead_bot_starts_its_drive_once` (full and lean rows). Base failure is recorded at td:999 in implementer-5.
2. Leftover of a running pid (the test's own pid) not started or removed: **pass**. `test_a_leftover_of_a_running_process_is_left_alone` [this test process].
3. Leftover plus newer request: at most one drive, and full wins in either role: **pass**. `test_a_leftover_and_a_newer_request_start_one_full_drive`. The `texts[0]` and `texts[-1]` mutations each fail one row.
4. Waiting leftover starts nothing, then starts once after the hold ends; fails if deleted while waiting: **pass**. `test_a_waiting_leftover_survives_until_the_hold_ends` (release and yield rows). `interactive_wait` runs before any recovery (`run.py:279`).
5. (respec 1) After a sweep and a following one, in both directions: no files, one drive; a waiting leftover survives: **pass**. Same tests, 3 sweeps, `request_files == []`.
6. (respec 1) `PermissionError` pid left alone as live: **pass**. `pid_running` (`run.py:216`); test row [a pid the bot cannot signal].
7. (respec 1) Non-pid name not started or removed, and the sweep goes on: **pass**. `test_a_taken_file_not_named_for_a_pid_is_skipped` (`abc` and a 20-digit row; the `PID_LIMIT` bound stops the `OverflowError`).
8. (respec 1) Two concurrent recoveries start one drive, and a crash mid-recovery is recovered later: **pass**. `test_concurrent_recoveries_of_one_leftover_start_one_drive` and `test_a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes`.
9. Unserved project's leftover left in place: **pass**. `test_an_unserved_projects_leftover_is_left_in_place`; `request_loop` iterates `served_projects` only.
10. Unreadable leftover logged at error and the sweep goes on: **pass**. `test_an_unreadable_leftover_is_logged_and_the_sweep_goes_on` (directory via `log.error`, mode-0 via `log.exception`). The path-side counterpart is Blocking finding 1.
11. Dotted-name selection runs and exits 0, where it fails at the base; existing tests keep their assertions: **pass**. `test_a_method_runs_by_dotted_name`, with the base failure recorded at td:1124. The only pre-existing edit is the `__init__`/`quiescent` binding, which Scope requires; no assertion changed.
12. No INVARIANTS.md regressions: **pass** against the base, but see Blocking finding 1 for the ticket's own not-lost rule.

## Invariants touched

- No owner answer is lost (`bot/**`): holds against the base (no path that used to deliver a request now drops it). Within the ticket's widened reading it is violated by Blocking finding 1: a recovered leftover is dropped when the path's read raises.
- Rules agree across agents: holds. No file in `agents/`, `commands/`, `pipelines/`, or `references/` states the `.taken` or crash behavior (grep for `.taken` and `drive request`: only `commands/drive.md` and `commands/file.md` mention a request waiting, which is unchanged).
- Merging stays gated: holds (no PR step).
- Plugin paths stay portable: holds (no prompt edited).
- State upgrades are never skipped: not touched (taken files are transient bot state beside the request, not a state-file format or layout change).
- LESSONS (shared state under the per-user state dir): holds. Taken files live in `intake.state_dir()`.

## Test record check

- `mutation-items.sh <task checkout> origin/main` prints `at 6438edbbbd6d916e7bba2f5aae81e0dd02ee89a9 245377b5298c883c`, the same as implementer-5's Mutation checks. There is no earlier acceptance-test report.
- Every printed item (td:986 through td:1124, 42 items) has a row, and each row's failing `file:line` is the item's own assertion or an assertion within the row or test.
- Bug regression at the base is recorded for both defects on the bug-naming assertion (td:999 and td:1124).
- I ran `RequestLoopTest` with discord.py on `PYTHONPATH`: 24 tests, OK.

## Lint

`commands.lint`: exit 0.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this step was skipped.

## Non-blocking notes

- `bot/run.py:270-272`: the `take_request` docstring says it "removes ... each taken file a dead bot left of it". A leftover that is unreadable or not a regular file is not removed. `recover`'s docstring states that exception, so this is not filed as a contradiction, but "each readable taken file" would be exact.
- `bot/tests/test_discord.py:1074` (mode-0 row) and the case Blocking finding 1 asks for rely on `chmod 0` denying the read, which does not hold when tests run as root. CI runs as the non-root runner user, so this is fine today.
- The new helpers (`dead_pid`, `leftover`, `contents`, `request_files`, `other_bot`) sit mid-class, just before the new tests. The class's other helpers (`request`, `started`, `run_loop`, around td:637) sit above the first test. This is minor placement.
- Pid reuse can make a dead bot's leftover look live until the unrelated process exits. The implementer already reported this out of scope.

## Coverage

- Reviewed `bot/run.py` (whole request path: `served_projects`, `interactive_wait`, the new helpers, `take_request`, `request_loop`), `bot/intake.py` `drive_request_path`, `bot/board.py` `state_dir`, the full test diff with the `RequestLoopTest` helpers it uses, and `docs/guide.md`.
- Review checklist: Every diff, and Bot (no new Discord handler, background task, or board edit). No REVIEW.md exists.
- UI inspection: not applicable (no browser UI; `commands.preview` is empty).
- Design doc: none (Milestone `none`).
- The LSP tool was not available. Callers of `take_request` were found by grep (`request_loop` only).

## Required fixes

- [ ] bot/run.py:286 - Take the request at the path before recovering the leftovers (`texts = [take(path, taken), *(recover(leftover, taken) for leftover in dead)]`), so a path read that raises leaves every leftover at its own name to be recovered on the next sweep. Add a `RequestLoopTest` case: a dead-pid `LEAN_REQUEST` leftover plus a request at the path with `os.chmod(path, 0)`; run `run_loop([b], sweeps=2)` then `stop_loop()`; assert `[s[2] for s in self.starts] == [("--from-answer", "--lean")]`. It is `[]` with the current order at run.py:286 and one lean start after the fix.

## Verdict
verdict: REQUEST_CHANGES
tip: 6438edbbbd6d916e7bba2f5aae81e0dd02ee89a9
text-only: no
