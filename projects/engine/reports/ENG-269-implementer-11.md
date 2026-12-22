# ENG-269 implementer report

- Ticket: ENG-269 (Port code-repo.sh to code-repo.py), first pass (no Rework sections; Re-specs 1 to 4 are folded into Scope).
- Branch: `eng-269-port-code-repo`, tip `958dc13ba5019398ec7c692f33fa6c8d3c256ac6`, one commit on `origin/main` 5defc1a.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-269-port-code-repo` (newly created, so no own-commit check applied).
- Prerequisites: git 2.43 (`--path-format` needs 2.31 or later), python3, shellcheck all present. No runtime declaration to compare.

## Order followed (port recipe)

1. Wrote `tests/acceptance/models/code-repo.json` and `tests/acceptance/test_code_repo_model.py`, then ran them against the live `.sh`. All 10 `sh` transitions passed; only `ModelOriginTest` failed, as it should while the `.sh` existed.
2. Added `scripts/code-repo.py`. 20/20 transitions passed (sh + py).
3. Switched every caller.
4. Deleted `scripts/code-repo.sh`. `origin.commit` is the base tip, 5defc1afe077eceedabf073c16e802047a716d73.

## Files touched

- `scripts/code-repo.py` (new): the port. Its docstring is the old header with `code-repo.sh` renamed to `code-repo.py`, `Exit 128:` line included. Mode 0644.
- `scripts/code-repo.sh`: deleted.
- `tests/acceptance/models/code-repo.json` (new): the model. 4 states, 4 inputs, 10 transitions, exits `[0, 128]`.
- `tests/acceptance/test_code_repo_model.py` (new): the `ModelCase` subclass, plus `ModelOriginTest` (the `.sh` is gone and the `.py` exists).
- `scripts/checkout.sh`, `discovery.sh`, `drive-loop.sh`, `lock.sh`, `locate.sh`, `pull-main.sh`, `upgrade-plan.sh`: each call line changed from `bash "<dir>/code-repo.sh"` to `python3 "<dir>/code-repo.py"`, keeping each file's own dir spelling, capture, and `||` handling.
- `scripts/drive-loop.sh` (also): the `plugin_files` entry is now `code-repo.py`, and the header comment says "before code-repo.py".
- `scripts/pull-main.sh`, `scripts/upgrade-plan.sh` (two places), `scripts/init-state.sh`: header mentions renamed.
- `scripts/reconcile.py`: two docstring mentions renamed, and the `ReadFailed` prefix is now `code-repo.py: `.
- `scripts/run-pass.py`: the docstring mention renamed, and `PORTED = ("graph", "code-repo")`, so the failure text is `code-repo.py exit N` (design contract "Script names in other scripts' output").
- `agents/spec-gate.md`, `agents/ticket.md`, `commands/manage.md`: call lines now use `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.py" "$PROJECT_DIR"`.
- `commands/upgrade.md`: the allow-rule check list entry is now `code-repo.py`.
- Tests:
  - `tests/acceptance/test_code_repo.py`: switched to the `.py`, and gained the shebang/exec-bit test.
  - `test_checkout.py`, `test_drive_end_sweep.py`, `test_take_request.py`, `test_drive_loop.py`, `test_upgrade_plan.py`, `test_python_allow_rules_migration.py`, `test_run_pass.py`, `test_allow_coverage.py`, `bot/tests/test_discord.py`: file-name edits, detailed in the next section.
- `docs/guide.md`: not changed. "Where state lives" is still true of the port:
  - Resolution order: config first, then the parent of the git common dir (`code-repo.py:main`).
  - On failure: nothing on stdout, git's fatal text on stderr (stderr is not captured on the `rev-parse` call), and a non-zero exit (`return common.returncode`, which is 128).
  - It names the script without an extension.

## Pre-existing tests edited

Ticket rule used: Scope item 3 "Tests, as a rule: every test that names code-repo.sh as a file ... changes", plus the named items.

- `test_code_repo.py`:
  - `SCRIPT` and the `code_repo` run path changed to `code-repo.py`.
  - `header_exit_code` reads `ast.get_docstring` and matches `^Exit (\d+):`, not `^# Exit` before `set -euo`. The assertion that the header's code equals the real code is kept.
  - The ReadFailed prefix assertion is now `code-repo.py: `.
  - New test `test_script_is_a_python3_file_run_without_the_exec_bit`.
