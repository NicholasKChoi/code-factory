# ENG-191 review 10

- Branch `eng-191-take-request-crash-keeps-request`, tip `88f191b7a0b8274b0f7bb4488f6fee7910fefb2d`, base `origin/main` (`7797143`). This is the Rework 2 re-review, run in full by the gate that bounced `78c7dd48` (review-8).
- Diff: `bot/run.py`, `bot/tests/test_discord.py`, `docs/guide.md`. Delta since the bounced tip: one commit. It adds the put-back in `take`, drops `recover`'s own put-back and the `contextlib` import, adds a `try` around the path take in `take_request`, and renames and extends the rework-1 test (td:1090-1099).

## Review-8 Required fix

Landed.
- `take` (`run.py:238-256`): on an `OSError` other than `FileNotFoundError`, it runs `os.link(taken, path)` then `os.remove(taken)`. A failure there is logged with `log.exception`, and the read error is re-raised.
- `take_request` (`run.py:292-297`): logs a failed path take (`log.exception("drive request not read: %s", path)`) and still recovers the dead leftovers in the same sweep.
- td:1092 binds `path = self.request(b)`, and td:1099 asserts `self.request_files(b) == [os.path.basename(path)]`. The implementer recorded two breaks failing at td:1099: the put-back replaced by `pass`, and the bounced tip's code.
- The test was renamed from "...leaves_the_leftovers_for_a_later_sweep" to "...stays_at_its_path_and_the_leftovers_are_still_taken". The old name no longer held, because the leftover is now taken in sweep 1. The new name's two claims each have a recorded break: the put-back removed fails td:1099, and the `try` removed fails td:1098.

I traced review-8's loss scenario at this tip:
- Sweep 1: the path take renames the mode-0 request to `taken`, the read fails, and the file is linked back at `path` and `taken` is removed. The dead lean leftover is then renamed to the now-free `taken`, read, removed, and starts one lean drive.
- Sweep 2: the path take fails and puts the file back again. There are no leftovers, so nothing starts.
- The request's own file is the only one left.

## Blocking findings

None.

## Acceptance criteria

