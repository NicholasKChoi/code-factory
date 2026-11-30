# ENG-191 review 8

- Branch `eng-191-take-request-crash-keeps-request`, tip `78c7dd48c1618c7c7423709dae888902c512e94f`, base `origin/main` (`7797143`). Rework 1 re-review by the gate that bounced `6438edbb` (review-6), run in full.
- Diff: `bot/run.py`, `bot/tests/test_discord.py`, `docs/guide.md`. Delta since the bounced tip: one commit (`78c7dd48`), which swaps the order at `run.py:286` and adds `test_a_request_that_cannot_be_read_leaves_the_leftovers_for_a_later_sweep` (td:1090).

## Review-6 Required fix

- Landed verbatim. `run.py:286` reads `texts = [take(path, taken), *(recover(leftover, taken) for leftover in dead)]`. The dictated test is at td:1090-1098, and its break (the bounced order) is recorded failing at td:1098.
- But the test's scenario shows a loss that the new order makes reachable. The direction I gave in review-6 missed it: I wrote that "the path is gone (its file sits under this live pid's name), so the leftover is recovered and started", and did not see that the recovery renames onto that same name. See Blocking finding 1.

## Blocking findings

1. `bot/run.py:239-249` (`take`) with `run.py:286` - correctness (invariant: No owner answer is lost; ticket Scope "the newer request is not overwritten or downgraded ... a full request is not replaced by a leftover lean one") - Losing the request at the path:
   - When the read in `take(path, taken)` raises something other than `FileNotFoundError`, the request is left at `taken` (`<path>.<this pid>.taken`). The exception escapes, and nothing puts the request back.
   - On the next sweep the path is gone. `recover(leftover, taken)` then renames the dead leftover onto that same `taken` name (`run.py:242`, `os.rename` replaces the target), reads it, and removes it.
   - The stranded request is destroyed without a log line, and the drive starts with the leftover's flags.

   I reproduced it in the review scratch with a probe case of the new test's setup: a dead-pid `LEAN_REQUEST` leftover plus the default full request at the path, mode 0, then one sweep and one more sweep.
   - After sweep 1: `['drive-....request.14134.taken', 'drive-....request.14148.taken']` (14134 is this process, holding the full request), and nothing started.
   - After sweep 2: `[]` files, starts `[('--from-answer', '--lean')]`.

   So the full request was replaced by the lean leftover, and the new test at td:1098 asserts that outcome as correct. At the bounced tip, the same scenario lost the leftover instead. The new order moves the loss to the path's request rather than removing it.

   Direction:
   - A path take whose read fails must leave the request at the path. In `take`, on an `OSError` other than `FileNotFoundError` after the rename, put the file back at its source name without replacing a file that is there now (`os.link(taken, source)` then `os.remove(taken)`, logging if that fails). This is the same put-back `recover` does at `run.py:262`, but without `os.rename`'s replace.
   - Have `take_request` log a failed path take (`log.exception`) and go on to recover the leftovers in the same sweep, so a request that stays unreadable does not hold back the leftovers. `recover` may then drop its own put-back.
   - Test: in td:1090, bind `path = self.request(b)` and add `self.assertEqual(self.request_files(b), [os.path.basename(path)])` after the starts assertion.
     - Precondition: before the sweep, `request_files(b)` holds the request and the leftover.
     - Value at the current tip: `[]`. After the fix: the request's own name only.
     - Production break it fails on: deleting the put-back in `take`, which leaves the request at `taken` for the leftover's recovery to replace.
   - The td:1098 assertion stays as it is. With the fix, sweep 1 starts the lean leftover and sweep 2 starts nothing.

## Acceptance criteria

1. Dead-pid leftover acted on once with the right flags, no files remain, fails at base: **pass**. td:992 (full and lean rows), base failure recorded at td:999.
2. Leftover of a running pid not started or removed: **pass**. td:1004 [this test process].
3. Leftover plus newer request: at most one drive, full wins in either role: **pass** for readable requests (td:1023, both rows). An unreadable newer full request is replaced by a lean leftover (Blocking finding 1).
4. Waiting leftover starts nothing, then starts once after the hold ends: **pass**. td:1034; `interactive_wait` runs before any take (`run.py:279`).
5. (respec 1) Both directions end with no files and one drive; a waiting leftover survives: **pass**. td:1023 and td:1034.
6. (respec 1) `PermissionError` pid left alone: **pass**. `pid_running` `run.py:216`; td:1007 [a pid the bot cannot signal].
7. (respec 1) Non-pid name skipped, and the sweep goes on: **pass**. td:1054 (`abc`, 20-digit).
8. (respec 1) Concurrent recoveries start one drive; a crash mid-recovery is recovered later: **pass**. td:1100, td:1118.
9. Unserved project's leftover left in place: **pass**. td:1068.
10. Unreadable leftover logged at error, and the sweep goes on: **pass**. td:1074 (both rows).
11. Dotted-name selection runs, exits 0, and fails at base; existing tests keep their assertions: **pass**. td:1130, base failure recorded. The only pre-existing edit is the `__init__` binding (td:565), which Scope requires.
12. (rework 1) An unreadable path request leaves the dead leftovers for a later sweep; one lean drive: **pass** as worded (td:1090-1098, break recorded). But the outcome it accepts destroys the path's request (Blocking finding 1). The new criterion below closes that.
13. No INVARIANTS.md regressions: **fail**. See Invariants.