- `test_checkout.py:test_code_repo_header_names_task_and_scratch_checkouts_and_resolves_them`: the header now comes from the `.py` docstring (`ast`), and the run path is the `.py`. Same assertions.
- `test_drive_end_sweep.py` setUp, `test_take_request.py` setUp, `test_drive_loop.py` `PluginUpdateTest.scratch`, `bot/tests/test_discord.py` `scripts_dir` (and its docstring): the copy loop now copies `code-repo.py` beside `lock.sh`.
- `test_drive_loop.py` `LITERAL`: `code-repo.sh` changed to `code-repo.py`. `plugin_copy` and `driver_plugin` copy the whole scripts dir, so they need no edit.
- `test_upgrade_plan.py` `COPIED` and `test_python_allow_rules_migration.py` `COPIED`: `code-repo.py`. The "no code-repo script" row now removes `code-repo.py`.
- `test_run_pass.py:test_a_failed_callee_names_the_py_only_once_ported`:
  - The `code-repo` row now expects `code-repo.py` (file name).
  - I added a row `("stale-body", 5, "stale-body.sh")`. Without it, the test's "only once ported" claim would have no unported control. Please check this addition; it goes beyond a pure rename.
- `test_allow_coverage.py`: both tests failed once the `.sh` was gone, as the ticket allowed for ("edit it only if it fails").
  - `test_code_repo_rule_is_in_the_base_group_and_written_to_settings`: the rule is now `Bash(python3 <scripts>/code-repo.py *)`.
  - `test_a_nested_script_is_checked_against_the_rules`: its input call line is now `python3 ... code-repo.py`, and its `assertIn` names `code-repo.py`. This test checks the line against the real rules, and no `.sh` rule exists any more.
  - The synthetic strings in the `collect_calls` tests (lines 111 and 115) are unchanged, as Scope says.

## Tests run

- Model `test_code_repo_model.py`: on the live `.sh` before the `.py` existed, 10 transitions OK and 1 expected fail (origin). After the change, 21/21 OK.
- `python3 scripts/test-parallel.py` (whole acceptance suite, run once because tests in many modules changed): 121/121 modules passed in 273 s.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests OK, 66 skipped. discord.py is absent (REPO.md Tooling gaps), so the `bot/tests/test_discord.py` copy-loop edit was not exercised locally; CI runs it.
- Invariants these tests encode:
  - The config value wins over the common dir.
  - An empty or absent value falls back to the common-dir parent, including from a linked worktree.
  - A value is printed as stored.
  - A path outside any repo, or a missing path, gives empty stdout, a `fatal:` line on stderr, and exit 128.
  - The argument is used when given, and the cwd when not.
  - Each shell caller reaches the `.py`.
- No acceptance spec was added in the `acceptanceHarness` sense beyond the model and unit-style files above, all run inside the suite.

### Caller coverage (criterion 6)

Each row's break reverted that caller's line to `bash .../code-repo.sh` while the `.sh` was absent, and the named test then failed:

| caller | test | failure |
|---|---|---|
| checkout.sh | `test_checkout.InstallDocsTest.test_code_repo_header_names_task_and_scratch_checkouts_and_resolves_them` | assertion at `test_checkout.py:2123` (`bash: .../code-repo.sh: No such file`) |
| discovery.sh | `test_discovery.DiscoveryTest.test_every_scanner_is_due_without_state` | assertion at `test_discovery.py:49` (127 != 0) |
| drive-loop.sh | `test_drive_loop.DriveLoopTest.test_cost_totals` | error at `test_drive_loop.py:309`: the loop printed no log path, so the `drive` helper raised IndexError |
| lock.sh | `test_lock.LockTest.test_acquire_prints_acquired_and_writes_lock_under_fixture_state` | assertion at `test_lock.py:112` (127 != 0) |
| locate.sh | `test_locate.LocateTest.test_default_when_nothing_is_set` | error at `test_locate.py:42`: `locate()` runs with `check=True` and raised CalledProcessError |
| pull-main.sh | `test_pull_main.PullMainTest.test_fast_forwards_a_clean_checkout_behind_origin` | assertion at `test_pull_main.py:51` (2 != 0, "no code repo found") |
| upgrade-plan.sh | `test_upgrade_plan.UpgradePlanRuleTest.test_stops_at_the_first_unattended_no_and_lists_nothing_after_it` | assertion at `test_upgrade_plan.py:76` (2 != 0) |

### drive-loop plugin-updated (criterion 7)

- `test_drive_loop.PluginUpdateTest.test_a_script_removed_during_pass_1_ends_the_loop_with_a_request` has a `code-repo.py` row:
  - The fake plugin root holds only `code-repo.py` (from `plugin_copy`).
  - The loop runs pass 1 (`passes_run == 1`).
  - Removing the file ends the loop with `plugin-updated` and a drive request.
- At the base's list (`plugin_files` naming `code-repo.sh`), the same row fails at `test_drive_loop.py:2139` (exit 1, not 0). The loop stops at start with "the plugin install is incomplete: code-repo.sh is missing", not with `plugin-updated`.

## Doc claims

