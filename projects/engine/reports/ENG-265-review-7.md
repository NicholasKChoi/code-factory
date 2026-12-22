# ENG-265 review 7

- Ticket: ENG-265 (Feature, risk high). Branch `eng-265-script-resolver`, tip 8b88615810aafc0f310047582821adadfd026097, one commit on origin/main (42dbe68).
- Mode: first review, full diff `git diff origin/main...HEAD` (28 files).
- Scratch: `worktrees/review-eng-265-script-resolver`.

## Blocking findings

None.

## Acceptance criteria

1. script_cmd cases: **pass**. `tests/acceptance/test_plugin.py:47` table rows cover these cases: `.sh` only, `.py` only, both, a symlinked `.py`, a `dir:x.py`, a `dir:x.sh`, neither, and the three `run` rows. The `FileNotFoundError` text equals the name (line 79). `test_the_answer_follows_the_files_at_each_call` (line 84) adds and removes files between calls. `scripts/plugin.py:625-633` matches the table, and the check runs per call with no module state.
2. Symlinked root keeps its prefix: **pass**. `test_plugin.py:98-105`. `_scripts_dir` uses `os.path.abspath`, never `realpath`. The recorded `realpath` break fails line 105.
3. Each call site runs a `.py`-only stub: **pass**. `test_plugin_callers.py:125-238` has 31 rows, one per (caller, callee) in Scope's table except the print-only rows. I counted gate 5, rebases 5, run-pass 9, control 2, and one each for design-ahead, drive-end, driver-handoff, link, next, refresh, rework, and automerge, plus reconcile 2. Each row runs with `both=False` (`.sh` removed) and `both=True`. Line 262 checks the stub's argv per call and that no `.sh` ran. Line 263 checks the caller's normal result. `next` (run-pass) and `lock` (design-ahead) have no wrapper `.sh` in the copy. The retro-gather row is in criterion 9.
4. run-pass names a failed `.py` callee `<name>.sh`: **pass**. `test_run_pass.py:992` uses `graph` (exit 3) and `code-repo` (exit 4) and asserts `read failed: <name>.sh exit <N>: boom`. `Pass.script` passes `what=f"{name}.sh"` (`scripts/run-pass.py:249`). The `basename(cmd[1])` and unset-`what` breaks are recorded failing.
5. `.sh` only vs both forms; pre-existing assertions kept: **pass**. The `both=True` rows cover the both-forms case. The `.sh`-only case is covered by every pre-existing caller test, all of whose assertions are unchanged (only setup was edited; see below). Every callee-naming message is byte-identical at its call site: `lock.sh status failed`, `graph.sh set %s failed`, `checkout.sh exit`, `batch-risk.sh exit`, and `ci-wait.sh` in the handoff text.
6. Printed commands: **pass**. `test_plugin_callers.py:301` has 8 rows × {sh, py} and asserts the prefix `<lead><bash|python3> <quoted abs path> `. The harness's `sys.executable` is an absolute path, so a `sys.executable` word fails. `control.py` prints `shlex.join(script_cmd(...))` and is tested at line 312 in both forms.
7. `next.py pick` and `rebase.py: head of` parse: **pass**. `drive-end.py` `NOT_RUN` now accepts `next\.(?:sh|py)`, with two new `test_drive_end.py` rows. `rebases.py` accepts `rebase\.(?:sh|py)` (`scripts/rebases.py:450`), tested at `test_rebases.py:152` for both names.
8. Bot through `plugin_cmd`: **pass** (reading the code and the implementer's mock-discord record; the test runs only in CI). `bot/run.py` `plugin_cmd` reads the module global `SCRIPTS_DIR` at each call. `PluginCmdTest` checks these:
   - the `.sh`, then a `.py` added beside it, for both `start_drive` and `lock_sh`;
   - session leader yes for `start_drive` and no for `lock_sh`;
   - `lock_sh` returns (rc, stdout, stripped stderr);
   - a missing callee raises `FileNotFoundError(name)`, and a `lock.py` directory counts as absent.
   
   `test_take_request.py` and `test_drive_end_sweep.py` reach their stub through `SCRIPTS_DIR`, with their assertions unchanged.
9. retro-gather runs `pr-comments` through the resolver: **pass**. `test_retro_gather.py:449` removes `pr-comments.sh`, runs a `.py` stub, checks its argv, and checks that its output is the bundle's `pr-comments` source.
10. `plugin.py exec`: **pass**. `test_plugin.py:115`:
    - with only the `.sh` stub, the run gets that stub's exit 5 and stdout, with the same pid (so it was exec'd in place);
    - after a `.py` is added, it gets exit 6 from Python;
    - with neither, exit 127 with one stderr line naming `stubx`.
    
    Line 129 checks the exit-2 usage for `[]`, `exec`, `exec ''`, and `run stubx`. `_main` (`scripts/plugin.py:636-645`) matches the header.
