# ENG-265 implementer report

- Ticket: ENG-265 (Feature, risk high), `scripts/plugin.py` `script_cmd` and the switch of every Python, bot, and hook caller.
- Branch: `eng-265-script-resolver`, one commit on `origin/main` (42dbe68).
- Tip: `8b88615810aafc0f310047582821adadfd026097`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-265-script-resolver`
- First pass: no checkout existed before the `checkout.sh task` call, so the own-commit check was skipped (common.md Checkouts, Skips).

## Files touched

- `scripts/plugin.py` (new): `RENAMES`, `script_cmd(name, *args)`, and the private `exec` command form (`_main`). The header states the contract.
- `scripts/gate.py`: new `run_script(name, *args)` (resolves, maps a missing script to `(1, "", "no script named <name>")` like `run`'s OSError path) and `printed(name)` (literal `python3`/`bash` plus the quoted path). All 9 `run("bash", script("X.sh"), ...)` calls and the `merge` and `checks-evidence` printed strings switched. `script()` is kept for the `.py`-only callees (gate.py, model.py, rework.py).
- `scripts/rebases.py`: `run_script` with timeout. pr, checkout, graph, and babysit-start switched. `rebase_sh(r, args)` now takes the args after the script path. The head-not-recorded match is `rebase\.(?:sh|py): head of`.
- `scripts/run-pass.py`: `Pass.bash` becomes `Pass.script(name, *args, check=True)`, which passes `what=f"{name}.sh"`. A missing script gives `DriverError("<name>.sh exit 127: ...")`, or a 127 `CompletedProcess` when `check=False`. The old path helper is renamed `Pass.script_path` for the two `ticket-lint.py` calls. `batch-risk` goes through `self.script`. The `ci-wait` Popen takes `plugin.script_cmd`. (The class is `Pass`; the ticket calls it `Driver`.)
- `scripts/control.py`: lock status and graph list go through `script_cmd`, and a missing script maps to the existing `Failed`. The drive-loop and question-bot strings are `shlex.join(script_cmd(...))`. `PLUGIN/scripts` is added to `sys.path`.
- `scripts/design-ahead.py`: `lane_holder` calls `script_cmd("lock", ...)`, and a missing script raises `Failure("lock.sh status failed: ...")`. `HERE` is added to `sys.path`.
- `scripts/drive-end.py`: `live_locks` calls `script_cmd`. `FileNotFoundError` becomes `DriveEndError("lock.sh status <p> failed: ...")`. `NOT_RUN` accepts `next\.(?:sh|py) pick`. `PLUGIN/scripts` is added to `sys.path`.
- `scripts/driver-handoff.py`: the `GRAPH_SH` constant is removed. `row_status` calls `script_cmd("graph", ...)`, and a missing script maps to its `Fail`.
- `scripts/link.py`: `code_repo` calls `script_cmd`, and a missing script gives `no_url` as before.
- `scripts/next.py`: `discovery due` calls `script_cmd`, and a missing script counts as `127`, as `tool()` already does.
- `scripts/reconcile.py`: `fetch_tip` and `graph_sh` call `script_cmd` inside their existing OSError handling.
- `scripts/refresh.py`, `scripts/rework.py`, `scripts/automerge.py`: their single graph or stale-body call uses `script_cmd`, and a missing script maps to their existing errors.
- `scripts/babysit.py`, `scripts/open-pr.py`: `Ctx.printed(name)` builds the printed command strings (4 in babysit, 2 in open-pr). `Ctx.script` is kept for the callers' own `.py` path.
- `scripts/retro-gather.sh`: the embedded Python imports `plugin` and runs `plugin.script_cmd("pr-comments", ...)`.
- `bot/run.py`: `DRIVE` and `LOCK` are removed. Added a module-level `SCRIPTS_DIR` (abspath) and `plugin_cmd(name, *args)`, which reads `SCRIPTS_DIR` at each call. `start_drive` is still detached (own session, log output). `lock_sh` keeps its pipes and `LOCK_READ_TIMEOUT`.
- `hooks/register.ts`: `scriptCmd(root, name)` returns `['python3', '<root>/scripts/plugin.py', 'exec', name]`. The six argv's (code-repo, locate, lock renew/status/end, question-bot status) use it and keep their `timeoutMs` and exit handling. The thrown error is now `lock status failed`. The header's `lock.sh` mentions stay.
- Tests:
  - `tests/acceptance/test_plugin.py` (new).
  - `tests/acceptance/test_plugin_callers.py` (new).
  - New cases in `test_run_pass.py`, `test_rebases.py`, `test_retro_gather.py`, `bot/tests/test_discord.py`, and new rows in `test_drive_end.py`.
  - Setup-only edits, listed below.

Deviation: the ticket names `scriptCmd(name)`. The hook's `session.end` handler gets its root from its own `$.plugin.root`, so the module-level helper takes the root as its first argument. The argv it returns is what the ticket states.

For the designer: the M7 design's hook line (`fs.existsSync` per call in the hook) describes the mechanism re-spec 2 rejected. The hook now delegates to `plugin.py exec`.

## Tests run

All counts are at the final tip except where noted.

- `scripts/test-parallel.sh` (full acceptance suite): 96/96 modules passed (166 s). It was run at e76a790. The only production change after that is the removal of a no-op `sys.stdout.flush()` in `plugin.py`, after which `test_plugin` and `test_plugin_callers` were re-run: 8 tests OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests OK, 66 skipped, because `discord.py` is not installed locally (REPO.md Tooling gaps). `test_discord.py` runs only in CI.
- To exercise `test_discord.py` locally anyway, I ran it with a `MagicMock` standing in for the `discord` package. The runner is `/tmp/implementer-ENG-265/run_discord.py`, a scratch file, not committed.
  - The new `PluginCmdTest` (3 tests) passes.
  - The edited `DriveHookTest`, `BootDriveTest`, and `RequestLoopTest` pass.
  - The whole module under that runner shows 32 failures. The base (42dbe68) shows the same 32: their subprocess bot imports the real `discord`, which is absent. No new failure.
- Invariants the tests encode:
  - The resolver picks `.py` over `.sh`. It decides at each call, never at import or per name.
  - A directory is not a file. A symlink to a file counts. `run` resolves through `RENAMES`.
  - The path stays logical under a symlinked root.
  - `exec` replaces itself: same pid, the callee's stdout and exit code, 127 and 2 exits.
  - Every caller in the Scope table reaches a `.py`-only callee with its own argv and gets its normal result. With both files present, it runs the `.py`.
  - Printed commands start with the literal interpreter word of the file that exists.
  - Run-pass names a failing callee `<name>.sh`.
  - Both `next.py pick` and `rebase.py: head of` lines parse.
  - The bot resolves `SCRIPTS_DIR` per launch. `start_drive` is detached and `lock_sh` is not.
- Acceptance spec files added or edited, each run alone (`acceptanceSetup` is empty):
  - `tests/acceptance/test_plugin.py`: `PYTHONPATH=tests/acceptance timeout 300 python3 -m unittest test_plugin`, 5 OK.
  - `tests/acceptance/test_plugin_callers.py`: `PYTHONPATH=tests/acceptance timeout 300 python3 -m unittest test_plugin_callers`, 3 OK (31 caller rows × 2 forms, 8 printed rows × 2 forms, control × 2).
  - `test_run_pass.py`, `test_rebases.py`, `test_retro_gather.py`, `test_drive_end.py`, `test_drive_end_sweep.py`, `test_take_request.py`: each `PYTHONPATH=tests/acceptance timeout 300 python3 -m unittest <module>`, all OK. They also passed in the full run.
  - The `hooks/register.ts` wiring has no harness (criterion 11). Review reads it.

## Pre-existing tests edited

All edits are to setup only, and every assertion is kept. Allowed by Scope "Tests", bullets 2 and 3: tests that copy a caller copy the resolver; every `run.DRIVE`/`run.LOCK` use moves to `run.SCRIPTS_DIR`; any other broken test changes only its setup.

- `tests/acceptance/test_drive_end.py:DriveEndCase.plugin_copy`: also copies `plugin.py`.
- `tests/acceptance/test_drive_end.py:load_module_at`: pops `sys.modules["plugin"]` before loading a copy. Otherwise the copy reuses the resolver of an earlier copy or of the real dir. Without this, `test_summarizing_several_logs_with_one_reader_reads_the_lock_once` failed in the full suite.
- `tests/acceptance/test_drive_end.py:ClassifyTest.test_class_and_reason_come_from_the_matching_line`: two new rows (`wait from next.py`, `drained from next.py`) for criterion 7. No existing row changed.
- `tests/acceptance/test_retro_gather.py:RetroCase.setUp`: copies `plugin.py` as well.
- `tests/acceptance/test_drive_end_sweep.py`:
  - `DRIVER`: `run.SCRIPTS_DIR = dirname(cfg["drive"])`; `lock()` takes its argv from `run.plugin_cmd("lock", ...)`.
  - `SweepCase.setUp`: the stub is `<root>/scripts/drive-loop.sh`, beside copies of the real `lock.sh` and `code-repo.sh`.
- `tests/acceptance/test_take_request.py`:
  - `DRIVER`: `run.SCRIPTS_DIR = dirname(drive)`.
  - `TakeCase.setUp`: the same scripts dir layout as above.
- `bot/tests/test_discord.py`:
  - New helper `scripts_dir(parent, drive_loop)`.
  - `DriveHookTest`, `BootDriveTest`, and `RequestLoopTest` setUp/tearDown swap `run.SCRIPTS_DIR` instead of `run.DRIVE`.
  - `RequestLoopTest.test_a_failed_lock_read_does_not_hold_the_request_back`: its lock stub is now `lock-stub/lock.sh`, beside a copy of the drive stub, under `mock.patch.object(run, "SCRIPTS_DIR", ...)`.
  - `LOCK_SH` stays.

## Doc claims

- `scripts/plugin.py` header:
  - "Resolves a plugin script's base name to the argv that runs it, whichever of `.py` or `.sh` exists." Made true by `script_cmd`.
  - "RENAMES = {"run": "run-command"} / Base names whose `.py` has another name (`run.py` would shadow bot/run.py)." Made true by `RENAMES` and the `RENAMES.get` in `script_cmd`.
  - "The scripts dir is this file's directory taken with os.path.abspath (never resolved through symlinks, ...)." Made true by `_scripts_dir`.
  - The three-case table and "A symlink to a file counts as a file; a directory does not." Made true by `script_cmd`'s `os.path.isfile` checks.
  - "Resolves script_cmd(name, *args) at that run and replaces this process with it (os.execvp: the callee keeps the pid, and its stdout, stderr, and exit code are the caller's)." Made true by `_main`'s `os.execvp`.
  - "Exit: the callee's own; 127 with one stderr line naming <name> when neither file exists; 2 with a usage line on stderr when the subcommand is not `exec` or <name> is missing." Made true by `_main`.
- `bot/run.py:plugin_cmd` docstring: "The argv that runs scripts/<name>.py under this interpreter, else scripts/<name>.sh under bash, checked at each call; FileNotFoundError(name) when neither is a file." Made true by `plugin_cmd`, which reads the global `SCRIPTS_DIR` at each call.
- `hooks/register.ts:scriptCmd` comment: "plugin.py, not this hook, picks <name>.py or <name>.sh at each run: no test runner here runs TypeScript, and plugin.py's choice is tested." Made true by `scriptCmd` (returns `plugin.py exec <name>`) and `tests/acceptance/test_plugin.py:ExecTest`.
- Test docstrings in `test_plugin.py` and `test_plugin_callers.py` describe their own fixtures (`PluginCopyCase.copy`, `CallerTest.fake_plugin`, `PrintedTest.plugin_with`).

## Pinned outputs

None. Every expected value is the stub's canned output passed through the caller's own parsing.

## Mutation checks

`at 8b88615810aafc0f310047582821adadfd026097 19e8bcc3a75d480e`

How the checks ran:

- Scratch `mutate-ENG-265`, created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-265 eng-265-script-resolver eng-265-script-resolver` at 5f22566. One test-only sync commit there copied the task's `tests/acceptance/test_rebases.py` (e76a790); after it, `git ls-tree` of the two trees matched.
- The final tip 8b88615 differs from that tree only by the removal of the no-op `sys.stdout.flush()` line in `plugin.py`. No break touches that line, and no test file changed after it.
- Provisioning: none needed. The code is stdlib only, there is no lockfile install, and `codegen` is empty.
- Bot breaks ran with `/tmp/implementer-ENG-265/run_discord.py`, the mock-discord runner described above. Each break was reset with `git checkout HEAD -- <file>`, followed by `git diff --exit-code` (clean after every break).
- `tree-record.sh` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, both before the scratch was created and after it was removed. The two match.

