# ENG-265: Add scripts/plugin.py script_cmd and switch every Python, bot, and hook caller to it

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: high
- **Invariants**: No owner answer is lost; Merging stays gated
- **Unverified assumptions**: the hook runtime's `$.process.run(argv, {timeoutMs})` finds `python3` on the hook's PATH (it already runs `python3 <root>/scripts/drive-end.py footer` that way) and its timeout kill reaches a process that `os.execvp`'d in place (same pid, so the kill lands on the callee); `asyncio.create_subprocess_exec` with `sys.executable` as argv[0] runs a `.py` the same way the bot runs `bash` today (detached, own session, stdout and stderr to the log)
- **LOC estimate**: 160 (`plugin.py` about 45 with its `exec` command form; `plugin_cmd` and `SCRIPTS_DIR` in `bot/run.py` about 10; `scriptCmd` in `hooks/register.ts` about 10; about 95 across the 15 Python callers and the embedded Python in `retro-gather.sh`; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: M7.1, M7.2; the milestone design's Contracts (script_cmd, Bot and hook), Behavior rules (`script_cmd`, bot and hook rows), and "Script names in other scripts' output"

## Context

Each of the 42 `scripts/*.sh` is ported to `scripts/<name>.py` one at a time, and the `.sh` is deleted in the port. Python scripts, the bot, and the footer hook name their callees by literal `.sh` path today, so the first deleted `.sh` would break them. This ticket adds the resolver they use instead (`.py` when it exists, else `.sh`) and switches every such caller before any port lands. It changes no behavior while every `.sh` exists.

## Scope

**New file `scripts/plugin.py`** (importable, stdlib only, `#!/usr/bin/env python3`). A header docstring states the contract (below). Its public names are exactly `script_cmd` and `RENAMES`; a helper a caller needs stays private.

- `RENAMES = {"run": "run-command"}`.
- `script_cmd(name, *args) -> list[str]`; `name` is the base name without an extension; the scripts dir is `os.path.dirname(os.path.abspath(__file__))`, never `Path.resolve()` or `os.path.realpath`, so the path stays logical like allow's `cd ... && pwd` rules and a printed command under a symlinked plugin root still matches its allow rule (design M7, Contracts, `plugin.script_cmd`).

| case | returns |
|------|---------|
| `scripts/<RENAMES.get(name, name)>.py` is a file (a symlink to a file counts; a directory named like the `.py` does not) | `[sys.executable, <abs .py>, *args]` |
| else `scripts/<name>.sh` is a file | `["bash", <abs .sh>, *args]` |
| neither | raises `FileNotFoundError(name)` |

Both forms present: `.py` wins. The check runs at each call, never at import.

- (respec 2) Command form, for the hook: `python3 scripts/plugin.py exec <name> [args...]` resolves `script_cmd(name, *args)` at that run and replaces itself with the result (`os.execvp`, so the callee keeps the same pid and its stdout, stderr, and exit code are what the caller sees). The header states this contract. Exits: the callee's own exit when resolved; 127 with one stderr line naming the base name when neither file exists; 2 with a usage line on stderr when the subcommand is not `exec` or `<name>` is missing. The entry point is private (`if __name__ == "__main__"`), so the public names stay `script_cmd` and `RENAMES`.

**Callers that switch to `script_cmd`** (every call of a script that has a `scripts/<name>.sh` at the base; each passes the base name, never a file name with an extension). Calls of a script that exists only as `.py` (`model.py`, `rework.py`, `reconcile.py`, `ticket-lint.py`, `drive-cost.py`, `board.py`, and the callers' own file) stay as they are.

| file | symbol | callees (base names) |
|------|--------|----------------------|
| `scripts/gate.py` | `script()`, every `run("bash", script("..."))`, and the printed `merge` and `checks-evidence` command strings | graph, checkout, stale-body, batch-risk, simplify-proof, merge, checks-evidence |
| `scripts/rebases.py` | `script()` and every `run("bash", script("..."))`, `rebase_sh` call sites | pr, rebase, checkout, graph, babysit-start |
| `scripts/run-pass.py` | `Driver.script`, `Driver.bash`, the `Popen` of `ci-wait.sh`, the `batch-risk.sh` call | lock, graph, code-repo, next, stale-body, checkout, push, ci-wait, batch-risk |
| `scripts/control.py` | the `lock.sh` and `graph.sh` runs, the printed `loop` and `bot` command strings | lock, graph, drive-loop, question-bot |
| `scripts/design-ahead.py` | the `lock.sh status --lane design` run | lock |
| `scripts/drive-end.py` | `live_locks` | lock |
| `scripts/driver-handoff.py` | `GRAPH_SH` and the `graph.sh get` run | graph |
| `scripts/link.py` | the `code-repo.sh` run | code-repo |
| `scripts/next.py` | the `discovery.sh due` run | discovery |
| `scripts/reconcile.py` | the `code-repo.sh` run and the `graph.sh` runs | code-repo, graph |
| `scripts/refresh.py` | the `graph.sh list` run | graph |
| `scripts/rework.py` | the `graph.sh set` run | graph |
| `scripts/automerge.py` | the `stale-body.sh check` run | stale-body |
| `scripts/babysit.py` | `Ctx.script` and the four printed command strings | checks-evidence, ci-wait, merge |
| `scripts/open-pr.py` | `Ctx.script` and the two printed command strings | merge, checks-evidence |
| `scripts/retro-gather.sh` | the embedded Python's `collect_pr_comments` call of `pr-comments.sh` | pr-comments |

Rules for these edits:

- In `run-pass.py`, `Driver.bash` becomes `Driver.script` (design name) and takes a base name. The existing path-building `Driver.script` is folded into it; the `.py`-only `ticket-lint.py` calls keep their `python3 <path>` argv through a path helper under another name. The generic `sh` helper stays for non-script commands. (respec 2) `Driver.script` passes `sh` the `what` text as the base name plus the literal `.sh` for every callee in this ticket, so a failure reads `lock.sh exit N: ...` whichever file ran; `sh`'s argv-basename fallback (which would print the resolved `.py` file name or the interpreter's name) is never reached for a script call. The direct `sh` calls of `batch-risk` and the `ci-wait` `Popen` switch to `script_cmd` with their literal message text unchanged.
- A caller that imports `plugin` makes sure its own scripts dir is on `sys.path` (as `babysit.py` already does for `mdtable`), so a copy of the script that a test loads by path still imports it.
- `next` and `design-ahead` have a `.py` and a wrapper `.sh` at the base, so their calls now run the `.py` directly. The wrapper only passes arguments, stdout, stderr, and the exit code through, so a caller sees no difference.
- A printed command string (`gate.py` the `merge` and `checks-evidence` strings, `babysit.py`, `open-pr.py`) takes the file from `script_cmd` and prints the literal interpreter word `python3` for a `.py` or `bash` for a `.sh`, never `sys.executable`, so it matches the `<interpreter> <abs path> *` allow rule of whichever file exists. `control.py`'s two printed strings are `shlex.join(script_cmd(...))`, since the owner runs them from a normal shell.
- Error text, log lines, and messages that name a callee (`lock.sh status failed`, `graph.sh set <id> failed`, run-pass's `"<name> exit N"`, `checkout.sh exit N`, `batch-risk.sh exit N`) stay byte-identical, written as explicit text at the call site and not built from the base name. Each callee's own port changes its names (owner decision in the design, "Script names in other scripts' output").
- Parsers of a line that names a callee accept both forms in this ticket: `drive-end.py` `NOT_RUN` (`next.sh pick` and `next.py pick`) and `rebases.py`'s match of `rebase.sh: head of <branch> not recorded` (`rebase.sh` and its `.py` form). The search for other parsers found no more; the implementer re-greps `scripts/` and `bot/` for a regex or `startswith` that holds a callee's file name and widens each it finds.

**Bot, `bot/run.py`.** A `plugin_cmd(name, *args)` of about six lines, a copy of the `script_cmd` rule for the plugin's `scripts/` dir beside `bot/`, derived the same logical way (`abspath`, not `resolve`) (the bot does not import from `scripts/`; no `RENAMES` needed: only `drive-loop` and `lock`), resolved at each call. `start_drive` and `lock_sh` launch `plugin_cmd("drive-loop", ...)` and `plugin_cmd("lock", ...)` in place of the `DRIVE` and `LOCK` constants, which are removed. `start_drive` stays detached as today (own session, output to `drive-loop.log`); `lock_sh` keeps its pipes and `LOCK_READ_TIMEOUT` as today. (respec 2) The test seam is a module-level `SCRIPTS_DIR` in `bot/run.py` (the plugin's `scripts/` beside `bot/`, built with `abspath`); `plugin_cmd` reads the module global at each call, never a default argument or a value captured at import, so a test that sets `run.SCRIPTS_DIR` (or patches it with `mock.patch.object`) redirects both launches.

**Hook, `hooks/register.ts`.** (respec 2) The hook does not choose the interpreter itself, since no test runner in the repo runs TypeScript: `scriptCmd(name)` returns `['python3', '<root>/scripts/plugin.py', 'exec', name]`, and each call site appends its arguments, so the choice is made by the new `scripts/plugin.py` at each run and covered by its tests. It replaces the six literal `bash <root>/scripts/*.sh` argv's: code-repo, locate, lock (`renew`, `status`, `end`), question-bot (`status`). Each call keeps its `timeoutMs` and its exit-code handling (a `127` from a missing script is a non-zero exit like any other failure). The thrown error `lock.sh status failed` names the base name instead (`lock status failed`). The header comment's `lock.sh` mentions stay (the file still exists). The design's hook line (`fs.existsSync` per call in the hook) describes the rejected mechanism; the report flags it for the designer.

**Tests.**
- New `tests/acceptance/test_plugin.py` for `script_cmd` (a copy of `plugin.py` in a temp scripts dir).
- Tests that copy a caller into a fake plugin dir and load or run it there also copy the new resolver module. Examples: `test_drive_end.py` `plugin_copy`, `test_retro_gather.py` `RetroCase.setUp`. Tests that `copytree` the whole `scripts/` need nothing.
- (respec 2) Every test use of `run.DRIVE` or `run.LOCK` moves to `run.SCRIPTS_DIR`: `bot/tests/test_discord.py` (its setUp swaps of `run.DRIVE` and its `mock.patch.object(run, "LOCK", ...)` case), `tests/acceptance/test_drive_end_sweep.py` (its driver's `run.DRIVE` assignment and its `run.LOCK` lock runs), and `tests/acceptance/test_take_request.py` (its driver's `run.DRIVE` assignment). A test that stubs `drive-loop` but runs the real `lock` points `SCRIPTS_DIR` at a temp dir holding the stub as `drive-loop.sh` and a copy of the real `scripts/lock.sh`; a test that runs `lock` itself takes its argv from `run.plugin_cmd("lock", ...)` or the real path. `test_discord.py`'s own `LOCK_SH` constant runs the real `lock.sh` directly, is no bot seam, and stays. Any other test the change breaks keeps its assertions and changes only its setup; the implementer lists every test it edits. Stubs written as `<name>.sh` into a fake plugin dir (`test_run_pass.py` `fake_plugin`, `test_rebases.py`, `test_automerge.py`, `test_drive_end.py`) keep working through the `.sh` fallback, since no `.py` of that base name exists.
- Each switched call site is covered as the criteria below say.

**Docs and comments made untrue.** Searched the docs, the README, the prompt directories, and the milestone design for the names this ticket changes (`DRIVE`, `LOCK`, `script()`, `Driver.bash`, `script_cmd`). Only code comments name `DRIVE`/`LOCK` (`bot/run.py` docstrings "Starts drive-loop.sh", "Runs lock.sh"), and the `.sh` files still exist, so they stay true. No doc needs an edit.

**Out of scope:** any `.sh` caller (shell scripts, migrations), `drive-loop.sh`'s own checks, allow rules and migration 020, every port and every change of a callee's printed name, `scripts/model.py` and other `.py`-only callees, prompts, and docs.

## Diagrams

```mermaid
flowchart LR
  PY["scripts/*.py callers (gate, rebases, run-pass, control, ...)"] -->|"base name + args"| SC["plugin.script_cmd"]
  SC -->|"[sys.executable, x.py, ...] or [bash, x.sh, ...]"| PY
  BOT["bot/run.py plugin_cmd"] -->|"drive-loop, lock argv"| SC2["scripts/<name>.py or .sh"]
  HOOK["hooks/register.ts scriptCmd"] -->|"python3 plugin.py exec name ..."| EX["plugin.py exec"]
  EX -->|"execvp script_cmd result"| SC2
  PY -->|"subprocess"| SC2
```

## Acceptance criteria

- [ ] `script_cmd` returns `[sys.executable, <abs .py>, *args]` when the `.py` exists, `["bash", <abs .sh>, *args]` when only the `.sh` exists, and raises `FileNotFoundError` naming the base name when neither does. With both present it returns the `.py`. A `.py` that is a symlink to a file counts as present, and a directory named `x.py` counts as absent (falls through to the `.sh`). `script_cmd("run")` returns `scripts/run-command.py` when that file exists and `scripts/run.sh` when only `run.sh` exists. The test creates and removes files between two calls and gets a different answer, so a resolver that caches at import or per name fails. (`test_plugin.py`)
- [ ] (respec 1) With the plugin root reached through a symlinked directory (the test loads `plugin.py` through the symlink path), the returned path keeps the symlinked prefix and does not equal the symlink's real target path. A resolver that uses `Path.resolve()` or `realpath` fails. (`test_plugin.py`)
- [ ] (respec 2) For each call site in Scope's table that runs its callee, a test runs the caller in a fake plugin copy in which the callee exists only as `<name>.py`, a stub that records its argv, and observes that the stub ran with the caller's arguments and that the caller's normal result follows. These calls fail at the base, which names `<name>.sh` and so cannot find the callee. One row per caller file and callee base name; the `next` and `design-ahead` callees are included (the copy holds no wrapper `.sh`). The rows whose callee is only printed as a command for someone else to run (`gate.py` merge and checks-evidence, `babysit.py` checks-evidence, ci-wait, and merge, `open-pr.py` merge and checks-evidence, `control.py` drive-loop and question-bot) run no stub; the printed-command criterion below covers them.
- [ ] (respec 2) In `run-pass.py`, a checked script call that fails reports its callee by the `.sh` name whichever file ran: with a stub `<name>.py` (and no `<name>.sh`) of a checked callee such as `graph` or `code-repo` that exits non-zero, the pass's error names `<name>.sh exit <N>` with the stub's exit code, not `lock.py` and not the interpreter's name. A `Driver.script` that leaves `what` unset or builds it from the resolved file fails. (`test_run_pass.py`)
- [ ] With the callee present only as `.sh`, and with both forms present, a caller runs the `.py` in the second case and the `.sh` in the first, so the stubs of existing tests keep working. Pre-existing tests of the callers keep their assertions, including every message that names a callee, `lock.sh status failed`, `graph.sh set <id> failed`, and run-pass's `<name> exit N`.
- [ ] A command string that `gate.py`, `babysit.py`, or `open-pr.py` prints for the manager to run begins with the literal word `python3` when the callee's `.py` exists and `bash` when only the `.sh` exists, followed by the absolute path of that file. The test runs under an interpreter whose `sys.executable` is not the string `python3`, so a string that begins with `sys.executable` fails. `control.py`'s printed drive-loop and question-bot commands name the resolved file, `.py` when it exists.
- [ ] `drive-end.py` classifies a `pass <n> not run: next.sh pick wait (...)` line and a `pass <n> not run: next.py pick wait (...)` line the same way (both forms, `wait` and `drained`); `rebases.py` records a branch's head from `rebase.sh: head of <branch> not recorded` and from `rebase.py: head of <branch> not recorded`. The `.py` forms fail at the base. (`test_drive_end.py`, `test_rebases.py`)
- [ ] (respec 2) The bot launches `drive-loop` and `lock` through `plugin_cmd`: with `run.SCRIPTS_DIR` set to a dir holding only a `.sh`, `start_drive` and `lock_sh` run it with `bash`; after a `.py` of the same base name is added to that dir, the next launch in the same process runs it with `sys.executable`. `start_drive` keeps its detached, own-session launch and `lock_sh` still returns the callee's exit code, stdout, and stderr. A launch that finds neither raises `FileNotFoundError`. A `plugin_cmd` that reads the dir once at import or as a default argument fails the dir switch. (`bot/tests/test_discord.py`; it runs only in CI where `discord.py` is installed, and the implementer's report records that.) `test_take_request.py` and `test_drive_end_sweep.py` keep their assertions with their stub `drive-loop` reached through `SCRIPTS_DIR`.
- [ ] `retro-gather.sh gather` runs `pr-comments` through the resolver: with the callee present only as `.py` in the fake plugin copy, the stub runs and its output lands in the bundle's `pr-comments.jsonl` as the `.sh` output does today. (`test_retro_gather.py`)
- [ ] (respec 2) `python3 plugin.py exec <name> args...`, run as a subprocess from a temp scripts dir: with only a `<name>.sh` stub present it runs the stub under `bash` with the args, and the stub's stdout and exit code are what the caller sees; after a `<name>.py` stub is added, the next run executes the `.py` under Python; with both removed it exits 127 and its stderr names the base name; with no `<name>` or a subcommand other than `exec` it exits 2. An `exec` that always runs `bash`, or resolves once and reuses the answer, fails. (`test_plugin.py`)
- [ ] (respec 2) `hooks/register.ts` runs code-repo, locate, lock (`renew`, `status`, `end`), and question-bot (`status`) only through `scriptCmd`, whose argv hands the base name to `plugin.py exec`, and the thrown `lock` status error names the base name. The interpreter choice behind it is proven by the `exec` criterion above; no test harness runs the hook, so review reads this wiring.
- [ ] The full acceptance suite (`scripts/test-parallel.sh`) and `test_allow_coverage.py` and `test_load_budget.py` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-21

- Underspecified: how `plugin.py` derives the scripts dir; `Path.resolve()` breaks allow-rule matching under a symlinked plugin root.
- Changed: Scope fixes `os.path.dirname(os.path.abspath(__file__))` (also for the bot's `plugin_cmd`); the symlink Unverified assumption is dropped; a symlinked-root criterion is added.
- Stands: all other Scope, callers, and criteria; no branch work exists yet.

## Re-spec 2 - 2026-12-21

- Underspecified: the hook's interpreter choice was review-only on a high ticket; the bot's test seam was unnamed and the moving tests incomplete (`test_take_request.py`); run-pass's `<name>.sh exit N` had no rule once `Driver.script` takes a base name; the call-site criterion asked for stubs on print-only rows; `lock_sh` was wrongly called detached.
- Changed: `plugin.py` gains a private `exec` command form (exits stated) that the hook's `scriptCmd` calls, with a `test_plugin.py` criterion; `bot/run.py` `SCRIPTS_DIR` read per call is the seam; `Driver.script` passes `what` as `<name>.sh`, with a criterion; print-only rows point to the printed-command criterion; `gate.py`'s row lists merge and checks-evidence.
- Stands: no branch work exists yet.
