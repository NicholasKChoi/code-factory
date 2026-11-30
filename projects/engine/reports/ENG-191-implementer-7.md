# ENG-191 implementer report 7 (Rework 1)

- Ticket: ENG-191 (Bug, high risk), corrective pass for `## Rework 1` (source: reports/ENG-191-review-6.md). The one Required-fixes item is done and ticked in the ticket.
- Branch: `eng-191-take-request-crash-keeps-request`, tip `78c7dd48c1618c7c7423709dae888902c512e94f` (one commit on top of the bounced tip `6438edbbbd6d916e7bba2f5aae81e0dd02ee89a9`), base `origin/main` (`7797143`).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-191-take-request-crash-keeps-request`. `checkout.sh task` printed `reused ... 6438edb`. The checkout held no `origin/<branch>` ref before the call, so the own-commit check was skipped (common.md Checkouts, Skips). The tip was unchanged by the call.

## Files touched

- `bot/run.py`: in `take_request`, the request at the path is now taken before the leftovers are recovered. The fix text was applied verbatim: `texts = [take(path, taken), *(recover(leftover, taken) for leftover in dead)]`.
- `bot/tests/test_discord.py`: new `RequestLoopTest.test_a_request_that_cannot_be_read_leaves_the_leftovers_for_a_later_sweep`.

## Tests

- `RequestLoopTest`, run with discord.py on PYTHONPATH (`/tmp/claude-implementer-ENG-191/pylib`): 25 run, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`):
  - With discord.py: 129 run, OK.
  - Without it: 129 run, OK (skipped=52).
- Invariant the new test encodes: when the read of the path's request raises an error other than `FileNotFoundError` (a mode-0 file), every dead leftover stays at its own name. A later sweep then recovers it, so `run_loop([b], sweeps=2)` starts exactly one `("--from-answer", "--lean")` drive for a lean leftover.
- No acceptance spec was added or edited.

## Pre-existing tests edited

None in this pass. The assertions of the earlier ENG-191 tests are unchanged.

## Doc claims

No doc or comment sentence was added or changed in this pass. I reread the existing docstrings against the new order:
- The `take_request` docstring ("removes the project's drive request, if any, and each taken file a dead bot left of it, then starts one drive for them ...") states no order, so it still holds.
- The `request_loop` docstring ("A request a dead bot took but did not remove is taken with it, and the two start one drive") also still holds. Precedence does not depend on position: `next(t for t in texts if not request_lean(t))` picks any full text.

## Pinned outputs

None.

## Bug regression

- The base bug's regression record is unchanged from implementer-5: td:999 and td:1124 (the latter is now td:1134), both run at base `77971430`.
- The new rework criterion fails on the bounced tip's order. That is the break `leftoversfirst-T11` below, which restores `[*(recover(...)), take(path, taken)]`: it fails at td:1098 with `[] != [('--from-answer', '--lean')]`.
- `base-T11` (`dead = []`, the base behavior) also fails at td:1098.

## Mutation checks

`at 78c7dd48c1618c7c7423709dae888902c512e94f 1b9d02b6b7a36ca6`. The final-tip run printed the same line.

The hash differs from implementer-5's (`245377b5298c883c`), so I rebuilt the table. I re-ran every break, old and new, at the new tip, because the inserted test shifted every line from td:1090 down and the `run.py` order change could affect earlier breaks.

