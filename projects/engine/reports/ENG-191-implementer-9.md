# ENG-191 implementer report 9 (Rework 2)

- Ticket: ENG-191 (Bug, high risk). This is the corrective pass for `## Rework 2` (source: reports/ENG-191-review-8.md). The one Required-fixes item is done and ticked in the ticket. The `(rework 2)` criterion was already present in the ticket.
- Branch: `eng-191-take-request-crash-keeps-request`, tip `88f191b7a0b8274b0f7bb4488f6fee7910fefb2d`. That is one commit on top of the bounced tip `78c7dd48`. Base is `origin/main` (`7797143`).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-191-take-request-crash-keeps-request`.
  - `checkout.sh task` printed `reused ... 78c7dd48...`.
  - The checkout held no `origin/<branch>` ref before the call, so the own-commit check was skipped (common.md Checkouts, Skips). The call did not change the tip.

## Files touched

- `bot/run.py`:
  - `take`: on an `OSError` other than `FileNotFoundError` after the rename, it puts the file back at its source name with `os.link(taken, path)` then `os.remove(taken)`, so a file already at the source is not replaced. If that put-back fails, it logs `log.exception`. Either way it re-raises the read error.
  - `recover`: its own put-back (`contextlib.suppress` + `os.rename(taken, leftover)`) is gone, because `take` now does it. The unused `contextlib` import is removed.
  - `take_request`: a failed path take is logged with `log.exception("drive request not read: %s", path)`, and the dead leftovers are still recovered in the same sweep.
- `bot/tests/test_discord.py`: the rework-1 test is renamed to `test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken`. The old name ("leaves the leftovers for a later sweep") no longer held, because the leftover is now taken in the first sweep. The test binds `path = self.request(b)`, chmods `path`, and adds `self.assertEqual(self.request_files(b), [os.path.basename(path)])` after the starts assertion, as the fix dictated.

## Tests

- `RequestLoopTest`, with discord.py on PYTHONPATH (`/tmp/claude-implementer-ENG-191/pylib`): 25 run, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`):
  - With discord.py: 129 run, OK (also re-run at the final tip).
  - Without it: 129 run, OK (skipped=52).
- What the changed test encodes:
  - A request at the path whose read raises (mode 0) stays at the path under its own name across two sweeps.
  - A dead-pid lean leftover is still recovered, and starts exactly one `("--from-answer", "--lean")` drive.
  - Only the request's own file remains (td:1098, td:1099).
- No acceptance spec was added or edited.

## Pre-existing tests edited

None outside this branch. The only test edited is the one this branch added in rework 1: it was renamed and gained the assertion the Required fix dictates.

## Doc claims

- `bot/run.py` `take` docstring: "One that cannot be read is put back at path, unless a file is there now, and the error raised."
  - True per `take`'s `except OSError` branch. `os.link` raises `FileExistsError` when the path exists, and the bare `raise` re-raises the read error.
- `bot/run.py` `take` comment: "Not os.rename, which would replace a request that landed at path meanwhile."
  - This names the rejected alternative; `os.rename` replaces its target on POSIX.
- `bot/run.py` `recover` docstring: "one that cannot be read is logged and skipped."
  - True per the `except OSError: log.exception(...); return None` branch. The put-back now happens inside `take`.

## Pinned outputs

None.

## Bug regression

- The base regression record is unchanged: td:999 and td:1135 (previously td:1134), recorded at base `7797143` by implementer-5.
- This rework's criterion fails on the bounced tip's code: break `priortip-T11` restores the `78c7dd48` `take` and `take_request`.
  - It fails at td:1099 with `[] != ['drive-....request']`: the request is replaced by the recovered leftover.
- `base-T11` (`dead = []`, the base behavior) fails at td:1098.

## Mutation checks

`at 88f191b7a0b8274b0f7bb4488f6fee7910fefb2d 46ae3d063202246a`. I ran `mutation-items.sh` again at the final tip and it printed the same line.

