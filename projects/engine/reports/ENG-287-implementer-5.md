# ENG-287 implementer report 5

- Ticket ENG-287, branch `eng-287-port-run-command`, tip `9351d8b1ffb8556ac59ab98e7ffc048f6960bea7`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-287-port-run-command` (base `origin/main` 76b6f1f)

## Files touched

- `scripts/run-command.py` (new): the port. Same contract as `run.sh`; it `exec`s one `bash -c` that evals the setup (output discarded) and then `exec`s `bash -c "$cmd"`, so the pid is kept and exports reach the command.
- `scripts/run.sh` (deleted).
- `scripts/serve.sh`: header sentence and `start` call line (`setsid python3 "$here/run-command.py" "$dir" "$cmd"`).
- `tests/acceptance/models/run.json` (new): 5 states (`no-setup`, `exports`, `comment`, `no-repo-md`, `failing`), 9 inputs, 29 transitions; `origin.commit` 76b6f1f76f3eb8f6225db287142a3ae693fed01f (the base tip).
- `tests/acceptance/test_run_model.py` (new): `ModelCase` plus a test that `run.sh` is gone and `run-command.py` exists.
- `tests/acceptance/test_run_command.py` (new): parent-pid test, same-pid-after-setup test, locate-failure exit code, `script_cmd("run")`.
- `tests/acceptance/test_fixture.py`, `test_checkout.py`: `scripts/run.sh` becomes `scripts/run-command.py`, assertions unchanged.
- `tests/acceptance/test_allow.py`: the `--with-run` loop expects `run-command.py` and adds `assertNotIn("run.sh", allow)`.
- `tests/acceptance/test_task_clones_migration.py`: the opt-in assertion checks the `python3 .../run-command.py *` rule (old-path `run.sh` input rules kept).
- `agents/{acceptance-test,implementer,review,suite}.md`, `commands/{init,manage}.md`, `references/common.md`: every `run.sh` mention becomes `run-command.py`; call lines are `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-command.py" ...`.

## Tests run

- Model checked against the live `run.sh` before the `.py` existed: 29 `sh` transitions passed. Only the origin test failed, as intended. After the port, both impls pass (59 tests, 1 origin test).
- `python3 scripts/test-parallel.py` on the full acceptance suite (run before the final two test-only commits): 141/141 modules passed. This includes `test_serve`, `test_allow_coverage`, `test_load_budget`, `test_fixture`, `test_checkout`, `test_allow`, `test_task_clones_migration`.
- After the last commits, `test_run_model.py` (59) and `test_run_command.py` (4) pass again.
- Invariants encoded: the model covers usage and exit 2, missing dir exit 1 with nothing run, locate failure exit 128, command exit passthrough, setup export reaching the command, setup output never leaking, failing setup giving exit 2 with the message and no command run, the trailing-comment rule, the single-space join, and the cd into `<dir>`.
- Pre-existing tests edited:
  - `test_fixture.py` and `test_checkout.py` (`test_locate_and_run_work_from_inside_a_created_checkout`): name only, per Scope 3.
  - `test_allow.py:test_without_the_flag_no_sandbox_key_and_flags_combine`: expects `run-command.py` instead of `run.sh`, per Scope 3.
  - `test_task_clones_migration.py:test_opt_in_detection_one_case_per_rule_shape`: the current-path rule is the `python3` one, per Scope 3.
- Pinned outputs: none.
- Acceptance specs: no spec of the `commands.acceptance` kind beyond the above unit-style files. `test_run_model.py` and `test_run_command.py` were run alone with `python3 -m unittest discover -s tests/acceptance -p <file>` (`commands.acceptanceSetup` is empty). Both pass.

## Doc claims

- `scripts/run-command.py` docstring: copy of the `run.sh` header with the name changed. True of the code: `os.chdir`, `shell_setup`, `WITH_SETUP`.
- Comment `# One bash evaluates the setup and then becomes the command, so what the setup exports reaches it.` True: `WITH_SETUP` evals then `exec bash -c "$cmd"` in one bash.
- Prompts: only the script name and call form changed (`git diff` of agents/commands/references).
- `git grep run.sh` over `agents commands pipelines references docs templates README.md CLAUDE.md scripts hooks bot` prints nothing.

## Mutation checks

`at 9351d8b1ffb8556ac59ab98e7ffc048f6960bea7 eba10aaf4553dbba`

Run in the `mutate-ENG-287` scratch (`checkout.sh scratch`, branch as ref), provisioned with nothing (stdlib-only Python, no install or codegen). `tree-record.py` of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times; the status listing was empty both times (everything committed). Breaks were reset with `git checkout -- <file>` and `git diff --exit-code` between each. The model JSON has no item lines; its transitions were checked by the breaks marked "model".

