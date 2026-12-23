# ENG-287: Port run.sh to run-command.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Plugin paths stay portable; Merging stays gated; State upgrades are never skipped (migrations stay untouched); No owner answer is lost (`bot/run.py` stays untouched)
- **Unverified assumptions**: a real `commands.shellSetup` such as `source ~/.nvm/nvm.sh && nvm use 24` leaves the same exported environment for the command when run by the new script as by `run.sh` (tests use an `export` stand-in; no test loads nvm); `os.execvp` of `bash` keeps the Python process's pid, so `serve`'s recorded pid and its process-group stop still reach the command (exercised for real by `test_serve.py`)
- **LOC estimate**: 45 (`scripts/run-command.py` about 45, of which about 15 is the `shellSetup` reader moved out of the `run.sh` heredoc; tests, the model, and prompt edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-286
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; the milestone design's Contracts (Ported script, `RENAMES`) and Behavior rules (port of `<name>`)

## Context

M7 ports every `scripts/*.sh` to a `.py` guarded by a state machine model. `run.sh` is the only script that changes its base name (`run-command.py`, since `run.py` would collide with `bot/run.py`); it runs one command in a checkout after loading `REPO.md` `commands.shellSetup`, and agents, `serve.sh`, and the test fixture all call it.

## Scope

Follow the design's port order: model first on the live `.sh`, then the `.py`, then callers, then delete. The base is `origin/main` with the end states of ENG-264 (model checker), ENG-265 and ENG-266 (`script_cmd`, `RENAMES`, the drive loop's plugin-updated end), ENG-267 and ENG-268 (allow rules in both forms, `.py` migration dispatch), and ENG-286 (`locate` ported, so `locate.py` exists and `locate.sh` does not).

