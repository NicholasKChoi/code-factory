# ENG-288: Port serve.sh to serve.py with its state-machine model

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: State upgrades are never skipped (Paths include `migrations/**`; this ticket edits no migration and changes no state format, and the state dir layout of serve is unchanged); Rules agree across agents (the `serve` call lines in `agents/review.md`, `commands/init.md`, `commands/manage.md`, `references/common.md` must all change to the same form); Plugin paths stay portable (prompt call lines keep `${CLAUDE_PLUGIN_ROOT}`); Merging stays gated (Paths include `scripts/**`; the port runs no `gh pr` step)
- **Unverified assumptions**: none (every external behavior it relies on, a detached process group started with `start_new_session`, a TCP connect to `127.0.0.1`, `os.killpg`, is exercised for real by the model test and `test_serve.py`, which start a real `http.server`)
- **LOC estimate**: 70 (`scripts/serve.py`: three subcommands, the state-dir and port helpers, and the process-group start and stop; `serve.sh` is 70 lines of logic; model and tests excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-287
- **On merge**: none
- **Source**: `design/M7.md` "Ported script", "State machine model", Behavior rules "port of `<name>`" and "model test teardown"; `plans/M7.md` row X and its "port recipe"; criteria M7.1, M7.2, M7.6

## Context

M7 turns every `scripts/*.sh` into a stdlib-only `scripts/<name>.py` whose behavior is pinned by a total model run against the old `.sh` and the new `.py`. This ticket ports `scripts/serve.sh`, the dev-server start/stop/status helper that `agents/review.md` and `references/common.md` tell agents to use. Behavior stays as it is: a port never fixes a quirk, and a bug the model exposes is kept as it is and the implementer adds it to BACKLOG.md as a `[follow-up ENG-288]` item (Scope item 6).

## Scope

Names follow the design and the foundation tickets (ENG-264 model checker, ENG-266 drive-loop end, ENG-268 migration 020, ENG-287 `run` to `run-command` port); read those as the end state. At this ticket's base, `serve.sh` already starts its server through `run-command.py` (ENG-287 edited that call line and the header's mention of `run.sh`).

1. **Model first**: add `tests/acceptance/models/serve.json` and `tests/acceptance/test_serve_model.py` (`from modelcheck import ModelCase`, `MODEL = "serve"`, `kind` `loop`, `exits` `[0, 1, 2]`). Write and run them against the live `serve.sh` before `serve.py` exists. State ids, input ids and the split of the argument space are the implementer's, subject to the coverage rule in the criteria. `origin.path` is `scripts/serve.sh`; `origin.commit` is the tip of `origin/main` at implementation time (this PR's base). Patterns use `{script}` wherever a line names the script, and pin no interpreter word or `.sh` extension. Builders reuse the helpers of `tests/acceptance/test_serve.py` (`free_port`, a real `http.server` command); copy or share them without making `unittest discover` run `test_serve.py`'s cases twice.
2. **Teardown (design: model test teardown)**: a transition that starts a server registers a cleanup that kills the server's whole process group (`os.killpg`, tolerating a group already gone, as `BotCase.stop` in `tests/acceptance/test_question_bot_stale.py` does) and then asserts the group and the port are gone, so a survivor fails the test instead of leaking. Servers started by a model case use a per-case free port and a per-case `CODE_FACTORY_SERVE_DIR` or `XDG_STATE_HOME` under the scratch dir, so a leftover from one case cannot satisfy another.
3. **`scripts/serve.py`** (new, `#!/usr/bin/env python3`, run as `python3 <path>`): the module docstring is the old `serve.sh` header with every `serve.sh` changed to `serve.py` and no other wording change (its `run-command.py` mention stays as ENG-287 left it). Behavior is the `.sh`'s for `start <dir> <port> <command string> [timeout-seconds]`, `stop <port>`, `status <port>`: arguments, stdout and stderr lines, exit codes, the state dir (`CODE_FACTORY_SERVE_DIR`, else `XDG_STATE_HOME`, else `~/.local/state`, with an empty `XDG_STATE_HOME` treated as unset, then `code-factory/serve`), `<port>.pid` and `<port>.log` names. Messages that name the script (usage text, `cannot create state dir`, `port N still in use by a process serve.py did not start`) name `serve.py`; no message names another script. Points that differ between shell and Python and must keep the shell behavior:
   - the server is launched through `plugin.script_cmd("run", dir, command)` (never by import and never by a literal `.sh` or `.py` path), in its own session and process group (`start_new_session`), with stdin from `/dev/null` and stdout and stderr to the log, and no inherited descriptor from the caller, so a caller that captures `serve.py start`'s output pipes returns as soon as the script exits;
   - the pid file records the group leader's pid, and `stop` signals the group, not the pid;
   - while waiting for the port, a command that has already exited is detected by polling the child (a `kill -0` style check would see an unreaped zombie as alive) and gives the same "exited before listening" failure within the wait, not a timeout;
   - the listening check is a TCP connect to `127.0.0.1:<port>`.