11. Hook wiring (read only): **pass**. All six argv's in `hooks/register.ts` go through `scriptCmd(root, name)`, which returns `['python3', '<root>/scripts/plugin.py', 'exec', name]`: code-repo, locate, lock renew, lock status, lock end, and question-bot status. Each call keeps its `timeoutMs` and its `exitCode` handling. The error text is now `lock status failed`, and nothing parses the old text (grep of `hooks/` and `types/`). The deviation (`root` as first argument, because the `session.end` handler uses `$.plugin.root`) leaves the argv unchanged.
12. Full suite, allow coverage, and load budget: **pass** per the implementer's record (96/96 modules at e76a790; only a no-op line in `plugin.py` changed since, and its two modules were re-run). I re-ran `test_allow_coverage.py` (19 OK) and `test_load_budget.py` (8 OK) under `commands.lint` at the tip.
13. No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- **No owner answer is lost** (`bot/**`): holds. `start_drive` runs after the answer is recorded, and the board and sync write paths are untouched. A missing callee now raises from `start_drive` instead of spawning a `bash` that exits 127. No production state reaches that while `drive-loop.sh` exists, or its `.py` after the port.
- **Merging stays gated** (`scripts/**`): holds. No new `gh pr create`, `ready`, or `merge` call. The printed `merge.sh qualify` strings change only the interpreter word and path, and they stay actions the manager's existing gate runs.
- Rules agree across agents, State upgrades, Plugin paths stay portable: not touched (no prompt, template, REPO.md, or migration change).

## Contract and checklist

- spec-checklist: Key surfaces unchanged. Nothing out of scope implemented (no `.sh` caller, allow rule, port, or prompt touched). No invented constants. The names `script_cmd`, `RENAMES`, `plugin_cmd`, `SCRIPTS_DIR`, and `scriptCmd` match the ticket and the M7 design Contracts. `plugin.py` exposes only `script_cmd` and `RENAMES` (`_USAGE`, `_scripts_dir`, and `_main` are private).
- Design seam: the M7 design's hook line (`fs.existsSync` in the hook) is superseded by re-spec 2. The implementer flags it for the designer.
- Pre-existing tests edited: all edits are setup only, under Scope Tests bullets 2 and 3. These are `test_drive_end.py` `plugin_copy` and `load_module_at`, `test_retro_gather.py` setUp, `test_drive_end_sweep.py` and `test_take_request.py` drivers and setUp, and `test_discord.py` setUps and the lock-stub case. The two new `test_drive_end.py` rows are added cases, which criterion 7 names. No assertion changed.
- Mutation record: `mutation-items.sh check <task checkout> origin/main ENG-265-implementer-6.md` printed nothing and exited 0 (no acceptance-test report exists, so no `--skip-hash`). I read the claim rows: each failing line is the assertion that checks that claim. The base-behavior breaks (callers at origin/main) cover the "from a py alone" claims, and a `.sh`-first resolver covers the "beside its sh" claims.
- Doc claims: the `plugin.py` header, the `plugin_cmd` docstring, and the `scriptCmd` comment are each true against the code. The untouched docstrings that say "Starts drive-loop.sh" and "Runs lock.sh" stay true while the `.sh` files exist.

## Linter

`commands.lint` at the tip ran clean: `bash -n`, `py_compile`, `shellcheck -S warning` (`/usr/bin/shellcheck` present), allow coverage, load budget, and `migration-check.sh` (exit 0).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