1. A dead-pid leftover is acted on once with the right flags, no files remain, and the test fails at the base: **pass**. td:992 (full and lean rows); the base failure is recorded at td:999.
2. A leftover of a running pid is not started or removed: **pass**. td:1004 [this test process].
3. With a leftover and a newer request, at most one drive starts and full wins in either role: **pass**. td:1023 (both rows). An unreadable newer full request is no longer replaced (criterion 13).
4. A waiting leftover starts nothing, then starts once after the hold ends: **pass**. td:1034. `interactive_wait` runs before any take (`run.py:285`).
5. (respec 1) Both directions end with no files and one drive, and a waiting leftover survives: **pass**. td:1023 and td:1034.
6. (respec 1) A pid that raises `PermissionError` is left alone: **pass**. `pid_running` (`run.py:209-217`); td:1007 [a pid the bot cannot signal].
7. (respec 1) A taken file not named for a pid is skipped, and the sweep goes on: **pass**. td:1054 (`abc` and 20-digit rows).
8. (respec 1) Concurrent recoveries start one drive, and a crash mid-recovery is recovered later: **pass**. td:1101 and td:1119.
9. An unserved project's leftover is left in place: **pass**. td:1068.
10. An unreadable leftover is logged at error, and the sweep goes on: **pass**. td:1074 (both rows). The mode-0 leftover is put back under its own name by `take` (td:1088; recorded break: put-back replaced by `pass`).
11. Dotted-name selection runs, exits 0, and fails at the base; existing tests keep their assertions: **pass**. td:1131; the base failure is recorded at td:1135.
12. (rework 1) An unreadable path request leaves the dead leftovers recoverable, and `sweeps=2` starts one lean drive: **pass**. td:1098. The leftover is now taken in the same sweep, which the criterion allows: it requires that the leftovers are not lost and that one lean drive starts.
13. (rework 2) An unreadable path request stays at its own name across sweeps and is not replaced; one lean drive starts and only the request remains: **pass**. td:1098 and td:1099, with recorded breaks (the bounced tip's code fails td:1099, and the put-back as `pass` fails td:1099).
14. No INVARIANTS.md regressions: **pass**. See below.

## Invariants touched

- **No owner answer is lost** (`bot/**`): holds. An unreadable request is put back without replacing anything, and a leftover's recovery can no longer rename onto it. One narrow loss remains, and the base already had it (see Non-blocking notes 1).
- **Rules agree across agents**: holds. No prompt states the `.taken` behavior.
- **Merging stays gated**: holds.
- **Plugin paths stay portable**: holds. No prompt was edited.
- **State upgrades are never skipped**: not touched. Taken files are transient bot state.
- **LESSONS (per-user state dir)**: holds (`intake.state_dir()`).

## Test record check

- `mutation-items.sh <task checkout> origin/main` prints `at 88f191b7a0b8274b0f7bb4488f6fee7910fefb2d 46ae3d063202246a`, the same as implementer-9's Mutation checks. There is no acceptance-test report.
- All 45 printed items (td:986 through td:1135) have a row in implementer-9's table. Each row's failing `file:line` is the item's own assertion, or one inside the item's test or row.
- Bug regression at the base: recorded at td:999 and td:1135 (implementer-5, carried over).
- The unit suite with discord.py on `PYTHONPATH`, run in the review scratch: 129 tests, OK.
- Pre-existing tests: the only pre-existing edit is the `__init__` binding (td:565), which Scope requires. The only test changed in this delta is one this branch added.

## Lint

`commands.lint`: exit 0.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this step was skipped.

## Non-blocking notes

1. A loss is still possible when both the read and the put-back fail.
   - The put-back fails when a newer request landed at `path` during the read (`FileExistsError`), or when the filesystem refuses `link`. The request then stays at `<path>.<own pid>.taken`.
   - A dead leftover recovered in the same sweep renames onto that name, and so does the next path take. Either one replaces the stranded request.
   - The base already stranded any unreadable request at that name, and this branch narrows the case to read failure plus a failed link. The failed put-back is logged with both paths, so the loss is not silent.
   - The implementer reported it as out of scope. A per-take unique taken name would close it; this is backlog material.
2. In `take`, `run.py:248-254` also handles a failure of `os.rename` itself, not only of the read. Then nothing was moved, so `os.link(taken, path)` fails, and the log says "not put back at <path>; it stays at <taken>" while the file is still at `path`.
   - No data is lost: `link` never replaces a file, so a stray `taken` from an earlier failed put-back survives too.
   - This needs a rename failure other than ENOENT (for example EACCES on the state dir), which is rare. Keeping the rename outside the put-back's `try` would make the log true.
3. No test distinguishes `os.link` from the rejected `os.rename` put-back. That would need a file landing at `path` mid-read. The comment at `run.py:249` names the alternative, and no criterion states the choice.
4. Carried from review-8:
   - The `take_request` docstring says it "removes ... each taken file a dead bot left of it", but an unreadable or non-regular leftover is not removed.
   - The mode-0 rows rely on running as non-root.
   - Pid reuse can make a dead bot's leftover look live.
   - An unreadable request or leftover is now logged at ERROR on every sweep (every 5 s).

## Coverage

- Reviewed in full at the tip:
  - `bot/run.py`: module docstring, `pid_running`, `leftovers`, `take`, `recover`, `take_request`, `request_loop`.
  - The test diff in `bot/tests/test_discord.py`, with the `RequestLoopTest` helpers it uses (`request`, `leftover`, `contents`, `request_files`).
  - The `docs/guide.md` sentence, which holds against the code.
- Doc claims: the new `take` docstring, the comment at `run.py:249`, and the `recover` docstring each hold against the code. The docstring's "unless a file is there now" is the `FileExistsError` case; another `link` failure is logged (note 1).
- Review checklist: Every diff (no `REPO.md`, state, or prompt change), and Bot (no Discord handler or subprocess change; the request loop is a background task, unchanged). There is no REVIEW.md.
- UI inspection: not applicable. There is no browser UI, and `commands.preview` is empty.
- Design doc: none (Milestone `none`).
- The LSP tool was not available. A grep found that `take` is called only from `take_request` and `recover`, and `take_request` only from `request_loop`.

## Verdict
verdict: APPROVE
tip: 88f191b7a0b8274b0f7bb4488f6fee7910fefb2d
