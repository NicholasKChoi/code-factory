# ENG-286 implementer report 5

Ticket ENG-286, branch `eng-286-port-locate`, tip `ecb0600954c6414b5e9dc4573e6bde67f2ad6e84`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-286-port-locate`. Base `origin/main` 5351180519d178bd78d64707de780835537982d9. One commit.

## Files touched
- `scripts/locate.py` (new, mode 644 like `code-repo.py`): the port. Docstring is the old header verbatim (it never named `locate.sh`). Calls `plugin.script_cmd("code-repo")` as a subprocess and passes its failing exit through. Reads the config through a child `python3 -c` with the old one-liner, so a non-object or invalid config gives the interpreter's traceback and exit 1 as before.
- `scripts/locate.sh`: deleted.
- `scripts/run.sh`: call line is now `python3 "$(dirname "$0")/locate.py"`.
- `commands/drive.md`, `file.md`, `init.md` (call line and the two prose mentions), `manage.md` (call line and the Call shape bullet), `upgrade.md`: switched to `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/locate.py"`. The upgrade.md check list had no `locate.sh` line, only the call.
- `tests/acceptance/models/locate.json` (new): stateful, 13 states, 6 inputs, 39 transitions, 4 impossible pairs, exits 0, 1, 128. `origin.commit` is the base tip.
- `tests/acceptance/test_locate_model.py` (new): `ModelCase` subclass `LocateModel`, plus `ModelOriginTest`.
- `tests/acceptance/test_locate.py`: runs `locate.py`. New tests: empty env ignored, stubbed `code-repo.py` found beside the script and run, failing `code-repo` not turned into success, `script_cmd("locate")` names the `.py` and the docstring has no `locate.sh`.
- Pre-existing tests switched from `scripts/locate.sh` to `scripts/locate.py`, assertions unchanged: `test_checkout.py:test_locate_and_run_work_from_inside_a_created_checkout`, `test_code_repo.py:test_locate_exits_non_zero_and_prints_no_state_dir`, `test_fixture.py:test_parent_factory_vars_do_not_leak`, `test_task_clones_migration.py` (locate call near line 212), `test_python_allow_rules_migration.py` (`COPIED` now `locate.py`; docstring names the copied files), `test_allow_coverage.py` (line 105 call text, line 196 rule key).
- `test_allow_coverage.py:test_pinned_shapes_hold_in_both_interpreters`: the locate assertion was inside the loop over `.py` and `.sh` and keyed `locate.sh`, which no longer exists. It is now one assertion after the loop, `base["locate.py"] == [Rule("python3", None, False)]`. The expected value is unchanged. Allowed by the ticket line on `test_allow_coverage.py` ("take the key and call form that exist once `locate.py` does").
- Not edited: `test_allow.py` (its fake-script `locate.sh` cases test allow's own resolver), migrations.

## Model quirks recorded (BACKLOG candidates for the PR report; the port keeps them)
- A config that is invalid JSON, or a JSON list, string, number, or null, exits 1 with a Python traceback. The model pins the 3.12 invalid-JSON traceback (13 lines, loose on paths and line numbers); a different interpreter's traceback would need new patterns.
- A non-string `stateDir` is printed through `str()`: `5` gives `<code>/5`, `null` gives `<code>/None`.
- `CODE_FACTORY_DIR` set from outside a git repo still exits 128, because `code-repo` runs first.
- A relative `CODE_FACTORY_DIR` is used as is.

## Tests
- `python3 scripts/test-parallel.py`: 128 of 129 modules passed. The one failure was `test_allow_coverage`, fixed as above, then re-run: 20 of 20 OK. `test_load_budget`: 8 OK.
- After the last edits, `test_locate*.py`: 87 OK.
- Lint stages run by hand: `bash -n` on scripts and migrations, `py_compile`, `shellcheck -S warning` (installed), `migration-check.py`. All clean. `commands.unit` (bot tests) was not run; no bot code changed.
- Codegen, build: not set.
- The model's `sh` impl: before the `.py` existed, all 39 `sh` transitions passed on the live `locate.sh`. After the delete, `sh` runs from the `origin.commit` copy and `py` from `locate.py`; both pass.
- Invariants encoded: env wins over config and empty env counts as unset; code repo comes from `code-repo`, not the cwd (`LocateInsideStateTest`); a failing `code-repo` is not success; default and legacy rules; `scripts/locate.sh` is gone.

## Doc claims
- `scripts/locate.py` docstring: the old `locate.sh` header verbatim; it holds with the model's transitions.
- Comment in `scripts/locate.py` above `READ_STATE_DIR`: "Run as a child so a config that is not a JSON object ends the script with the interpreter's own traceback and exit 1, as it always has; reading it in-process would change both." True per the `config-invalid` and `config-list` transitions.
- `commands/init.md`, `commands/manage.md`: only the script name changed.

## Pinned outputs
The model pins what `locate.sh` returns, as observed on the base: stdout and stderr patterns per transition in `tests/acceptance/models/locate.json`. The traceback lines are listed under quirks above.

## Mutation checks
`mutation-items.sh` line: `at ecb0600954c6414b5e9dc4573e6bde67f2ad6e84 1ad52d505ae1bd55`. It skips `models/locate.json` ("unrecognized test file kind"), so I broke model rows by hand too. Breaks ran in scratch `mutate-ENG-286` (tests run there, never in the task checkout). Provisioning: none needed (stdlib only, no codegen). `tree-record.py` on the task checkout before and after: status listing empty, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times; they match.

| item | break | failing line |
|---|---|---|
| tests/acceptance/test_locate.py:42 | claim: empty env var is ignored; `scripts/locate.py`: keep `CODE_FACTORY_DIR=""` as a path (`state is None` tests) | tests/acceptance/test_locate.py:44 |
| tests/acceptance/test_locate.py:44 | same break | tests/acceptance/test_locate.py:44 |
| tests/acceptance/test_locate.py:75 | claim: runs the sibling `code-repo.py`; `scripts/locate.py`: `repo = "/other"` | tests/acceptance/test_locate.py:78 |
| tests/acceptance/test_locate.py:78 | same break | tests/acceptance/test_locate.py:78 |
| tests/acceptance/test_locate.py:80 | claim: a failing `code-repo` is not success; `scripts/locate.py`: drop the returncode check | tests/acceptance/test_locate.py:83 |
| tests/acceptance/test_locate.py:83 | same break | tests/acceptance/test_locate.py:83 |
| tests/acceptance/test_locate.py:87 | claim: `script_cmd` names the `.py`; `scripts/plugin.py`: `RENAMES` maps `locate` to `loc` | tests/acceptance/test_locate.py:88 |
| tests/acceptance/test_locate.py:88 | same break | tests/acceptance/test_locate.py:88 |
| claim tests/acceptance/test_locate.py:87 | docstring names no `locate.sh`; `scripts/locate.py`: docstring starts "locate.sh prints" | tests/acceptance/test_locate.py:90 |
| tests/acceptance/test_locate.py:90 | same break | tests/acceptance/test_locate.py:90 |
| tests/acceptance/test_locate.py:96 | `scripts/locate.py`: default dir `.claude/code-factory-x` | tests/acceptance/test_locate.py:96 |
| tests/acceptance/test_locate_model.py:142 | claim: live `.sh` gone; add `scripts/locate.sh` | tests/acceptance/test_locate_model.py:143 |
| claim tests/acceptance/test_locate_model.py:142 | `.py` exists; remove `scripts/locate.py` | tests/acceptance/test_locate_model.py:144 |
| tests/acceptance/test_locate_model.py:143 | add `scripts/locate.sh` | tests/acceptance/test_locate_model.py:143 |
| tests/acceptance/test_locate_model.py:144 | remove `scripts/locate.py` | tests/acceptance/test_locate_model.py:144 |
| tests/acceptance/test_checkout.py:327 | default dir `.claude/code-factory-x` | tests/acceptance/test_checkout.py:327 |
| tests/acceptance/test_fixture.py:37 | same break | tests/acceptance/test_fixture.py:37 |
| tests/acceptance/test_allow_coverage.py:196 | `scripts/allow.py`: `("locate", "")` becomes `("locate", " *")` | tests/acceptance/test_allow_coverage.py:196 |
| tests/acceptance/test_allow_coverage.py:228 | same break | tests/acceptance/test_allow_coverage.py:228 |

Model rows, by hand (the model file is not listed by the script): config before env fails `test_py_env_wins`; legacy used without the `.git` test fails `repo-`, `env-empty-`, and `inside-legacy_and_default`; relative `stateDir` not joined fails `repo-`, `env-empty-`, and `inside-` for `config_relative`, `config_number`, and `config_null`; a failed config read swallowed fails the `config_invalid` and `config_list` transitions.

The ticket's `test_allow_coverage.py:105` change is a literal in a parser test (the `locate` call parse); I did not break it separately.

## Invariant check
Rules agree across agents: every prompt call is one form, and no `locate.sh` remains outside frozen migrations and `test_allow.py` fake scripts. Plugin paths stay portable: `${CLAUDE_PLUGIN_ROOT}` kept. Merging stays gated: `locate` only prints a path.

## Unverified assumptions
None added. The archived `locate.sh` finds the archived `code-repo.py` by its own location; the model's `sh` transitions passed that way.

## Defects fixed in this ticket's code
None found beyond the `test_allow_coverage` fix above.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: ecb0600954c6414b5e9dc4573e6bde67f2ad6e84
