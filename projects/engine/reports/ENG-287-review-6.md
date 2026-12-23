# ENG-287 review 6

- Branch `eng-287-port-run-command`, tip `9351d8b1ffb8556ac59ab98e7ffc048f6960bea7`, base `origin/main` 76b6f1f (not stacked). Full review (first review of this ticket).
- Scratch: `worktrees/review-eng-287-port-run-command`.

## Blocking findings

1. `scripts/run-command.py:55-56` - correctness - The port `os.execvp`s bash straight from Python, and Python sets SIGPIPE (and SIGXFSZ) to SIG_IGN at startup. Ignored dispositions survive `exec`, and bash cannot un-ignore a signal it inherited as ignored. So every command run through `run-command.py` (every agent's toolchain call, and `serve.sh start`'s dev server) runs with SIGPIPE ignored. `run.sh` never did that. Reproduced in the scratch with the command `yes | head -1; echo "${PIPESTATUS[@]}"; grep SigIgn /proc/self/status`. Base `run.sh` prints `y`, `141 0`, `SigIgn: 0000000000000000`. The port prints `y`, `yes: standard output: Broken pipe` on stderr, `1 0`, `SigIgn: 0000000001001000` (bits 13 and 25 are SIGPIPE and SIGXFSZ). Why it matters: any `... | head` an agent runs now writes broken-pipe errors to stderr, and under `pipefail` it exits 1 where it exited 141. A producer that keeps going after a write error runs to the end instead of dying at the first write. This breaks criterion 3 ("its stdout and stderr appear unchanged") and the ticket's "keep the contract of `scripts/run.sh`". Direction: before the `execvp` calls, reset both signals with `signal.signal(signal.SIGPIPE, signal.SIG_DFL)` and `signal.signal(signal.SIGXFSZ, signal.SIG_DFL)`. Add a model input that both impls check: the command `yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"`, expected stdout `^141$`, exit 0, no stderr. It prints `141` on the archived `run.sh` and `1` on the current port, and it fails when the reset is removed from `run-command.py`.
   criterion: new: A command whose pipe reader closes early sees the default SIGPIPE disposition, as under `run.sh`: `yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"` prints `141` and nothing on stderr for both impls. (model)

2. `scripts/run-command.py:22-23` - correctness - `run.sh` evaluated the setup under `set -o pipefail` (its `set +eu` clears only `-e` and `-u`). `WITH_SETUP` runs the eval without pipefail, so a `shellSetup` whose pipeline fails before its last stage no longer counts as failed. Reproduced with setup `false | true`. The base's eval fails, so `run.sh` exits 2 with `shellSetup failed`. The port's `WITH_SETUP` runs the command (prints `port-ran-command`) with exit 0. The input is the owner's `REPO.md` `commands.shellSetup`, which production reads. Why it matters: a setup failure (for example a `curl ... | bash` installer or `nvm ... | grep` stage that fails) goes unreported, and the command then runs without its toolchain. That breaks criterion 4's "a `shellSetup` that fails exits 2" for this input. Direction: start `WITH_SETUP` with `set -o pipefail; ` before the eval. The child `bash -c "$cmd"` still does not inherit it, as under `run.sh`. Add a model state whose `shellSetup` is `"echo noise; false | true"`, with exit 2, the `shellSetup failed` stderr line, and no stdout for every command input. It fails when `set -o pipefail` is dropped (exit 0, the command runs).
   criterion: new: A `shellSetup` whose pipeline fails in a stage before the last (`false | true`) counts as failed: the script exits 2 with `run-command.py: shellSetup failed: <setup>` and the command does not run, as `run.sh` under `pipefail` did. (model)