4. **Callers** (every site found by searching `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `scripts/`, `tests/acceptance/`; none of `scripts/*.sh` calls `serve.sh`, no Python caller exists, and no parser reads a line that names `serve.sh`, so there is no shell-caller edit and no both-forms parser):
   - prompt call lines become `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/serve.py" ...`, in `agents/review.md` (the `serve.sh start` and `serve.sh stop` lines), `references/common.md` (Processes: the start line and the `stop`/`status` mentions), `commands/init.md` (`--with-run` bullet), and `commands/manage.md` (the `--with-run` allow-group sentence). The call keeps the Plugin script calls shape (`commands/manage.md`);
   - `scripts/allow.py` needs no edit: at `origin/main` it has no `serve.sh` text (its `("serve", " start *")` rows are keyed by name and emit both forms). Edit it only if a `serve.sh` mention exists at the base once ENG-287 is integrated (respec 1);
   - `tests/acceptance/test_serve.py` runs `serve.py` through `sys.executable`, with every assertion kept;
   - `tests/acceptance/test_allow_coverage.py`: every case that names `serve.sh` or keys `rules["serve.sh"]` (examples: the subcommand-read, rule-parse, and gated-subcommand cases) moves to `serve.py` and the `python3` interpreter form; the assertions keep their meaning (`start`/`stop`/`status` covered, `restart` a problem);
   - any other doc, comment or test that still names `serve.sh` after this search (the Layouts list in `design/M7.md` is the owner's and stays). Frozen `migrations/*.sh` and `migrations/*.md` are not edited.
5. **Delete `scripts/serve.sh`.** Search found no other file that names it.

6. **Quirks**: for each `serve.sh` behavior the model exposes as a bug, the model records it as is, `serve.py` keeps it, and the implementer appends one `[follow-up ENG-288]` item per quirk to BACKLOG.md (BACKLOG.md is in this ticket's Scope for that only) and lists each in the report. No quirk found means no BACKLOG.md edit. (respec 2)

Tests that depend on the change: `test_serve.py` and `test_allow_coverage.py` (above) get the new path and form; any other test that calls or names the script as a target gets the same rule. `tests/acceptance/test_python_allow_rules_migration.py` is left unchanged: its `("bash", "serve.sh", ...)` and `("python3", "serve.py", ...)` rows are the frozen migration's input and output rule table (respec 1). Every test edited is listed in the report.

**Out of scope:** `scripts/run-command.py`, `locate`, and other ports; the `allow` table (it emits both forms); `migrations/*`; changing how `serve` behaves; fixing a quirk the model exposes (it is kept and filed under Scope item 6). BACKLOG.md edits other than those follow-up items.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `load_model` accepts `tests/acceptance/models/serve.json` (total, every state reachable, every exit in `exits` produced), and the model test passes on both impls: the `sh` impl runs `serve.sh` from the archive at `origin.commit`, the `py` impl runs `scripts/serve.py`. A `serve.py` that diverges on any transition fails that transition's test.
- [ ] The model has a transition for each of these cases, with the `to` predicate reading the observable result (pid file, log, port state, process group): a fresh `start` that listens (exit 0); `start` of a port already served by this script (exit 0, "already running"); `start` of a port held by a foreign listener (exit 1, no pid file created); a command that exits before listening (exit 1, log tail printed, pid file removed); a command that never listens within the timeout (exit 1, server stopped); an uncreatable state dir (exit 1, nothing started); `stop` of a running server; `stop` with no pid file and a free port; `stop` with a foreign process on the port (exit 1); `status` running and stopped; wrong argument count and unknown subcommand (exit 2). Exits 0, 1 and 2 are each produced by a transition.
- [ ] A test of the teardown (rule in Scope item 2): a model case that starts a server leaves no live process in its group and no listener on its port when the case ends; a mutation that drops the cleanup's group kill makes a model test fail (the implementer records the mutation and the failing test in the report).
- [ ] A command that starts a child process (so the group holds more than the leader) is fully gone after `stop`: no process of the group remains and the port is free. A test fails if `stop` signals only the leader's pid.
- [ ] A command that exits at once makes `start` return exit 1 within the wait (well under a timeout that would otherwise expire), not after it; a test fails if the check treats an exited, unreaped child as alive.
- [ ] `start` run with its output captured through pipes returns when the script exits, while the server keeps running (`status` reads running); a test fails if the server inherits the caller's pipes.
- [ ] The existing `test_serve.py` cases (other `TMPDIR` sees and stops a server, default dir under `XDG_STATE_HOME`, unset or empty `XDG_STATE_HOME` falls back to `HOME`, `CODE_FACTORY_SERVE_DIR` override, uncreatable state dir) pass against `serve.py` with their assertions unchanged.
- [ ] After the change, `plugin.script_cmd("serve")` resolves to `serve.py`, and no `scripts/serve.sh` exists (a test in `test_serve.py` asserts both).
- [ ] `test_allow_coverage.py` passes with the prompt call lines on `serve.py`: `start`, `stop`, `status` are covered and `restart` is still a problem.
- [ ] No prompt, doc, template, or script docstring under `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `scripts/` names `serve.sh` as a call target or script (the review-checked end state; frozen migrations excluded).
- [ ] The module docstring of `serve.py` matches the base `serve.sh` header apart from the `.sh` to `.py` name change (review compares them).
- [ ] `commands.lint` passes, and `test_load_budget.py` and `test_allow_coverage.py` pass.
- [ ] `start`'s log tail, on both the exited-before-listening and the timed-out failure, is the last 20 newline-terminated lines of the log as `tail -20` prints them, also when a line holds carriage returns; a test fails if `\r` counts as a line break. (rework 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: Scope named an `allow.py` `serve.sh` docstring edit that does not exist at the base, and a "same rule" sweep that would hit the frozen migration test's rule rows.
- Changed: the `allow.py` bullet is now a no-edit statement; `test_python_allow_rules_migration.py` is named as left unchanged.
- Stands: all other Scope and criteria (no `(respec 1)` criterion changed).

## Re-spec 2 - 2026-12-22

- Underspecified: Context said a model-exposed bug goes to BACKLOG.md while Out of scope barred BACKLOG.md edits.
- Changed: new Scope item 6 makes the implementer add the `[follow-up ENG-288]` items (the design's port rule); Context and Out of scope use the same wording. No criterion changed.
- Stands: all other Scope and criteria.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-288-review-8.md; passed tips: none; bounced tip: 86372b83a9447981b9cd82042e29bfb6cb1c1554

### Required fixes
- [x] scripts/serve.py:111 - Read the log tail with `f.readlines()` (binary mode, splits on `b"\n"` only) instead of `splitlines(keepends=True)`, keep `[-20:]`, and add a `tests/acceptance/test_serve.py` case: start `for i in $(seq 1 30); do echo "line $i"; done; printf "step\r%.0s" $(seq 1 25); echo; exit 3` with timeout 30, assert exit 1, `line 12` in stderr and `line 11` not in stderr (fails at the tip, where the tail holds no `line` text).
  criterion: new: `start`'s log tail, on both the exited-before-listening and the timed-out failure, is the last 20 newline-terminated lines of the log as `tail -20` prints them, also when a line holds carriage returns; a test fails if `\r` counts as a line break.
- [x] tests/acceptance/test_serve_model.py:129 - Make `is_idle` also require that the group whose pid is in `self.p("leader")`, when that file exists, is gone (`wait_for(lambda: not group_alive(pid))`), so `start-never-idle` and `start-never-stale` fail when the timeout path leaves the server running. Record the break (`scripts/serve.py:157` `stop(state, port, child, quiet=True)` replaced by `os.remove(pid_file)`: at the tip both transitions pass with it, 8/8 under `-k start_never`) and the failing transitions in the Mutation checks.
- [x] tests/acceptance/test_allow_coverage.py:218 - Add a `claim tests/acceptance/test_allow_coverage.py:218 pinned shapes hold` row to the Mutation checks, with a break that fails an assertion checking that claim (for example the `allow.py` serve ` start *` row renamed, failing line 222), re-run at the new tip.