| item | break (file:line, change) | alternative | failing assertion |
|------|---------------------------|-------------|-------------------|
| bot/tests/test_discord.py:470 | bot/run.py:119 drop `start_new_session=True` | | bot/tests/test_discord.py:473 |
| claim bot/tests/test_discord.py:470 runs the sh | bot/run.py:106 `["bash", "-n", sh, ...]` (sh never runs) | | bot/tests/test_discord.py:473 |
| claim bot/tests/test_discord.py:470 then the py added beside it | bot/run.py:101-106 check `.sh` before `.py` | `.sh` preferred | bot/tests/test_discord.py:476 |
| claim bot/tests/test_discord.py:470 detached | bot/run.py:119 drop `start_new_session=True` | launch attached | bot/tests/test_discord.py:473 |
| bot/tests/test_discord.py:473 | bot/run.py:119 drop `start_new_session=True` | | bot/tests/test_discord.py:473 |
| bot/tests/test_discord.py:476 | bot/run.py:101-106 check `.sh` first | | bot/tests/test_discord.py:476 |
| bot/tests/test_discord.py:484 | bot/run.py:119 `stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL` | | bot/tests/test_discord.py:484 |
| bot/tests/test_discord.py:486 | bot/run.py:199 drop `.strip()` on stderr | | bot/tests/test_discord.py:488 |
| claim bot/tests/test_discord.py:486 returns the sh | bot/run.py:199 drop `.strip()` on stderr | | bot/tests/test_discord.py:488 |
| claim bot/tests/test_discord.py:486 then the py added beside it | bot/run.py:101-106 check `.sh` first | `.sh` preferred | bot/tests/test_discord.py:491 |
| bot/tests/test_discord.py:488 | bot/run.py:199 drop `.strip()` | | bot/tests/test_discord.py:488 |
| bot/tests/test_discord.py:489 | bot/run.py:192 add `start_new_session=True` to `lock_sh` | | bot/tests/test_discord.py:489 |
| bot/tests/test_discord.py:491 | bot/run.py:101-106 check `.sh` first | | bot/tests/test_discord.py:491 |
| bot/tests/test_discord.py:492 | bot/run.py:103 `[sys.executable, py, *args[1:]]` | | bot/tests/test_discord.py:492 |
| bot/tests/test_discord.py:494 | bot/run.py:107 `return ["bash", sh, *args]` instead of raising | | bot/tests/test_discord.py:497 |
| claim bot/tests/test_discord.py:494 a launch that finds no file raises | bot/run.py:107 `return ["bash", sh, *args]` | | bot/tests/test_discord.py:497 |
| claim bot/tests/test_discord.py:494 a directory counting as none | bot/run.py:102 `os.path.exists(py)` | exists, not isfile | bot/tests/test_discord.py:497 |
| bot/tests/test_discord.py:497 | bot/run.py:107 `return ["bash", sh, *args]` (both subtests) | | bot/tests/test_discord.py:497 |
| bot/tests/test_discord.py:1081 | bot/run.py:98 `def plugin_cmd(name, *args, SCRIPTS_DIR=SCRIPTS_DIR)` | dir captured as a default argument | bot/tests/test_discord.py:1081 |
| tests/acceptance/test_plugin.py:47 | scripts/plugin.py:39-44 check `.sh` before `.py` | | tests/acceptance/test_plugin.py:81 |
| claim tests/acceptance/test_plugin.py:47 each file set resolves to its argv | scripts/plugin.py:39-44 check `.sh` first (rows x.py+x.sh, link, run-command fail) | `.sh` preferred | tests/acceptance/test_plugin.py:81 |
| tests/acceptance/test_plugin.py:64 | scripts/plugin.py:40 `os.path.exists(py)` (row dir:x.py) | | tests/acceptance/test_plugin.py:81 |
| tests/acceptance/test_plugin.py:77 | scripts/plugin.py:45 `return []` | | tests/acceptance/test_plugin.py:77 |
| tests/acceptance/test_plugin.py:79 | scripts/plugin.py:45 `FileNotFoundError(name + ".sh")` | | tests/acceptance/test_plugin.py:79 |
| tests/acceptance/test_plugin.py:81 | scripts/plugin.py:39 `name + ".py"` (rename ignored; rows run-command.py and run.py fail) | | tests/acceptance/test_plugin.py:81 |
| tests/acceptance/test_plugin.py:84 | scripts/plugin.py:38 cache each name's result in a module dict | | tests/acceptance/test_plugin.py:91 |
| claim tests/acceptance/test_plugin.py:84 the answer follows the files at each call | scripts/plugin.py:38 cache per name (`_CACHE`) | resolve once per name | tests/acceptance/test_plugin.py:91 |
| tests/acceptance/test_plugin.py:86 | scripts/plugin.py:45 `return []` | | tests/acceptance/test_plugin.py:86 |
| tests/acceptance/test_plugin.py:89 | scripts/plugin.py:44 `["sh", sh, *args]` | | tests/acceptance/test_plugin.py:89 |
| tests/acceptance/test_plugin.py:91 | scripts/plugin.py:38 per-name cache | | tests/acceptance/test_plugin.py:91 |
| tests/acceptance/test_plugin.py:93 | scripts/plugin.py:40 `isfile(py) or py in _SEEN` (remembers a seen .py) | | tests/acceptance/test_plugin.py:93 |
| tests/acceptance/test_plugin.py:95 | scripts/plugin.py:43 `isfile(sh) or sh in _SEEN` (remembers a seen .sh) | | tests/acceptance/test_plugin.py:95 |
| tests/acceptance/test_plugin.py:98 | scripts/plugin.py:34 `os.path.realpath(__file__)` | | tests/acceptance/test_plugin.py:105 |
| claim tests/acceptance/test_plugin.py:98 a symlinked plugin root keeps the symlink path | scripts/plugin.py:34 `os.path.realpath(__file__)` | realpath, not abspath | tests/acceptance/test_plugin.py:105 |
| tests/acceptance/test_plugin.py:105 | scripts/plugin.py:34 `os.path.realpath(__file__)` | | tests/acceptance/test_plugin.py:105 |
| tests/acceptance/test_plugin.py:115 | scripts/plugin.py:57 `return subprocess.run(cmd).returncode` | | tests/acceptance/test_plugin.py:118 |
| claim tests/acceptance/test_plugin.py:115 runs the file present at each run | scripts/plugin.py:39-44 check `.sh` first | `.sh` preferred | tests/acceptance/test_plugin.py:121 |
| claim tests/acceptance/test_plugin.py:115 in place of itself | scripts/plugin.py:57 `return subprocess.run(cmd).returncode` | child process, not exec | tests/acceptance/test_plugin.py:118 |
| tests/acceptance/test_plugin.py:118 | scripts/plugin.py:57 `subprocess.run` child | | tests/acceptance/test_plugin.py:118 |
| tests/acceptance/test_plugin.py:121 | scripts/plugin.py:57 `os.execvp("bash", ["bash", *cmd[1:]])` | always bash | tests/acceptance/test_plugin.py:121 |
| tests/acceptance/test_plugin.py:125 | scripts/plugin.py:56 `return 1` | | tests/acceptance/test_plugin.py:125 |
| tests/acceptance/test_plugin.py:126 | scripts/plugin.py:55 message ends with an extra `\n` (two lines) | | tests/acceptance/test_plugin.py:126 |
| tests/acceptance/test_plugin.py:127 | scripts/plugin.py:55 `"plugin.py: no such script"` | | tests/acceptance/test_plugin.py:127 |
| tests/acceptance/test_plugin.py:129 | scripts/plugin.py:51 `return 1` | | tests/acceptance/test_plugin.py:134 |
| claim tests/acceptance/test_plugin.py:129 a bad call exits 2 | scripts/plugin.py:51 `return 1` | | tests/acceptance/test_plugin.py:134 |
| claim tests/acceptance/test_plugin.py:129 with usage | scripts/plugin.py:30 `_USAGE = "plugin.py exec ..."` | | tests/acceptance/test_plugin.py:135 |
| tests/acceptance/test_plugin.py:132 | scripts/plugin.py:49 drop `argv[0] != "exec" or` (row `run stubx`) | | tests/acceptance/test_plugin.py:134 |
| tests/acceptance/test_plugin.py:134 | scripts/plugin.py:51 `return 1` | | tests/acceptance/test_plugin.py:134 |
| tests/acceptance/test_plugin.py:135 | scripts/plugin.py:30 usage text without `usage: ` | | tests/acceptance/test_plugin.py:135 |
| tests/acceptance/test_plugin_callers.py:120 | scripts/rework.py:317 `if p.returncode == 0:` (raises on success) | | tests/acceptance/test_plugin_callers.py:120 |
| tests/acceptance/test_plugin_callers.py:252 | the 15 caller files checked out at origin/main (base behavior) | | tests/acceptance/test_plugin_callers.py:262 |
| claim tests/acceptance/test_plugin_callers.py:252 from a py alone | callers at origin/main (every both=False row fails) | literal `bash <name>.sh` | tests/acceptance/test_plugin_callers.py:262 |
| claim tests/acceptance/test_plugin_callers.py:252 beside its sh | scripts/plugin.py:39-44 check `.sh` first (every both=True row fails, none of both=False) | `.sh` preferred | tests/acceptance/test_plugin_callers.py:262 |
| tests/acceptance/test_plugin_callers.py:257 | callers at origin/main: all 62 subtests fail | | tests/acceptance/test_plugin_callers.py:262 |
| tests/acceptance/test_plugin_callers.py:262 | scripts/gate.py:219 `self.graph_path, tid, "set",` | | tests/acceptance/test_plugin_callers.py:262 |
| tests/acceptance/test_plugin_callers.py:263 | scripts/gate.py:238 `return code, err` | | tests/acceptance/test_plugin_callers.py:263 |
| tests/acceptance/test_plugin_callers.py:301 | scripts/gate.py:134 `(cmd[0], shlex.quote(cmd[1]))` | | tests/acceptance/test_plugin_callers.py:310 |
| claim tests/acceptance/test_plugin_callers.py:301 starts with the word for the file that exists | scripts/gate.py:134 print `cmd[0]` | `sys.executable` as the word | tests/acceptance/test_plugin_callers.py:310 |
| tests/acceptance/test_plugin_callers.py:306 | gate.py, babysit.py, open-pr.py at origin/main (all 8 py rows fail) | | tests/acceptance/test_plugin_callers.py:310 |
| tests/acceptance/test_plugin_callers.py:310 | scripts/gate.py:134 print `cmd[0]` | | tests/acceptance/test_plugin_callers.py:310 |
| tests/acceptance/test_plugin_callers.py:312 | scripts/control.py:126 base literal `bash .../drive-loop.sh` string | | tests/acceptance/test_plugin_callers.py:320 |
| claim tests/acceptance/test_plugin_callers.py:312 the resolved drive-loop command | scripts/control.py:126 base literal string | literal `bash <name>.sh` | tests/acceptance/test_plugin_callers.py:320 |
| claim tests/acceptance/test_plugin_callers.py:312 the resolved question-bot command | scripts/control.py:133 base literal string | literal `bash <name>.sh` | tests/acceptance/test_plugin_callers.py:321 |
| tests/acceptance/test_plugin_callers.py:316 | scripts/control.py:126 base literal (form=py row) | | tests/acceptance/test_plugin_callers.py:320 |
| tests/acceptance/test_plugin_callers.py:320 | scripts/control.py:126 base literal | | tests/acceptance/test_plugin_callers.py:320 |
| tests/acceptance/test_plugin_callers.py:321 | scripts/control.py:133 base literal | | tests/acceptance/test_plugin_callers.py:321 |
| tests/acceptance/test_rebases.py:152 | scripts/rebases.py:450 `rebase\.sh: head` (base) | | tests/acceptance/test_rebases.py:159 |
| claim tests/acceptance/test_rebases.py:152 a line of the .sh name | scripts/rebases.py:450 `rebase\.py: head` (fails subtest rebase.sh) | `.py` only | tests/acceptance/test_rebases.py:159 |
| claim tests/acceptance/test_rebases.py:152 a line of the .py name | scripts/rebases.py:450 `rebase\.sh: head` (fails subtest rebase.py) | `.sh` only | tests/acceptance/test_rebases.py:159 |
| claim tests/acceptance/test_rebases.py:152 records the pushed head | scripts/rebases.py:246 `entry["head"] = sha` | | tests/acceptance/test_rebases.py:159 |
| tests/acceptance/test_rebases.py:154 | scripts/rebases.py:450 `rebase\.sh: head` (subtest rebase.py) | | tests/acceptance/test_rebases.py:159 |
| tests/acceptance/test_rebases.py:159 | scripts/rebases.py:623 `run_script("babysit-starts", ...)` | | tests/acceptance/test_rebases.py:159 |
| tests/acceptance/test_retro_gather.py:449 | scripts/retro-gather.sh at origin/main (literal `bash pr-comments.sh`) | | tests/acceptance/test_retro_gather.py:458 |
| claim tests/acceptance/test_retro_gather.py:449 a pr-comments py alone runs | retro-gather.sh at origin/main | literal `.sh` | tests/acceptance/test_retro_gather.py:458 |
| claim tests/acceptance/test_retro_gather.py:449 its output is the source | scripts/retro-gather.sh:445 run the callee, then `return ""` | | tests/acceptance/test_retro_gather.py:459 |
| tests/acceptance/test_retro_gather.py:458 | scripts/retro-gather.sh:445 pass `slug` instead of `host/slug` | | tests/acceptance/test_retro_gather.py:458 |
| tests/acceptance/test_retro_gather.py:459 | scripts/retro-gather.sh:445 drop the callee's output | | tests/acceptance/test_retro_gather.py:459 |
| tests/acceptance/test_run_pass.py:992 | scripts/run-pass.py:249 `what=os.path.basename(cmd[1])` | | tests/acceptance/test_run_pass.py:1002 |
| claim tests/acceptance/test_run_pass.py:992 a failed py callee is named by its sh name | scripts/run-pass.py:249 `what=os.path.basename(cmd[1])` (and, separately, `what` unset) | name from the resolved file | tests/acceptance/test_run_pass.py:1002 |
| tests/acceptance/test_run_pass.py:995 | scripts/run-pass.py:249 `what=os.path.basename(cmd[1])` (both subtests) | | tests/acceptance/test_run_pass.py:1002 |
| tests/acceptance/test_run_pass.py:1001 | scripts/run-pass.py:249 `check=False` | | tests/acceptance/test_run_pass.py:1001 |
| tests/acceptance/test_run_pass.py:1002 | scripts/run-pass.py:249 `what` left unset | | tests/acceptance/test_run_pass.py:1002 |