3. `tests/acceptance/test_run_command.py:26-34` - test - The name `test_the_command_is_the_same_process_after_a_shell_setup_ran` claims a shell setup ran, but no assertion checks that. `text.replace('shellSetup: ""', ...)` is a silent no-op if the template's line ever changes. The setup's effect (`CF_PROBE=1`) is never read. So with `run-command.py:51` broken to `setup = ""` (setup ignored), the direct-exec path runs and the test still passes. The claim row in implementer-5 for `test_run_command.py:26` cites `test_run_command.py:34`, and that line checks only the pid, not the setup claim. Direction: assert `'shellSetup: ""'` is in `text` before the replace. Run the command `echo $$ $CF_PROBE` and assert `out.split() == [str(proc.pid), "1"]`. Precondition: the scratch REPO.md holds `shellSetup: ""`, so `CF_PROBE` is unset before the edit. Before the fix, the `setup = ""` break at `run-command.py:51` prints `<pid>` and the test still passes. After the fix, the same break prints `<pid>` with no `1`, and the new assertion fails. The record needs a claim row for "after a shell setup ran" that cites the new assertion.

## Acceptance criteria

1. Model passes for `sh` before the `.py`, and for both impls after: pass on the implementer's record. I did not run it (no acceptance runs in review). `origin.commit` 76b6f1f is the PR base, and its tree holds `scripts/run.sh` (`git show origin/main:scripts/run.sh` works). `models/run.json` exists, so the missing-model check has nothing to report for `run`.
2. Usage exit 2 naming `run-command.py`, missing dir exit 1 with nothing run: pass (model rows `usage-no-args`, `usage-one-arg`, `missing-dir`; code at `run-command.py:39-46`).
3. Exit-code passthrough and unchanged streams: **fail**. Exit 0 and 3 pass through (model), but streams change for a pipeline whose reader closes early (finding 1).
4. Setup export reaches the command, failing setup exits 2 with the message, setup output discarded, trailing comment handled, separate-bash mutation recorded: **fail** for a setup that fails inside a pipeline (finding 2). Every case the model states passes.
5. Single-space join: pass (`several-args-*` rows; `" ".join` at `run-command.py:51`).
6. Same process as the caller (`$PPID` == test pid), locate failure exit code: pass (`test_run_command.py:20-24`, `:36-45`).
7. `plugin.script_cmd("run")` returns `[sys.executable, <abs run-command.py>]`: pass (`test_run_command.py:49-50`).
8. `test_serve.py` unchanged and passing: pass on the implementer's full-suite record. `test_serve.py` is not in the diff. The `serve.sh` call line is `setsid python3 "$here/run-command.py" "$dir" "$cmd"`, and exec keeps the setsid pid.
9. `test_fixture.py` and `test_checkout.py` switched with assertions unchanged, `test_allow.py` asserts the python3 rule and no `run.sh`, migration opt-in uses the python3 current-path rule: pass by reading the diff.
10. `test_allow_coverage.py` passes, and the bot-module name test passes: pass (ran as part of lint).
11. (respec 1) No prompt, doc, or script header names `run.sh`, and the `common.md` call line is the python3 form: pass. `git grep run.sh` over the scoped dirs prints nothing, and I read every changed prose line.
12. Usage line checked by the `{script}` pattern: pass (model rows; the implementer's record has a "usage names run.sh" break).
13. `scripts/run.sh` gone, no test uses `Scratch.run("scripts/run.sh")`, lint, load budget, and allow coverage pass: pass.
14. No INVARIANTS.md regressions: pass (below).

## Invariants

- Rules agree across agents: holds. Every `run.sh` mention in agents, commands, and references became `run-command.py`, and no stale statement is left.
- Plugin paths stay portable: holds. The new call lines use `${CLAUDE_PLUGIN_ROOT}`.
- Merging stays gated: holds. No gh calls were added.
- State upgrades are never skipped: holds. No REPO.md field or state format changed, and migrations are untouched.
- No owner answer is lost: holds. `bot/` is untouched.

## Spec checklist

- Key surfaces: the `RENAMES` and `run-command.py` names match design M7 (Ported script). Scope: nothing out of scope is implemented (`serve.sh` keeps its shell form, and the allow table is untouched). No invented constants. Engine-invariant items hold as above.

## Lint and mutation record

- `commands.lint` passes in the scratch (shellcheck present at `/usr/bin/shellcheck`).
- `mutation-items.sh check` over `origin/main` with `ENG-287-implementer-5.md`: nothing printed apart from `skipped tests/acceptance/models/run.json: unrecognized test file kind`, so every item has a row and the hash is current. The model's transitions are covered by the record's model-break table. By reading, the claim rows check their claims, except `test_run_command.py:26` (finding 3).

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## Non-blocking notes

- `WITH_SETUP` keeps the setup and command in shell variables `setup` and `cmd`, so a `shellSetup` that assigns a global `cmd` would replace the command. `run.sh` had the same exposure for `setup` but not for the command (`"$*"`). `~/.nvm/nvm.sh` assigns neither at top level. Using a less common name (or `set -- "$cmd"` and `"$1"`) would close it.
- The implementer report's added unverified assumption says the setup can see `$1` and `$2`. `shift 2` removes them, so it sees no positional parameters, as under `run.sh`. Only the report is wrong. Nothing shipped is affected.
- `scripts/plugin.py:66` also `os.execvp`s and so passes the same ignored SIGPIPE to whatever it runs. That code predates this diff and is out of scope, but worth a BACKLOG item.
- Implementer's follow-ups (whitespace inside the quotes and escaped `\"` in `shellSetup`; the missing-dir stderr wording) are fine as BACKLOG items.

## Coverage

- Read the whole diff: `scripts/run-command.py`, `scripts/serve.sh`, the deleted `scripts/run.sh`, `tests/acceptance/models/run.json`, `test_run_model.py`, `test_run_command.py`, `test_allow.py`, `test_checkout.py`, `test_fixture.py`, `test_task_clones_migration.py`, and the prose in the 7 prompt files. Compared against siblings `scripts/locate.py:11-31` (plugin import, `script_cmd` subprocess, `return done.returncode`) and `tests/acceptance/test_locate_model.py`. Conventions match.
- REPO.md Review checklist: Every diff (no REPO.md field change, no migration needed, plugin paths, rule agreement), Engine prompts (call lines run in a headless pass with `${CLAUDE_PLUGIN_ROOT}`), and Scripts (usage header against parsing and exits; no git or destructive steps; nothing relies on the login PATH beyond `bash` and `python3`, as before).
- No UI in the diff, and `commands.preview` is empty, so there was no UI inspection. No acceptance tests were run (review rule); acceptance results are from the implementer's record.

## Required fixes

- [ ] scripts/run-command.py:55 - Before the `os.execvp` calls, restore the default dispositions Python ignores: `signal.signal(signal.SIGPIPE, signal.SIG_DFL)` and `signal.signal(signal.SIGXFSZ, signal.SIG_DFL)`. Add a model input whose command is `yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"`, expecting stdout `^141$`, exit 0, and empty stderr in every non-failing state. It prints `1` on the current port and `141` on `run.sh`, and it fails when the reset is removed.
  criterion: new: A command whose pipe reader closes early sees the default SIGPIPE disposition, as under `run.sh`: `yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"` prints `141` and nothing on stderr for both impls. (model)
- [ ] scripts/run-command.py:22 - Start `WITH_SETUP` with `set -o pipefail; ` before the `eval`, as `run.sh` evaluated the setup under pipefail. Add a model state whose `shellSetup` is `"echo noise; false | true"`, expecting exit 2, stderr `^{script}: shellSetup failed: echo noise; false \| true$`, and no stdout for every command input. It fails when `set -o pipefail` is dropped (exit 0 and the command runs).
  criterion: new: A `shellSetup` whose pipeline fails in a stage before the last (`false | true`) counts as failed: the script exits 2 with `run-command.py: shellSetup failed: <setup>` and the command does not run, as `run.sh` under `pipefail` did. (model)
- [ ] tests/acceptance/test_run_command.py:26 - Make the test check its "after a shell setup ran" claim. Assert `'shellSetup: ""' in text` before the replace. Run the command `echo $$ $CF_PROBE` and assert `out.split() == [str(proc.pid), "1"]` (precondition: `CF_PROBE` is unset before the edit). Before the fix, the break `setup = ""` at `run-command.py:51` prints only `<pid>` and the test still passes. After the fix, the same break makes the new assertion fail. Add a claim row for this claim to the mutation record.

## Verdict

verdict: REQUEST_CHANGES
tip: 9351d8b1ffb8556ac59ab98e7ffc048f6960bea7
text-only: no