1. **Model.** Add `tests/acceptance/models/run.json` (`script` is `run`, which the checker maps to `run-command.py` through `RENAMES`; `origin.path` is `scripts/run.sh`; `origin.commit` is the PR base tip) and `tests/acceptance/test_run_model.py` (a `ModelCase`). It must pass against the live `scripts/run.sh` before the `.py` is added. Transitions cover `exits` 0 (command succeeded), the command's own exit code passed through, 1 (`<dir>` missing), and 2 (usage; failed `shellSetup`). Inputs and states are the implementer's to split, and include: fewer than two arguments; a missing `<dir>`; empty `shellSetup`; a `shellSetup` that exports a variable the command prints; a `shellSetup` that fails; a command given as several arguments; a command that exits non-zero. A state or input pair that cannot occur goes under `impossible` with a reason. When `locate` fails (no resolvable state dir), `run.sh` exits with `locate`'s code: model it when a scratch world can produce it, else record why not under `impossible`. A model records the `.sh` behavior as it is; any quirk found that looks like a bug stays and goes to BACKLOG.md as a `[follow-up ENG-287]` item in the report.
2. **Port.** Add `scripts/run-command.py` (`#!/usr/bin/env python3`, stdlib only). Its module docstring is the header of `scripts/run.sh` with each `run.sh` changed to `run-command.py`. Keep the contract of `scripts/run.sh`:
   - usage `run-command.py <dir> <command string>`, exit 2 with the usage line on stderr when fewer than two arguments;
   - change into `<dir>` (a missing dir exits 1, as the `.sh`'s `cd` under `set -e` does);
   - find the state dir by running `locate` through `plugin.script_cmd` (a subprocess, never an import), and exit with `locate`'s exit code when it fails;
   - read `commands.shellSetup` from `<state dir>/REPO.md` with the same line rule as the `.sh`'s heredoc (first line matching `^\s*shellSetup:\s*"(.*?)"\s*(#.*)?$`, group 1);
   - when non-empty, `eval` it in bash with its stdout and stderr discarded; a failure prints `run-command.py: shellSetup failed: <setup>` to stderr and exits 2;
   - then run the command string (all remaining arguments joined by single spaces, as `"$*"` does) with `bash -c`, in the same environment the setup left, and become that process (`exec`, not a child) so the caller's pid, process group, and exit code are the command's.
   The setup `eval` and the final `bash -c` must be reachable from one bash process, since exported variables from `source ... && nvm use` must reach the command; the choice of mechanism is the implementer's.
3. **Switch callers** (everything the recipe lists, each a rule over the repo, not a closed list; searches at the base found the sites below):
   - `scripts/serve.sh`: its header sentence naming `run.sh`, and its `start` call line, which becomes `setsid python3 "$here/run-command.py" "$dir" "$cmd"`. This is the one not-yet-ported shell caller. No Python caller names `run.sh`.
   - Prompt call lines and mentions: `references/common.md` (the Shell commands call line, which becomes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-command.py" <dir> "<command>"`, and every other mention in Processes and Tests), `agents/review.md` (UI inspection call line), `agents/acceptance-test.md`, `agents/implementer.md`, `agents/suite.md`, `commands/init.md` (the `--with-run` bullet), `commands/manage.md` (the `--with-run` group sentence). All keep the Plugin script calls shape.
   - `scripts/allow.py`'s header already names `run-command.py` and not `run.sh`: it needs no edit (the shell form of the allow script is already gone at the base).
   - `commands/upgrade.md`'s allow-rule check list names no `run` line at the base: nothing to change there.
   - Tests that name the script: every call of `s.run("scripts/run.sh", ...)` in `tests/acceptance/test_fixture.py` and `tests/acceptance/test_checkout.py` becomes `scripts/run-command.py`; `tests/acceptance/test_allow.py`, where the flag-combination test expects a `/scripts/run.sh ` rule in the `--with-run` output (after the `.sh` is gone the rule is the `python3` form for `run-command.py`); and `tests/acceptance/test_task_clones_migration.py`, whose opt-in test asserts the current-path `bash .../run.sh *` rule is present after a `--with-run` opt-in (the current-path rule is now the `python3` one for `run-command.py`; the old-path `run.sh` rules the test feeds in stay, since the migration still reads rules old repos hold). Rule for any other test found by the implementer's search: a test of the changed script name gets the new expected value; any other keeps its assertions.
   - `migrations/*.sh` and `migrations/*.md` stay as they are (frozen); migration 005's regex over old `run.sh` rules stays.
   - No message in another script names `run.sh`, and no parser reads one (searched `scripts/`, `bot/`, `hooks/`); the owner's rule for names in messages has nothing to change here.
4. **Delete** `scripts/run.sh`. After the deletion the allow script emits only the `python3` rule for `run-command.py` (ENG-267's table maps `run` through `RENAMES`), and `script_cmd("run")` returns `scripts/run-command.py`.
5. Docs and comments made untrue (searched `docs/`, `README.md`, `templates/`, `hooks/`, `bot/`, `CLAUDE.md`, the prompt dirs, and script headers): the sites above are all of them; `docs/`, `README.md`, `templates/`, `hooks/`, and `bot/` name no `run.sh` (`bot/run.py` is a different file and stays).
6. Prompt size: the edits lengthen a few lines slightly; run the load-budget test (CLAUDE.md) and keep every file under its cap.

**Out of scope:** `serve.sh`'s own port (ENG-288), `locate`'s (ENG-286), any change to what `run` does, `bot/run.py`, frozen migrations, the `allow` table (ENG-267), and `--prune`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `test_run_model.py` passes for the `sh` impl before `run-command.py` exists (run against the live `run.sh` with the `py` tests not yet generated), and for both impls after the port and deletion, where `sh` runs the archived `run.sh` at the model's `origin.commit` and `py` runs `run-command.py`. The model's `origin.commit` is the PR's base tip and its tree holds `scripts/run.sh`. The checker's missing-model check reports nothing for `run`.
- [ ] Fewer than two arguments exits 2 with a usage line naming `run-command.py` on stderr and nothing on stdout; a missing `<dir>` exits 1 and runs nothing. (model)
- [ ] The command's exit code is the script's exit code (a command that exits 0 and one that exits a different non-zero code each pass through), and its stdout and stderr appear unchanged. (model)
- [ ] With a `shellSetup` that exports a variable, the command sees it; with a `shellSetup` that fails, the script exits 2, prints `run-command.py: shellSetup failed: <the setup text>` on stderr, and the command does not run; the setup's own output never reaches stdout or stderr. A `shellSetup` line carrying a trailing `# comment` after its closing quote yields the quoted text only. A mutation that evaluates the setup in a separate bash from the command fails the export case. (model)
- [ ] A command given as several arguments is run as one string joined by single spaces (a command whose arguments contain a double space shows the single-space join). (model)
- [ ] The command runs as the same process the caller started: a test starts `run-command.py` with a command that prints its parent pid and asserts it equals the test's own pid, so a `subprocess` child instead of `exec` fails. When `locate` fails, the script exits with `locate`'s exit code (a test, or an `impossible` entry stating why no scratch world reaches it). (`tests/acceptance/test_run_command.py`)
- [ ] `plugin.script_cmd("run")` run in this repo returns `[sys.executable, <abs scripts/run-command.py>]`. (`test_run_command.py`)
- [ ] `test_serve.py` passes with its assertions unchanged; a server started through `serve.sh start` is reachable and `serve.sh stop` frees its port, so the command still dies with the process group the new call line starts.
- [ ] `test_fixture.py` and `test_checkout.py` cases that ran `run.sh` run `run-command.py` and keep their assertions (including the `CF_PROBE` shellSetup case and the case that a command which `exec`s a long sleep is killed on timeout). `test_allow.py`'s `--with-run` case asserts the `python3` rule for `run-command.py` and no `bash .../run.sh` rule. The `test_task_clones_migration.py` opt-in cases still pass: an old-path `bash .../run.sh *` rule still triggers the `--with-run` group, and the group's current-path rule is the `python3` one.
- [ ] `test_allow_coverage.py` passes: every prompt call of `run-command.py` is covered by an allow rule, and `test_allow.py::test_no_script_name_equals_a_bot_module` passes.
- [ ] (respec 1) No prompt, doc, template comment, or script header or message names the script `run.sh` (scope: `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `templates/`, `README.md`, `CLAUDE.md`, and header comments and messages under `scripts/`; the frozen `migrations/` is excluded, and `tests/` is outside this search: tests that legitimately keep old-path `run.sh` rule rows or resolver fixtures keep them, and tests of the changed name are covered by Scope 3's rule), and the `references/common.md` call line is the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-command.py"` form. (review reads the prose; `test_allow_coverage.py` runs the call lines)
- [ ] The usage line is checked by the model's `{script}` stderr pattern, so it names `run-command.py` and a usage line naming `run.sh` fails the `py` tests.
- [ ] `scripts/run.sh` no longer exists: `Scratch.run("scripts/run.sh", ...)` is not used by any test, and the repo lint, `test_load_budget.py`, and `test_allow_coverage.py` pass.
- [ ] A command whose pipe reader closes early sees the default SIGPIPE disposition, as under `run.sh`: `yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"` prints `141` and nothing on stderr for both impls. (model) (rework 1)
- [ ] A `shellSetup` whose pipeline fails in a stage before the last (`false | true`) counts as failed: the script exits 2 with `run-command.py: shellSetup failed: <setup>` and the command does not run, as `run.sh` under `pipefail` did. (model) (rework 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: Scope named a stale `allow.sh` header edit, and criterion 62's search scope included `tests/`, which legitimately keeps old-path `run.sh` rows.
- Changed: the allow bullet now says `allow.py` needs no edit; criterion 62 drops `tests/` from the search.
- No branch work exists; nothing else changes.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-287-review-6.md; passed tips: none; bounced tip: 9351d8b1ffb8556ac59ab98e7ffc048f6960bea7

### Required fixes
- [x] scripts/run-command.py:55 - Before the `os.execvp` calls, restore the default dispositions Python ignores: `signal.signal(signal.SIGPIPE, signal.SIG_DFL)` and `signal.signal(signal.SIGXFSZ, signal.SIG_DFL)`. Add a model input whose command is `yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"`, expecting stdout `^141$`, exit 0, and empty stderr in every non-failing state. It prints `1` on the current port and `141` on `run.sh`, and it fails when the reset is removed.
  criterion: new: A command whose pipe reader closes early sees the default SIGPIPE disposition, as under `run.sh`: `yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"` prints `141` and nothing on stderr for both impls. (model)
- [x] scripts/run-command.py:22 - Start `WITH_SETUP` with `set -o pipefail; ` before the `eval`, as `run.sh` evaluated the setup under pipefail. Add a model state whose `shellSetup` is `"echo noise; false | true"`, expecting exit 2, stderr `^{script}: shellSetup failed: echo noise; false \| true$`, and no stdout for every command input. It fails when `set -o pipefail` is dropped (exit 0 and the command runs).
  criterion: new: A `shellSetup` whose pipeline fails in a stage before the last (`false | true`) counts as failed: the script exits 2 with `run-command.py: shellSetup failed: <setup>` and the command does not run, as `run.sh` under `pipefail` did. (model)
- [x] tests/acceptance/test_run_command.py:26 - Make the test check its "after a shell setup ran" claim. Assert `'shellSetup: ""' in text` before the replace. Run the command `echo $$ $CF_PROBE` and assert `out.split() == [str(proc.pid), "1"]` (precondition: `CF_PROBE` is unset before the edit). Before the fix, the break `setup = ""` at `run-command.py:51` prints only `<pid>` and the test still passes. After the fix, the same break makes the new assertion fail. Add a claim row for this claim to the mutation record.