## Invariants touched

- No owner answer is lost (`bot/**`): violated by Blocking finding 1. A full request at the path that hit a read error is replaced, without a log line, by a recovered lean leftover. The stranding under this pid's taken name was already in the base (a later request's take replaces it there too), but the recovery this branch adds is a new path that replaces it.
- Rules agree across agents: holds (no prompt states the `.taken` behavior).
- Merging stays gated: holds.
- Plugin paths stay portable: holds (no prompt edited).
- State upgrades are never skipped: not touched (taken files are transient bot state).
- LESSONS (per-user state dir): holds (`intake.state_dir()`).

## Test record check

- `mutation-items.sh <task checkout> origin/main` prints `at 78c7dd48c1618c7c7423709dae888902c512e94f 1b9d02b6b7a36ca6`, the same as implementer-7's Mutation checks. There is no acceptance-test report.
- All 44 printed items (td:986 through td:1134) have a row in implementer-7's table, and each row's failing `file:line` is the item's own assertion, or one within its row or test. The new td:1090 test and td:1098 assertion fail on the bounced order and on `--lean` dropped.
- Bug regression at the base: recorded at td:999 and td:1124 (now td:1134), unchanged from implementer-5.
- Unit suite with discord.py on `PYTHONPATH`: 129 tests, OK.

## Lint

`commands.lint`: exit 0.

## Bot reconciliation

`REPO.md` has no `reviewBot` block. Skipped.

## Non-blocking notes

- `run.py:270-272` `take_request` docstring: "each taken file a dead bot left of it". An unreadable or non-regular leftover is not removed. Carried from review-6.
- The mode-0 test rows rely on running as non-root (CI runs as the runner user).
- The new helpers sit mid-class rather than with the class's other helpers (td:637). This is minor.
- Pid reuse can make a dead bot's leftover look live (out of scope, as reported by the implementer).

## Coverage

- Reviewed:
  - `bot/run.py`: module docstring, `pid_running`, `leftovers`, `take`, `recover`, `take_request`, `request_loop`.
  - the full test diff with the `RequestLoopTest` helpers it uses.
  - the `docs/guide.md` sentence, which holds against the code.
- Ran a probe case (deleted afterwards) in the review scratch.
- Review checklist: Every diff, and Bot. No REVIEW.md.
- UI inspection: not applicable (no browser UI; `commands.preview` is empty).
- Design doc: none (Milestone `none`).
- The LSP tool was not available. `take_request` has one caller, `request_loop` (grep).

## Required fixes

- [ ] bot/run.py:239 - In `take`, on an `OSError` other than `FileNotFoundError` after the rename, put the file back at its source name without replacing a file there (`os.link(taken, source)` then `os.remove(taken)`, logged if that fails). In `take_request` (run.py:286), log a failed path take with `log.exception` and still recover the dead leftovers in the same sweep. In td:1090, bind `path = self.request(b)` and add `self.assertEqual(self.request_files(b), [os.path.basename(path)])` after the starts assertion. It is `[]` at the current tip (the leftover's rename replaces the stranded request) and the request's name alone after the fix. It fails when the put-back in `take` is deleted.
  criterion: new: (rework 2) A request at the path whose read raises something other than `FileNotFoundError` (mode 0) stays at the path under its own name across sweeps, and is not replaced by a recovered leftover; with a dead-pid lean leftover plus such a full request, `run_loop([b], sweeps=2)` starts one `("--from-answer", "--lean")` drive and leaves only the request at the path. A test fails if the request is moved to a taken name or replaced.

## Verdict
verdict: REQUEST_CHANGES
tip: 78c7dd48c1618c7c7423709dae888902c512e94f
text-only: no