How the checks ran:
- Scratch: `mutate-ENG-191`, created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-191 <branch> <branch>` at `78c7dd4`. The task checkout was clean and committed, so there was nothing to copy in.
- Provisioning: the repo has no lockfile install. discord.py came from PYTHONPATH `/tmp/claude-implementer-ENG-191/pylib`. `codegen` and `acceptanceSetup` are empty.
- Breaks: each was applied by `/tmp/claude-implementer-ENG-191/mutate.py`, using `breaks.json` (the earlier set) and `breaks-rework.json` (new). Each run started one test by dotted name, then reset the file with `git checkout -- <file>` and checked it with `git diff --exit-code`.
- Cleanup: the scratch was removed with `checkout.sh remove`.

`tree-record.sh` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, both before and after. The two match.

Abbreviations:
- run = `bot/run.py` at the tip.
- td = `bot/tests/test_discord.py` at the tip.
- run:286 is now `texts = [take(path, taken), *(recover(...) for leftover in dead)]`, so `texts[0]` is the path's request.

| Item | Break | Alternative substituted (stated choice) | Failing assertion |
|---|---|---|---|
| td:986 assertion (child exit) | run:274 `dead = []` (base behavior) | base: leftovers never read | td:986 (via td:1122) |
| td:992 test (dead leftover starts once) | run:274 `dead = []` | base behavior | td:999 (both rows) |
| td:992 claimed "once" | run:258 read the leftover in place, never removed | read in place instead of claim-and-remove | td:999 (both rows) |
| td:994 row full | run:296 always `--lean` | n/a | td:999 [full row] |
| td:994 row lean | run:296 `--lean` dropped | n/a | td:999 [lean row] |
| td:999 assertion | run:274 `dead = []` | base behavior | td:999 |
| td:1002 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1002 (both rows) |
| td:1004 test (running pid left alone) | run:212 `pid_running` returns False first | every pid treated as dead | td:1020 (both rows) |
| td:1007 row own pid | run:212 `pid_running` returns False first | n/a | td:1020 [this test process] |
| td:1007 row unsignalable | run:216-217 `PermissionError` returns False | EPERM treated as dead | td:1020 [cannot signal] |
| td:1020 assertion | run:216-217 `PermissionError` returns False | n/a | td:1020 |
| td:1021 assertion | run:212 returns False, plus run:258 read in place | n/a | td:1021 (both rows) |
| td:1023 test (one full drive) | run:295 one `start_drive` per text | a drive per request | td:1031 (both rows) |
| td:1025 row leftover lean, newer full | run:290 `text = texts[-1]` | leftover always wins | td:1031 [leftover_lean=True] |
| td:1025 row leftover full, newer lean | run:290 `text = texts[0]` | newer always wins | td:1031 [leftover_lean=False] |
| td:1031 assertion | run:295 one `start_drive` per text | n/a | td:1031 |
| td:1032 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1032 (both rows) |
| td:1034 test (waiting leftover survives) | recover each leftover before `interactive_wait` (run:279) | claim before the hold check | td:1047 (both rows) |
| td:1036 row release | run:191 interactive-holder return replaced by `pass` | n/a | td:1046 [release] |
| td:1036 row yield ends | run:199 yield return replaced by `pass` | n/a | td:1046 [yield ends] |
| td:1046 assertion | run:191 `pass` | n/a | td:1046 |
| td:1047 assertion | claim before `interactive_wait` | n/a | td:1047 |
| td:1051 assertion | run:275 `if not os.path.lexists(path): return` | base early return ignores leftovers | td:1051 (both rows) |
| td:1052 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1052 (both rows) |
| td:1054 test (non-pid name skipped) | run:231-233 malformed name appended to `found` | malformed treated as leftover | td:1066 (both rows) |
| td:1056 row `abc` | run:231 drop `isascii() and isdigit()` (ValueError raised) | n/a | td:1065 [abc] |
| td:1056 row 20-digit | run:231 drop `< PID_LIMIT` (OverflowError raised) | n/a | td:1065 [20-digit] |
| td:1062 assertion (WARNING logged) | run:232 `log.warning` replaced by `pass` | n/a | td:1062 (both rows) |
| td:1065 assertion | run:231 drop `isascii() and isdigit()` | n/a | td:1065 |
| td:1066 assertion | run:231-233 malformed appended | n/a | td:1066 |
| td:1068 test (unserved left in place) | run:225 `prefix = "drive-"`, with run:230 taking the pid from the last dot segment | match any project's taken file | td:1072 |
| td:1072 assertion | same as above | n/a | td:1072 |
| td:1074 test (unreadable logged, sweep goes on) | run:259 `except FileNotFoundError` (read error propagates) | n/a | td:1087 [mode-0 file] |
| td:1076 row directory | run:255 `log.error` replaced by `raise OSError` | n/a | td:1087 [a directory] |
| td:1076 row mode-0 file | run:259 `except FileNotFoundError` | n/a | td:1087 [mode-0 file] |
| td:1084 assertion (ERROR logged) | run:255 `log.error` replaced by `pass` | n/a | td:1084 [a directory] |
| td:1087 assertion | run:259 `except FileNotFoundError` | n/a | td:1087 |
| td:1088 assertion | run:261-262 restore rename replaced by `pass` | n/a | td:1088 [mode-0 file] |
| td:1090 test (unreadable request leaves leftovers) | run:286 `[*(recover(...)), take(path, taken)]` (bounced tip's order) | recover leftovers before taking the path | td:1098 |
| td:1090 claimed "for a later sweep" | run:274 `dead = []` (base: leftovers never read) | n/a | td:1098 |
| td:1098 assertion | run:296 `--lean` dropped | n/a | td:1098 |
| td:1100 test (concurrent recoveries, one drive) | run:258 read in place, no atomic claim | read in place, no claim | td:1115 |
| td:1114 assertion (second bot ran) | run:274 `dead = []` | n/a | td:1114 |
| td:1115 assertion | run:258 read in place | n/a | td:1115 |
| td:1116 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1116 |
| td:1118 test (killed mid-recovery, later sweep takes) | run:296 `--lean` dropped | n/a | td:1127 |
| td:1118 claimed "later sweep takes" | run:296 `--lean` dropped | n/a | td:1127 |
| td:1124 assertion | run:258 `shutil.copy(leftover, taken)`, take the copy, remove the leftover | copy instead of atomic rename | td:1124 |
| td:1125 assertion | run:258 read in place | claim skipped | td:1125 |
| td:1127 assertion | run:296 `--lean` dropped | n/a | td:1127 |
| td:1128 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1128 |
| td:1130 test (dotted name) | td:565 `setattr(self, methodName, self.quiescent(body))` and td:597 `wrapped(*args, **kwargs)` (base form) | plain-function wrapper (base) | td:1134 |
| td:1134 assertion | same as above | n/a | td:1134 |

## Codegen, build, lint

- `codegen` and `build`: not set.
- `lint` (`commands.lint`, run through run.sh): exit 0.
- `git diff --stat origin/main`: only `bot/run.py`, `bot/tests/test_discord.py`, and `docs/guide.md` changed, the same as before. Nothing tool-made needed reverting.

## Invariant check

- **No owner answer is lost**: upheld, and the review's finding is closed. A path read that raises now escapes before any leftover is touched, so each leftover stays at its own name for the next sweep. The new test covers this.
- **Rules agree across agents**: no prompt was touched.
- **Merging stays gated**: no PR step was added.
- **Plugin paths stay portable**: no command or agent was edited.
- **LESSONS (per-user state dir)**: unchanged. Taken files stay in `intake.state_dir()`.

## Unverified assumptions added to the ticket

None in this pass.

## Out-of-scope findings

- `bot/run.py:286` `take_request`, a residual edge in the same area. Suppose `take(path, taken)` renames the path to this live pid's `taken` name and then the read raises a transient error (EIO, EMFILE). The request then sits at `<path>.<own pid>.taken`. On the next sweep, the path is gone and a dead leftover is recovered by renaming it onto that same `taken` name, which replaces the stuck request. The same happens on a later restart, once this pid is dead and that file is itself recovered.
  - This sequence needs a transient read failure plus a dead leftover at once.
  - The stuck file under a live pid also exists at the bounced tip, and at the base, which never reads it.
  - A fix would give each take its own unique taken name (for example, add a counter after the pid), or have `take` restore the path on a read failure. It is not in the Required-fixes checklist, so it is not done here.
- Carried from implementer-5:
  - Pid reuse can make a dead bot's leftover look live.
  - A malformed or non-regular taken file is logged on every sweep.
  - The subprocess tests trigger asyncio "slow callback" debug lines.

## Verdict
verdict: needs_review
tip: 78c7dd48c1618c7c7423709dae888902c512e94f