- `scripts/code-repo.py` docstring: the old header verbatim with the name changed:
  - "Usage: code-repo.py [path]   (default: the current directory)" is true: `main` uses `argv[0]` when it is non-empty, else `"."`.
  - "Exit 128: ... git's fatal text is on stderr and stdout is empty." is true: `return common.returncode` runs before any print, and the `rev-parse` stderr is not captured. Model transitions `outside` and `missing` show 128 on git 2.43.
  - "init-state.sh and checkout.sh record the code repo in the clone's config as code-factory.repo" is unchanged text about scripts this ticket does not port.
- Renames only, each sentence otherwise unchanged:
  - `scripts/init-state.sh` header: "read by code-repo.py".
  - `scripts/pull-main.sh` header: "is anything code-repo.py accepts".
  - `scripts/upgrade-plan.sh` header: "(code-repo.py, as lock.sh acquire resolves it)" and "a failed state-version.py, code-repo.py, or lock.sh status". The call at line 35 is `python3 "$scripts/code-repo.py"`.
  - `scripts/drive-loop.sh` comment: "At start, before code-repo.py and any lock". The `plugin_missing` check runs before the line-214 call.
  - `scripts/reconcile.py` docstring: "the code repo code-repo.py prints" and "1 `git fetch`, code-repo.py, or `gh` failed".
  - `scripts/run-pass.py` docstring: "(after `git fetch ...` in the code repo from code-repo.py)".
  - `bot/tests/test_discord.py` `scripts_dir` docstring: "real lock.sh and the code-repo.py it calls". `lock.sh:187` calls `code-repo.py`.
- Prompts:
  - `agents/spec-gate.md`, `agents/ticket.md`, `commands/manage.md`: call lines `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.py" "$PROJECT_DIR"`. `scripts/allow.py` emits the `python3 .../code-repo.py *` rule (seen in the `test_allow_coverage` output).
  - `commands/upgrade.md`: "`code-repo.py`: the nested call in the `ticket-lint.py --spec` lint ... is denied in a drive pass."
- `grep -rn code-repo.sh` over the tree now finds only:
  - test inputs (`test_allow_coverage.py:111,115,169`);
  - the negative assertions (`test_code_repo.py:84`, `test_code_repo_model.py:83`);
  - `models/code-repo.json` `origin.path`.

## Pinned outputs

None pinned from an engine. The model's patterns use fixed config values that I chose: `/cf-model/elsewhere` and `'  /cf-model/spaced  '`.

## Mutation checks

`at 958dc13ba5019398ec7c692f33fa6c8d3c256ac6 0d6dedc93dc0f04e`

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_allow_coverage.py:173 | `test_allow_coverage.py:62` `problems` label drops `{c.name}` | - | tests/acceptance/test_allow_coverage.py:173 |
| tests/acceptance/test_code_repo.py:78 | `scripts/code-repo.py:26` `return 0` -> `return 1` (the run fails) | - | tests/acceptance/test_code_repo.py:87 |
| claim tests/acceptance/test_code_repo.py:78 "a python3 file" | `scripts/code-repo.py:1` shebang -> `#!/usr/bin/python3` | - | tests/acceptance/test_code_repo.py:82 |
| claim tests/acceptance/test_code_repo.py:78 "run" | `scripts/code-repo.py:26` `return 0` -> `return 1` | - | tests/acceptance/test_code_repo.py:87 |
| claim tests/acceptance/test_code_repo.py:78 "without the exec bit" | `chmod 0755 scripts/code-repo.py` | - | tests/acceptance/test_code_repo.py:85 |
| tests/acceptance/test_code_repo.py:82 | `scripts/code-repo.py:1` shebang -> `#!/usr/bin/python3` | - | tests/acceptance/test_code_repo.py:82 |
| tests/acceptance/test_code_repo.py:83 | `scripts/code-repo.py:6` `Usage: code-repo.py` -> `Usage: code-repo` | - | tests/acceptance/test_code_repo.py:83 |
| tests/acceptance/test_code_repo.py:84 | `scripts/code-repo.py:6` usage gains "; was code-repo.sh" | - | tests/acceptance/test_code_repo.py:84 |
| tests/acceptance/test_code_repo.py:85 | `chmod 0755 scripts/code-repo.py` | - | tests/acceptance/test_code_repo.py:85 |
| tests/acceptance/test_code_repo.py:87 | `scripts/code-repo.py:26` `return 0` -> `return 1` | - | tests/acceptance/test_code_repo.py:87 |
| tests/acceptance/test_code_repo.py:109 | `scripts/reconcile.py:181` prefix back to `code-repo.sh: ` (base behavior) | base message | tests/acceptance/test_code_repo.py:109 |
| tests/acceptance/test_code_repo_model.py:82 | restore `scripts/code-repo.sh` from origin/main | - | tests/acceptance/test_code_repo_model.py:83 |
| claim tests/acceptance/test_code_repo_model.py:82 "the live sh is gone" | restore `scripts/code-repo.sh` | - | tests/acceptance/test_code_repo_model.py:83 |
| claim tests/acceptance/test_code_repo_model.py:82 "the py exists" | delete `scripts/code-repo.py` | - | tests/acceptance/test_code_repo_model.py:84 |
| tests/acceptance/test_code_repo_model.py:83 | restore `scripts/code-repo.sh` | - | tests/acceptance/test_code_repo_model.py:83 |
| tests/acceptance/test_code_repo_model.py:84 | delete `scripts/code-repo.py` | - | tests/acceptance/test_code_repo_model.py:84 |