| Item | Break | Failing assertion |
|------|-------|-------------------|
| tests/acceptance/test_allow.py:118 | `scripts/allow.py` `script_rules` emits the `bash` rule unconditionally, so a `run.sh` rule appears | test_allow.py:118 (`'run.sh' unexpectedly found`) |
| tests/acceptance/test_checkout.py:333 | `run-command.py` sets `setup = ""` (setup ignored) | test_checkout.py:333 (`'' != '1'`) |
| tests/acceptance/test_fixture.py:114 | `run-command.py` runs the command as a child and `os._exit(0)` (exit code lost) | test_fixture.py:114 (`0 != 3`) |
| tests/acceptance/test_run_command.py:20 | see the claim row | test_run_command.py:24 |
| claim test_run_command.py:20, the command's parent is the caller of the script | `run-command.py` final `execvp` becomes `sys.exit(subprocess.run(["bash","-c",command]).returncode)` (child instead of exec) | test_run_command.py:24 (`3203266 != 3203169`) |
| tests/acceptance/test_run_command.py:24 | same break | test_run_command.py:24 |
| tests/acceptance/test_run_command.py:26 | see the claim row | test_run_command.py:34 |
| claim test_run_command.py:26, the pid is the same after a shell setup ran | `WITH_SETUP` ends `bash -c "$cmd"; exit $?` instead of `exec bash -c "$cmd"` | test_run_command.py:34 (`3184025 != 3184006`) |
| tests/acceptance/test_run_command.py:34 | same break | test_run_command.py:34 |
| tests/acceptance/test_run_command.py:36 | see the claim rows | test_run_command.py:44 |
| claim test_run_command.py:36, a locate failure exits with locate's code | `run-command.py` returns 1 instead of `done.returncode` | test_run_command.py:44 (`1 != 128`) |
| tests/acceptance/test_run_command.py:42 | `scripts/locate.py` drops its `code-repo` failure check so the located call succeeds | test_run_command.py:42 (`0 not greater than 0`) |
| tests/acceptance/test_run_command.py:44 | same as the claim row (return 1) | test_run_command.py:44 |
| tests/acceptance/test_run_command.py:45 | `run-command.py` prints `x` on a locate failure | test_run_command.py:45 (`'x\n' != ''`) |
| tests/acceptance/test_run_command.py:49 | see the item below | test_run_command.py:50 |
| tests/acceptance/test_run_command.py:50 | `scripts/plugin.py` `RENAMES` becomes `{"run": "run"}` (script_cmd raises FileNotFoundError at this call) | test_run_command.py:50 |
| claim test_run_command.py:49, script_cmd("run") is run-command.py | same break | test_run_command.py:50 |
| tests/acceptance/test_run_model.py:83 | see the claim rows | test_run_model.py:84 |
| claim test_run_model.py:83, the live `run.sh` is gone | `touch scripts/run.sh` | test_run_model.py:84 (`True is not false`) |
| claim test_run_model.py:83, `run-command.py` exists | `mv scripts/run-command.py scripts/x.py` | test_run_model.py:85 (`False is not true`) |
| tests/acceptance/test_run_model.py:84 | `touch scripts/run.sh` | test_run_model.py:84 |
| tests/acceptance/test_run_model.py:85 | `mv scripts/run-command.py scripts/x.py` | test_run_model.py:85 |
| tests/acceptance/test_task_clones_migration.py:736 | `scripts/allow.py` `WITH_RUN` drops `("run", " *")` | test_task_clones_migration.py:736 (`False != True`, case "graph and run rules at old paths") |

Model breaks (the transition ids in `run.json`, each failing on its own `_assert` in `modelcheck.py:_run_transition`):

| Break | Failing transitions |
|-------|---------------------|
| the setup runs in a separate bash from the command (the rejected alternative) | `probe-exports`, `probe-comment` (probe `unset`), plus the 5 `failing-*` rows (exit 3 not 2) |
| `" ".join` becomes `"".join` | `several-args-*` (`echoab: command not found`, 127) |
| usage line names `run.sh` | `usage-no-args`, `usage-one-arg` (stderr pattern) |
| setup failure exits 1 | the 5 `failing-*` rows (`1 != 2`) |
| setup output not discarded | `*-exports` rows (stdout `noise`) |
| greedy `(.*)` in the setup regex | `probe-comment` (`probe=2   # say hi`) |
| `os.chdir` replaced by `os.stat` | `print-dir-*` rows |
| missing dir exits 2 | `missing-dir` |
| REPO.md read without the isfile check | `*-no-repo-md` rows (traceback, exit 1) |

## Build, lint, codegen

- No codegen or build set. Lint: `bash -n` on all scripts, `py_compile` of `bot/*.py scripts/*.py tests/acceptance/*.py`, `shellcheck -S warning scripts/serve.sh`, `test_allow_coverage` and `test_load_budget` (both in the suite run), and `migration-check.py` all pass. `commands.unit` was not run separately (bot tests only; no bot file touched).
- Tooling: nothing missing. `commands.shellSetup` is empty; no nvm needed.

## Invariant check

- Plugin paths stay portable: prompts use `${CLAUDE_PLUGIN_ROOT}`. Migrations and `bot/run.py` are untouched.
- The allow table is untouched (no `allow.py` edit); `test_allow_coverage` passes.

## Unverified assumptions

- Ticket's own list is unchanged (real `nvm` setup; `execvp` keeps the pid, exercised by `test_run_command.py` and `test_serve.py`). One more is added by this port: the setup's `$1` and `$2` are visible to a `shellSetup` as the setup and command text, where `run.sh` gave it no positional parameters. The tests' stand-in setups do not read them.

## Defects fixed

None in earlier code. Quirks recorded from the `.sh` that stay and go to BACKLOG:

- `[follow-up ENG-287]` a `shellSetup` that has leading or trailing spaces inside the quotes keeps them, and a value with an escaped `\"` ends at the first inner quote (the regex is non-greedy). The model pins neither.
- `[follow-up ENG-287]` the missing-dir stderr text came from bash's `cd` (`run.sh: line 10: cd: ...`) and the port prints `run-command.py: cd: <dir>: No such file or directory`; the model matches only the `cd: ...: No such file or directory` tail.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 9351d8b1ffb8556ac59ab98e7ffc048f6960bea7
