# ENG-191 implementer report

- Ticket: ENG-191 (Bug, high risk), first pass (no Rework sections; Re-spec 1 scope applied).
- Branch: `eng-191-take-request-crash-keeps-request`, tip `6438edbbbd6d916e7bba2f5aae81e0dd02ee89a9`, base `origin/main` at `77971430499da012012ac60a370c769bdc17d584` (ENG-178 merged there).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-191-take-request-crash-keeps-request` (created fresh, so no own-commit check applied).

## Files touched

- `bot/run.py`: new `pid_running`, `leftovers`, `take`, `recover`; `take_request` recovers dead-pid taken files and starts one drive for them and the request; module and `request_loop`/`take_request` docstrings gain the recovery rule.
- `bot/tests/test_discord.py`: `RequestLoopTest.__init__` binds the wrapped method (`types.MethodType`), `quiescent`'s wrapper takes the instance; helpers `dead_pid`, `leftover`, `contents`, `request_files`, `other_bot`; ten new tests.
- `docs/guide.md`: one sentence in the drive request paragraph.

## Design

On each sweep `take_request` lists `<request>.<pid>.taken` files whose pid is all ASCII digits in `0 < pid < 2**31` and `os.kill(pid, 0)` raises `ProcessLookupError`. A `PermissionError` counts as live. A name that is not a pid is skipped and logged at warning level. The interactive-hold and yield checks run first, so a waiting leftover stays at its name untouched. After the checks, each dead leftover is renamed to this process's `<request>.<getpid>.taken`, then read and removed (the claim). Then the request at the path is taken the same way. One drive starts for everything read: the first text without `lean=yes` wins, otherwise the first text. The `covered` rule applies to the combined take. A leftover that is not a regular file is logged at error level and skipped. A leftover whose read fails is logged with `log.exception`, renamed back to its own name, and skipped. In both cases the sweep goes on to the project's own request and to other projects.

## Tests

- `RequestLoopTest` with discord.py on PYTHONPATH (`/tmp/claude-implementer-ENG-191/pylib`, copied from an existing local install because the sandbox has no pip): 24 run, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`) with discord.py: 128 run, OK. Without it: 128 run, OK (skipped=51).
- Invariants the new tests encode:
  - A dead bot's leftover starts its drive once, with `--lean` exactly when it has `lean=yes`, and leaves no files.
  - A live pid (the test process's own, or one that raises `PermissionError`) is left byte-identical and nothing starts.
  - A leftover plus a newer request starts one full drive in both directions, and no files remain after three sweeps.
  - A waiting leftover (interactive holder, or a yield request) survives, either byte-identical or as a request, then starts once after the hold ends.
  - A name that is not a pid (`abc`, or one past a C int) is skipped with a warning and left in place, and both projects' requests are still taken.
  - An unserved project's leftover is left in place.
  - An unreadable leftover (a directory, or a mode-0 file) is logged at error level and left at its name, and the project's own request and the other project's request are both taken.
  - Two recoveries (a second bot process run mid-read of the first) start one drive.
  - A bot killed mid-recovery leaves one leftover under its own pid, and a later sweep starts it once.
  - A `RequestLoopTest` method runs by dotted name (subprocess, exit 0).
- No acceptance spec added or edited.

## Pre-existing tests edited

- `bot/tests/test_discord.py:RequestLoopTest.__init__` and `quiescent`: the wrapper is bound as a method and takes the instance as `_self`. The ticket Scope requires this change. No assertions changed.

## Doc claims

- `bot/run.py` module docstring: "A request is renamed to <request>.<pid>.taken while it is read; one a bot that died left under that name is taken again on a later sweep." Backed by `take` (renames to `taken`, then reads), `take_request` (`taken = f"{path}.{os.getpid()}{TAKEN}"`) and `leftovers` (pid not running).
- `request_loop` docstring: "A request a dead bot took but did not remove is taken with it, and the two start one drive." Backed by `take_request`: it recovers the leftovers, then takes the path, then makes a single `start_drive` call.
- `take_request` docstring: "removes the project's drive request, if any, and each taken file a dead bot left of it, then starts one drive for them unless covered: full when any of them lacks lean=yes, else lean." Backed by `take_request` (`next((t for t in texts if not request_lean(t)), texts[0])`). A leftover that cannot be read is not removed; `recover` documents that.
- `pid_running`: "Whether pid names a running process; one this user cannot signal counts as running." Backed by `pid_running` (`PermissionError` passes through to `return True`).
- `leftovers`: "The taken files of the drive request at path whose pid is not running: requests a bot took and died before removing."
- `take`: "Renames the request at path to taken, then reads and removes it; None when it is gone."
- `recover`: "Takes a leftover as take does; one that cannot be read is logged, put back, and skipped." Backed by the `except OSError` branch with `os.rename(taken, leftover)`. A non-regular file is logged and skipped without being moved.
- `PID_LIMIT` comment: "os.kill raises OverflowError past a C int." Backed by the `nolimit` break below: dropping the bound let the 20-digit row raise out of the sweep.
- `take_request` comment: "A leftover is renamed to this pid's name too, so two bots recovering it cannot both read it." Backed by the `inplace-T8` break.
- Test comment in `__init__`: "Bound, so the loader resolving a dotted Class.method name accepts the instance." Backed by `unittest/loader.py` `loadTestsFromName`: it accepts the instance only when `getattr(inst, name)` is not a plain `FunctionType`. The base run below shows the failure.
- `docs/guide.md`: "A request a bot was taking when it died is picked up again on a later sweep." Backed by `leftovers` and `take_request`. The ticket scopes out a crash after removal and before start.

## Pinned outputs

None.

## Bug regression at base

- Base SHA: `77971430499da012012ac60a370c769bdc17d584`, in scratch `regress-ENG-191` (since removed), with the branch's `bot/tests/test_discord.py` copied in.
- Leftover recovery: `PYTHONPATH=<pylib> python3 -m unittest test_discord.RequestLoopTest.test_a_leftover_of_a_dead_bot_starts_its_drive_once`, run from `bot/tests`. Both rows failed at `test_discord.py:999` (`assertEqual([s[:3] for s in self.starts], ...)`, `[] != [(...)]`): the leftover is never read.
- Dotted name: the `__init__`/`wrapped` hunk was reverted to the base form in the scratch copy, then `python3 -m unittest discover -s . -p test_discord.py -k test_a_method_runs_by_dotted_name` was run. It failed at `test_discord.py:1124` (`assertEqual(done.returncode, 0, ...)`) with the child's `TypeError: RequestLoopTest.test_an_unserved_request_is_left_alone() missing 1 required positional argument: 'self'`.

## Mutation checks

`at 6438edbbbd6d916e7bba2f5aae81e0dd02ee89a9 245377b5298c883c`. The final-tip run printed the same line, so no test file changed after the table was built.

The checks ran in scratch `mutate-ENG-191`, created with `checkout.sh scratch ... mutate-ENG-191 <branch> <branch>`. The task checkout was clean and committed, so there was nothing to copy. Provisioning: the repo has no lockfile install; discord.py came from PYTHONPATH `/tmp/claude-implementer-ENG-191/pylib`; `codegen` and `acceptanceSetup` are empty. Each break was applied by `/tmp/claude-implementer-ENG-191/mutate.py`, the one test was run by dotted name, and the file was reset with `git checkout -- <file>` followed by `git diff --exit-code`.

`tree-record.sh` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both before and after. The two match.

Abbreviations: run = `bot/run.py` at the tip; td = `bot/tests/test_discord.py`.

| Item | Break | Alternative substituted (stated choice) | Failing assertion |
|---|---|---|---|
| td:986 assertion (child exit) | run:274 `dead = []` (base behavior) | base: leftovers never read | td:986 (via td:1112) |
| td:992 test (dead leftover starts once) | run:274 `dead = []` | base behavior | td:999 |
| td:992 claimed "once" | run:258 `text = open(leftover).read()` (read in place, never removed) | read in place instead of claim-and-remove | td:999 (3 starts) |
| td:994 row full | run:296 always `--lean` | n/a | td:999 [full row] |
| td:994 row lean | run:296 `--lean` dropped | n/a | td:999 [lean row] |
| td:999 assertion | run:274 `dead = []` | base behavior | td:999 |
| td:1002 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1002 |
| td:1004 test (running pid left alone) | run:212 `pid_running` returns False first | every pid treated as dead | td:1020 |
| td:1007 row own pid | run:212 `pid_running` returns False first | n/a | td:1020 [this test process] |
| td:1007 row unsignalable | run:216-217 `PermissionError` returns False | EPERM treated as dead | td:1020 [cannot signal] |
| td:1020 assertion | run:216-217 `PermissionError` returns False | n/a | td:1020 |
| td:1021 assertion | run:212 returns False plus run:258 read in place | n/a | td:1021 (both rows) |
| td:1023 test (one full drive) | run:295 one `start_drive` per text | start a drive per request | td:1031 (both rows) |
| td:1025 row leftover lean, newer full | run:290 `text = texts[0]` | leftover always wins | td:1031 [lean=True] |
| td:1025 row leftover full, newer lean | run:290 `text = texts[-1]` | newer always wins | td:1031 [lean=False] |
| td:1031 assertion | run:290 `text = texts[0]` | n/a | td:1031 |
| td:1032 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1032 |
| td:1034 test (waiting leftover survives) | recover each leftover before `interactive_wait` (run:279) | claim before the hold check | td:1047 (both rows) |
| td:1036 row release | run:191 interactive-holder return replaced by `pass` | n/a | td:1046 [release] |
| td:1036 row yield ends | run:199 yield return replaced by `pass` | n/a | td:1046 [yield ends] |
| td:1046 assertion | run:191 `pass` | n/a | td:1046 |
| td:1047 assertion | claim before `interactive_wait` | n/a | td:1047 |
| td:1051 assertion | run:275 `if not os.path.lexists(path): return` | base early return ignores leftovers | td:1051 |
| td:1052 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1052 |
| td:1054 test (non-pid name skipped) | run:231-233 malformed name appended to `found` | malformed treated as leftover | td:1066 (both rows) |
| td:1056 row `abc` | run:231 drop `isascii() and isdigit()` (ValueError raised) | n/a | td:1065 [abc] |
| td:1056 row 20-digit | run:231 drop `< PID_LIMIT` (OverflowError raised) | n/a | td:1065 [20-digit] |
| td:1062 assertion (WARNING logged) | run:232 `log.warning` replaced by `pass` | n/a | td:1062 (both rows) |
| td:1065 assertion | run:231 drop `isascii() and isdigit()` | n/a | td:1065 |
| td:1066 assertion | run:231-233 malformed appended | n/a | td:1066 |
| td:1068 test (unserved left in place) | run:225 `prefix = "drive-"` with run:230 pid taken from the last dot segment | match any project's taken file | td:1072 |
| td:1072 assertion | same as above | n/a | td:1072 |
| td:1074 test (unreadable logged, sweep goes on) | run:259 `except FileNotFoundError` (read error propagates) | n/a | td:1087 [mode-0 file] |
| td:1076 row directory | run:255 `log.error` replaced by `raise OSError` | n/a | td:1087 [a directory] |
| td:1076 row mode-0 file | run:259 `except FileNotFoundError` | n/a | td:1087 [mode-0 file] |
| td:1084 assertion (ERROR logged) | run:255 `log.error` replaced by `pass` | n/a | td:1084 [a directory] |
| td:1087 assertion | run:259 `except FileNotFoundError` | n/a | td:1087 |
| td:1088 assertion | run:261-262 restore rename replaced by `pass` | n/a | td:1088 [mode-0 file] |
| td:1090 test (concurrent recoveries, one drive) | run:258 `text = open(leftover).read()` | read in place, no atomic claim | td:1105 |
| td:1104 assertion (second bot ran) | run:274 `dead = []` | n/a | td:1104 |
| td:1105 assertion | run:258 read in place | n/a | td:1105 |
| td:1106 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1106 |
| td:1108 test (killed mid-recovery, later sweep takes) | run:296 `--lean` dropped | n/a | td:1117 |
| td:1108 claimed "later sweep takes" | run:296 `--lean` dropped | n/a | td:1117 |
| td:1114 assertion | run:258 `shutil.copy(leftover, taken)`, take the copy, remove the leftover | copy instead of atomic rename | td:1114 |
| td:1115 assertion | run:258 read in place | claim skipped | td:1115 |
| td:1117 assertion | run:296 `--lean` dropped | n/a | td:1117 |
| td:1118 assertion | run:245 `os.remove(taken)` dropped | n/a | td:1118 |
| td:1120 test (dotted name) | td:565 `setattr(self, methodName, self.quiescent(body))` and td:597 `wrapped(*args, **kwargs)` (base form) | plain-function wrapper (base) | td:1124 |
| td:1124 assertion | same as above | n/a | td:1124 |

Assertions deleted because no break could fail them on their own:
- `assertNoLogs(ERROR)` in the dead-leftover test.
- `starts == []` in the unserved test.
- The child-starts `== []` check in the killed test.
- `"Ran 1 test"` and `"skipped"` in the dotted-name test.

## Codegen, build, lint

- `codegen` and `build`: not set.
- `lint` (`commands.lint`): exit 0. Shellcheck was present or skipped by the command's own check. `py_compile` of `bot/tests/test_discord.py`: OK.
- `git diff --stat origin/main`: only the three files above changed. No tool-made changes to revert.

## Invariant check

- **No owner answer is lost**: upheld. A drive request taken by a bot that dies between the rename and the remove is now recovered. Lean/full precedence is kept, at most one drive starts per sweep, and the waiting rule holds.
- **Rules agree across agents**: no prompt states the request's crash behavior, and none was touched.
- **Merging stays gated**: no PR step was added.
- **Plugin paths stay portable**: no command or agent was edited.
- **LESSONS (state under the per-user state dir)**: the taken files live beside the request in `intake.state_dir()`.

## Unverified assumptions added to the ticket

- `os.kill(pid, 0)` raises `PermissionError` (EPERM) for a running process the bot's user cannot signal. The fake is a patched `os.kill` in `test_a_leftover_of_a_running_process_is_left_alone`.

## Out-of-scope findings

- A dead bot's pid that the OS has reused for an unrelated live process makes its leftover look live, so it waits until that process exits. `bot/run.py` `pid_running` cannot tell a bot from another process with only a pid in the name.
- A malformed taken file is logged at warning level on every sweep (every 5 s) until someone removes it. A non-regular leftover is logged at error level on every sweep in the same way. This matches the existing every-sweep error for a request path that is a directory.
- The new subprocess-based tests call `subprocess.run` inside the event loop, which triggers asyncio debug "slow callback" lines (about 0.2 s). These are not failures.

## Verdict
verdict: needs_review
tip: 6438edbbbd6d916e7bba2f5aae81e0dd02ee89a9