### Criterion breaks over the model and callers (not mutation-items items)

| criterion | break (`scripts/code-repo.py` unless named) | alternative | test that failed | failing line |
|---|---|---|---|---|
| 2 config honored | `repo = ""` (config ignored) | ignore config | `test_py_config_cwd` | modelcheck.py:375 (stdout `.../code` vs `^/cf-model/elsewhere$`) |
| 2 empty falls back | `if not repo` -> `if config.returncode != 0` | key-present test, prints empty value | `test_py_empty_config_cwd` | modelcheck.py:375 (stdout `''`) |
| 2 worktree prints main | `--git-common-dir` -> `--show-toplevel` | the worktree's top level | `test_py_no_config_worktree` | modelcheck.py:375 |
| 3 value unchanged | `.rstrip("\n")` -> `.strip()` | strip whitespace | `test_py_spaced_config_cwd` | modelcheck.py:375 |
| 3 fail is empty + 128 | `return common.returncode` -> `print("."); return 0` | the old "." spec | `test_py_outside`, `test_py_missing` | modelcheck.py:371 (0 != 128) |
| 1 path arg used | `path = "."` always | cwd only | `test_py_outside` | modelcheck.py:371 |
| 1 cwd default | default `"."` -> `"/"` | another default | `test_py_no_config_cwd` | modelcheck.py:371 |
| 6 callers | see Caller coverage above | `.sh` call line | seven tests | as listed |
| 7 plugin_files | `drive-loop.sh` `code-repo.py` -> `code-repo.sh` | base list | `test_a_script_removed_during_pass_1_ends_the_loop_with_a_request` | test_drive_loop.py:2139 |
| run-pass name | `PORTED` back to `("graph",)` | base | `test_a_failed_callee_names_the_py_only_once_ported` | test_run_pass.py:1027 (`code-repo.sh exit 4`) |
| run-pass control | `what = f"{name}.py"` always | name every callee .py | same test | test_run_pass.py:1027 (`stale-body.py exit 5`) |

Where the checks ran:
- All breaks ran in the scratch `mutate-ENG-269` (`checkout.sh scratch ... mutate-ENG-269 eng-269-port-code-repo eng-269-port-code-repo`). The task checkout was clean and committed, so nothing was copied in.
- Provisioning: none was needed. The tests are stdlib only, `commands.codegen` is empty, and REPO.md Tooling gaps names nothing these tests use.
- Each break was reset with `git checkout -- .` (plus removing a restored `code-repo.sh`), then checked with `git diff --exit-code` and an empty `git status --porcelain`.
- Breaks driven by `/tmp/claude/implementer-ENG-269/mutate.py`.
- The scratch was removed with `checkout.sh remove`.
- `tree-record.py` on the task checkout before: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing). After: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing). They match.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- `commands.lint` (bash -n, py_compile, shellcheck -S warning, test_allow_coverage, test_load_budget, migration-check): exit 0.
- `shellcheck -S warning` on the eight edited shell scripts: clean.

## Invariant check

- No owner answer is lost: no bot code changed; only the copy list in `bot/tests/test_discord.py` changed.
- Merging stays gated: no PR command added.
- Rules agree across agents: all three prompt call lines and the upgrade.md list use the same `.py` form.
- Plugin paths stay portable: the call lines keep `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: only a comment changed in `init-state.sh`; no state format, layout, or REPO.md field changed.

## Unverified assumptions added

None. Tests run real git and fake none of it.

## Defects fixed in code this ticket adds or changes

None found.

## Out-of-scope findings

- `tests/acceptance/test_code_repo.py` `CallerCase.test_allow_exits_non_zero_and_writes_no_settings_file` runs `scripts/allow.sh`, which no longer exists (allow is ported to `allow.py`). It passes vacuously on bash's exit 127 and never reaches allow's code-repo call.
- `scripts/run-pass.py` `PORTED` held only `graph` before this change, while `batch-risk` (called at `run-pass.py:937`) is already ported. If that call's failure text is built from `what`, it still says `batch-risk.sh`. I did not trace whether `check=False` there ever prints it.

## Verdict
verdict: needs_review
tip: 958dc13ba5019398ec7c692f33fa6c8d3c256ac6