- New `sys.path` guards follow `babysit.py`'s and `gate.py`'s `if HERE not in sys.path: sys.path.insert(0, HERE)` (`scripts/gate.py:92-94`).
- A missing script maps onto each caller's existing failure path, which matches each file's error style: `Failed`, `Fail`, `DriveEndError`, `no_url`, 127 in `next.tool`, `(1, "", ...)` like `run`'s OSError path in gate and rebases, and `DriverError` in run-pass.
- The `printed` helper is defined three times (`gate.py:132`, `babysit.py:104`, `open-pr.py:79`). The ticket limits `plugin.py`'s public names to `script_cmd` and `RENAMES`, and each of those files already keeps its own `script()`, so this matches the repo's pattern.
- The new tests follow `test_lock.py`'s ScratchCase-and-table shape. `test_plugin_callers.py` keeps its cases in tables (`rows()`, `ROWS`), not copied blocks.

## Correctness

No defect found. I checked these points:
- `.py` wins over `.sh`, and `isfile` is used for both, so a directory counts as absent and a symlink to a file counts.
- The `exec` exit codes. `execvp` happens with nothing written to stdout before it.
- `Pass.script(check=False)` returns a 127 `CompletedProcess`, the same code `bash` gave for a missing file.
- The rebases `rebase_sh` argument change: both call sites now pass the args without the script path.
- `reconcile.py`'s `FileNotFoundError` is still caught by its existing `except (OSError, ...)`.
- No module name is shared between `scripts/` and `bot/`, so the new `sys.path` inserts in `control.py` and `drive-end.py` cannot shadow `board` or `intake`.
- REPO.md Review checklist, Every diff: no REPO.md, state format, or prompt change.
- REPO.md Review checklist, Scripts: the usage header matches the parsing. Bot and hook launches use an absolute `sys.executable` for a `.py`, and `bash` from PATH exactly as before.
- REPO.md Review checklist, Bot: `start_drive` stays detached in its own session, so it outlives a bot restart.
- REPO.md Review checklist, Hook: every `$.process.run` keeps its timeout, and failures fall back to the same label paths.

## Non-blocking notes

- `bot/tests/test_discord.py`: the diff rewrote the untouched line `STUB_CONTROL = """` as `STUB_CONTROL ="""` (missing space before the string). It has no behavior impact, but it is stray noise a PR reader will notice. Restore the space at the next touch of the file.
- `scripts/run-pass.py:1094` (`ci_wait`), and `printed` in gate, babysit, and open-pr: when no file exists, `script_cmd`'s `FileNotFoundError` propagates uncaught. Before, these produced a `bash` 127 or a printed path. No production input reaches this while each `.sh` or its port's `.py` exists.
- `control.py` and `drive-end.py` import `plugin` from a `realpath`'d `PLUGIN/scripts`. Their resolved paths are therefore real paths, not logical ones. This matches their base behavior, which already printed `realpath`-based commands.
- The hook still depends on `python3` being on its PATH and on its timeout kill reaching the exec'd callee. Both stay unverified assumptions in the ticket, and no harness runs the hook.
- Out of scope (implementer finding, confirmed): `scripts/checks-evidence.sh:69` parses `ci-wait\.sh: bound ...` and must accept `ci-wait.py:` in the ci-wait port.

## Coverage

- Reviewed every file in the diff: `bot/run.py`, `hooks/register.ts`, the 15 Python callers, `scripts/plugin.py`, `scripts/retro-gather.sh`, `tests/acceptance/test_plugin.py`, `test_plugin_callers.py`, and the edits to `test_run_pass.py`, `test_rebases.py`, `test_retro_gather.py`, `test_drive_end.py`, `test_drive_end_sweep.py`, `test_take_request.py`, and `bot/tests/test_discord.py`.
- Grepped `scripts/` and `bot/` for any remaining literal `.sh` call of a script and for parsers of callee names. The only one left is the out-of-scope `checks-evidence.sh:69`.
- I ran no tests. `test_discord.py` runs only in CI (discord.py is absent locally), so criterion 8 is judged from the code and the implementer's mock-runner record.
- No UI inspection: `commands.preview` is empty, and the diff has no browser UI.
- No LSP tool was available; callers were found by grep.

## Verdict
verdict: APPROVE
tip: 8b88615810aafc0f310047582821adadfd026097