How the checks ran:
- Scratch: `mutate-ENG-191`, created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-191 <branch> <branch>` at `88f191b`. The task checkout was clean and committed, so there was nothing to copy in.
- Provisioning: the repo has no lockfile install. discord.py came from PYTHONPATH `/tmp/claude-implementer-ENG-191/pylib`. `codegen` and `acceptanceSetup` are empty.
- Breaks: I re-ran every break at this tip, because `run.py` changed and test lines from td:1090 down shifted.
  - Tool: `/tmp/claude-implementer-ENG-191/mutate.py` over `breaks-all-r2.json`. That is `breaks.json` without its two stale `recover` breaks, plus `breaks-r2.json` with the new and rewritten breaks.
  - Each break ran one test by dotted name, then reset with `git checkout -- <file>` and `git diff --exit-code`.
  - All 48 breaks failed, each on the line shown.
- Cleanup: the scratch was removed with `checkout.sh remove`.

`tree-record.sh` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, both before and after. The two match.

Abbreviations: run = `bot/run.py` at the tip; td = `bot/tests/test_discord.py` at the tip.

| Item | Break | Alternative substituted (stated choice) | Failing assertion |
|---|---|---|---|
| td:986 assertion (child exit) | run `take_request` `dead = []` (base) | base: leftovers never read | td:986 (via td:1123) |
| td:992 test (dead leftover starts once) | `dead = []` | base behavior | td:999 (both rows) |
| td:992 claimed "once" | `recover` reads the leftover in place, never removed | read in place instead of claim-and-remove | td:999 (both rows) |
| td:994 row full | always `--lean` | n/a | td:999 [full] |
| td:994 row lean | `--lean` dropped | n/a | td:999 [lean] |
| td:999 assertion | `dead = []` | base behavior | td:999 |
| td:1002 assertion | `take` `os.remove(taken)` dropped | n/a | td:1002 (both rows) |
| td:1004 test (running pid left alone) | `pid_running` returns False first | every pid treated as dead | td:1020 (both rows) |
| td:1007 row own pid | `pid_running` returns False first | n/a | td:1020 [this test process] |
| td:1007 row unsignalable | `PermissionError` returns False | EPERM treated as dead | td:1020 [cannot signal] |
| td:1020 assertion | `PermissionError` returns False | n/a | td:1020 |
| td:1021 assertion | `pid_running` False, plus read in place | n/a | td:1021 (both rows) |
| td:1023 test (one full drive) | one `start_drive` per text | a drive per request | td:1031 (both rows) |
| td:1025 row leftover lean, newer full | `text = texts[-1]` | leftover always wins | td:1031 [leftover_lean=True] |
| td:1025 row leftover full, newer lean | `text = texts[0]` | newer always wins | td:1031 [leftover_lean=False] |
| td:1031 assertion | one `start_drive` per text | n/a | td:1031 |
| td:1032 assertion | `os.remove(taken)` dropped | n/a | td:1032 (both rows) |
| td:1034 test (waiting leftover survives) | recover leftovers before `interactive_wait` | claim before the hold check | td:1047 (both rows) |
| td:1036 row release | interactive-holder return replaced by `pass` | n/a | td:1046 [release] |
| td:1036 row yield ends | yield return replaced by `pass` | n/a | td:1046 [yield ends] |
| td:1046 assertion | interactive-holder `pass` | n/a | td:1046 |
| td:1047 assertion | claim before `interactive_wait` | n/a | td:1047 |
| td:1051 assertion | early return `if not os.path.lexists(path)` | base early return ignores leftovers | td:1051 (both rows) |
| td:1052 assertion | `os.remove(taken)` dropped | n/a | td:1052 (both rows) |
| td:1054 test (non-pid name skipped) | malformed name appended to `found` | malformed treated as leftover | td:1066 (both rows) |
| td:1056 row `abc` | drop `isascii() and isdigit()` | n/a | td:1065 [abc] |
| td:1056 row 20-digit | drop `< PID_LIMIT` | n/a | td:1065 [20-digit] |
| td:1062 assertion (WARNING logged) | `log.warning` replaced by `pass` | n/a | td:1062 (both rows) |
| td:1065 assertion | drop `isascii() and isdigit()` | n/a | td:1065 |
| td:1066 assertion | malformed appended | n/a | td:1066 |
| td:1068 test (unserved left in place) | prefix `drive-`, pid taken from the last dot segment | match any project's taken file | td:1072 |
| td:1072 assertion | same as above | n/a | td:1072 |
| td:1074 test (unreadable logged, sweep goes on) | `recover` `except FileNotFoundError` (read error propagates) | n/a | td:1087 [mode-0 file] |
| td:1076 row directory | `log.error` replaced by `raise OSError` | n/a | td:1087 [a directory] |
| td:1076 row mode-0 file | `recover` `except FileNotFoundError` | n/a | td:1087 [mode-0 file] |
| td:1084 assertion (ERROR logged) | `log.error` replaced by `pass` | n/a | td:1084 [a directory] |
| td:1087 assertion | `recover` `except FileNotFoundError` | n/a | td:1087 |
| td:1088 assertion | `take` put-back (`os.link` + `os.remove`) replaced by `pass` | n/a | td:1088 [mode-0 file] |
| td:1090 test (unreadable request stays, leftovers still taken) | bounced tip's `take` (no put-back) and `take_request` (no try) | the prior tip | td:1099 |
| td:1090 claimed "stays at its path" | `take` put-back replaced by `pass` | n/a | td:1099 |
| td:1090 claimed "leftovers are still taken" | `take_request` try removed (path read error escapes before recovery) | stop the sweep on a path read error | td:1098 |
| td:1098 assertion | `--lean` dropped; also `dead = []` (base) | n/a | td:1098 (both breaks) |
| td:1099 assertion | `take` put-back replaced by `pass` | n/a | td:1099 |
| td:1101 test (concurrent recoveries, one drive) | `recover` reads in place, no atomic claim | read in place, no claim | td:1116 |
| td:1115 assertion (second bot ran) | `dead = []` | n/a | td:1115 |
| td:1116 assertion | read in place | n/a | td:1116 |
| td:1117 assertion | `os.remove(taken)` dropped | n/a | td:1117 |
| td:1119 test (killed mid-recovery, later sweep takes) | `--lean` dropped | n/a | td:1128 |
| td:1119 claimed "later sweep takes" | `--lean` dropped | n/a | td:1128 |
| td:1125 assertion | `shutil.copy(leftover, taken)`, take the copy, remove the leftover | copy instead of atomic rename | td:1125 |
| td:1126 assertion | read in place | claim skipped | td:1126 |
| td:1128 assertion | `--lean` dropped | n/a | td:1128 |
| td:1129 assertion | `os.remove(taken)` dropped | n/a | td:1129 |
| td:1131 test (dotted name) | `__init__` `setattr(self, methodName, self.quiescent(body))` with plain `wrapped(*args, **kwargs)` (base form) | plain-function wrapper (base) | td:1135 |
| td:1135 assertion | same as above | n/a | td:1135 |

The `os.rename` put-back (which replaces the target) is not a stated choice of any test name or criterion, so it has no row. The new test has no file at the path when the put-back runs, so the test does not tell `os.link` from `os.rename`.

## Codegen, build, lint

- `codegen` and `build`: not set.
- `lint` (`commands.lint` through run.sh): exit 0.
- `git diff --stat origin/main`: only `bot/run.py`, `bot/tests/test_discord.py`, and `docs/guide.md` changed. Nothing tool-made needed reverting.

## Invariant check

- **No owner answer is lost**: upheld for the reviewed case. An unreadable request at the path is linked back under its own name and is never renamed onto by a recovered leftover. The changed test covers this. One residual edge remains; see Out-of-scope findings.
- **Rules agree across agents**: no prompt was touched.
- **Merging stays gated**: no PR step was added.
- **Plugin paths stay portable**: no command or agent was edited.
- **LESSONS (per-user state dir)**: unchanged.

## Unverified assumptions added to the ticket

None. `os.link` failing with `FileExistsError` on an existing target is standard POSIX behavior, and no test fakes it.

## Out-of-scope findings

- `bot/run.py` `take`/`take_request`: a residual edge in the same area.
  - Scenario: the path read fails and the put-back fails too. That happens if a newer request landed at the path during the read (`FileExistsError`), or if `os.link` is unsupported.
  - The request then stays at `<path>.<own pid>.taken`. Recovering a dead leftover in the same sweep renames it onto that name and replaces it. The failed put-back is logged with the path, so the loss is not silent.
  - A per-take unique taken name (pid plus a counter), or skipping recovery while `taken` exists, would close it. This was not in the checklist.
- An unreadable request at the path is now logged at ERROR on every sweep (every 5 s) until it is fixed or removed.
- Carried from earlier passes: pid reuse can make a dead bot's leftover look live; a malformed or non-regular taken file is logged on every sweep.

## Verdict
verdict: needs_review
tip: 88f191b7a0b8274b0f7bb4488f6fee7910fefb2d