Other breaks that ran (no item rows):

- The two new `test_drive_end.py` table rows have no item rows, since mutation-items.sh lists no item for rows added inside an existing table. The break `scripts/drive-end.py:69` `next\.sh pick` failed both rows at `tests/acceptance/test_drive_end.py:179`.
- The base break for the caller table failed all 62 caller subtests (31 rows × 2 forms) and all 8 printed `py` rows. The printed `sh` rows pass at the base, as they should.

Removed in this pass because no break could fail them:

- `test_plugin.py`: the `assertNotEqual(got, realpath(got))` assertion. It is implied by line 105.
- `test_plugin_callers.py`:
  - the `.sh`-presence precondition and the `sys.executable != "python3"` control assertion. The harness's `sys.executable` is an absolute path, so a `sys.executable`-word break still fails line 310.
  - the separate `"sh" not in ran` assertion, merged into line 262.
- `test_rebases.py`: the `head(13)` before and after checks. Line 159 fails on every recording break.
- `test_discord.py`: an `assertFalse(record exists)`.

## Codegen, build, lint

- `codegen` and `build`: empty in REPO.md.
- `lint` (REPO.md `commands.lint`, with shellcheck at `/usr/bin/shellcheck`):
  - `bash -n`, `py_compile`, and `shellcheck -S warning` clean.
  - `test_allow_coverage.py` 19 OK and `test_load_budget.py` 8 OK.
  - `migration-check.sh` OK.
- No stage was skipped.
- No acceptance spec is blocked.
- `test_discord.py` runs only in CI, where `discord.py` is installed. Its new cases were exercised locally only under the mock runner described above.

## Invariant check

- **No owner answer is lost (bot/**):** upheld. `start_drive` runs only after `answered` has logged the recorded answer, and the board write path (`sync.py`, `board.py`) is untouched. A missing `drive-loop` now raises `FileNotFoundError` from `start_drive` instead of spawning a failing `bash`. That cannot happen while the files exist, and the answer is already in QUESTIONS.md by then.
- **Merging stays gated (scripts/**):** upheld. No new `gh pr create`, `ready`, or `merge` call. The printed `merge.sh qualify` commands change only their interpreter word and path.
- **Plugin paths stay portable:** not touched (no commands or agents edited).
- **Rules agree across agents, State upgrades:** not touched (no prompt, template, or REPO.md field change).
- **Callee names in messages:** every message that names a callee keeps its exact text: `lock.sh status failed`, `graph.sh set <id> failed`, run-pass's `<name>.sh exit N`, `checkout.sh exit N`, `batch-risk.sh exit N`, and `ci-wait.sh` in the handoff text. The full suite, with its message assertions unchanged, passes.

## Unverified assumptions added

None added to the ticket. The hook assumptions already listed in the ticket stand: that `python3` is on the hook's PATH, and that its timeout kill reaches the exec'd callee. No test fakes them, because no harness runs the hook.

## Defects fixed in code this ticket changes

None found beyond the work itself. Each caller maps a missing script (`FileNotFoundError` from `script_cmd`) onto the failure path its subprocess call already had: `Failed`, `Fail`, `DriveEndError`, `no_url`, 127 in `next.tool`, `(1, "", ...)` in gate and rebases `run_script`, and `DriverError` in run-pass. So no caller crashes where it used to report a bash 127.

## Out-of-scope findings

- `scripts/checks-evidence.sh:69` parses `ci-wait\.sh: bound [0-9]*s reached; ...` from ci-wait's stderr. This is a `.sh` parser of a callee's line, so it is out of scope here, but the ci-wait port must widen it to accept `ci-wait.py:` as well.

## Verdict
verdict: needs_review
tip: 8b88615810aafc0f310047582821adadfd026097
