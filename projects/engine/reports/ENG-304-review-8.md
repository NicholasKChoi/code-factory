# ENG-304 review 8

Branch `eng-304-port-pull-main`, tip `38a9bfd436c03db3862e2d9cced39a0a0c484a03`, base `origin/main` (5351180). Full review (first review of this ticket). Scratch `review-eng-304-port-pull-main`.

## Blocking findings

1. `tests/acceptance/test_pull_main_model.py:6-8` - contract (text) - the module docstring says "Every state builder starts from the clean checkout on main, makes origin's main one commit (remote.txt) ahead, and then applies its own change". `state_ahead` -> `build("ahead")` (`:72-74`) commits local.txt and returns before origin gets any commit, so for `ahead` origin is not advanced. A doc sentence the diff adds that the code contradicts. Facts to keep: builders start from the clean checkout on main; origin's main gets one commit (remote.txt); each builder then applies its own change; a state's facts are all it differs by. Direction: replace the sentence with exactly:
   "Every state builder starts from the clean checkout on main, makes origin's main one commit (remote.txt) ahead (except `ahead`, which instead commits local.txt to the checkout and leaves origin as it is), and then applies its own change, so a state's facts are all it differs by."
2. `tests/acceptance/test_pull_main_model.py:69` - contract (text) - the `build` docstring "Origin's main gets remote.txt, which `relation` says whether the checkout also holds." is false for `relation="ahead"` (`:72-74`: origin gets nothing; the checkout gets local.txt) and does not cover `diverged`'s local.txt. Facts to keep: origin's main gets remote.txt; `relation` says whether the checkout also holds it. Direction: replace the docstring with exactly:
   "Origin's main gets remote.txt unless `relation` is `ahead`; `relation` says what the checkout holds: remote.txt too (`at`), a local.txt commit origin lacks (`ahead`, `diverged`), or neither (`behind`)."
3. `tests/acceptance/test_pull_main_model.py:258` - test - the name `test_the_live_sh_is_gone_and_the_py_exists` makes two claims (the live `.sh` is gone; the `.py` exists), but the Mutation checks of `ENG-304-implementer-7.md` hold only item rows for `:258`, `:259`, `:260` and no `claim tests/acceptance/test_pull_main_model.py:258` row. A name claim with no claim row is blocking (the other added tests at `test_pull_main.py:85, :93, :105, :126, :132` do have claim rows). Direction: in the next implementer report's Mutation checks, add `| claim tests/acceptance/test_pull_main_model.py:258 the live sh is gone | create scripts/pull-main.sh | tests/acceptance/test_pull_main_model.py:259 |` and `| claim tests/acceptance/test_pull_main_model.py:258 the py exists | move pull-main.py away | tests/acceptance/test_pull_main_model.py:260 |` (rerun those two breaks, or cite the existing item-row runs if neither the test nor the code changed since). No code change.

## Acceptance criteria

1. Model passes for `sh` (from `origin.commit`, `.sh` gone) and `py`; covers Scope item 1; loads without `ModelError`: pass on the record. `origin.commit` e6cba9e is reachable from `origin/main`, and `pull-main.sh`/`code-repo.py` there are identical to the base. `test_pull_main.py:10` calls `load_model` at import and `commands.lint` imports nothing from it, so the load is checked when the module runs; the implementer ran the model test with the `.sh` live and again replayed from e6cba9e (45 pass each). The model has all 18 required states (behind, at-tip, ahead, diverged, wrong-branch, detached, staged, unstaged, six markers, origin-unreachable, untracked-clear, untracked-in-the-way), plus the four exit-2 inputs, and `exits` [0, 2]. Not run by review (common.md Processes).
2. Fast-forward, no merge commit, untracked files do not block: pass. `test_pull_main.py:59-60` (HEAD == new, `--merges --count` 0), `:78-83`; model `pull-untracked-clear`. Rejected-alternative rows: `merge --no-ff`, `--untracked-files=normal`.
3. Each skip case prints one `skipped:` line, exits 0, leaves HEAD, index, tree, and branches unchanged; rows come from `load_model`: pass. `test_pull_main.py:11` and `:211-212` generate one test per model `skipped:` transition, `:199-201` fails a state with no `case_`, and the snapshot at `:30-39` covers HEAD, status, worktree diff, index diff, `refs/heads`, README, and untracked contents.
4. `current` at the tip and ahead; nothing changes: pass. `:62-67`, `:85-91`; model `pull-at-tip`, `pull-ahead`.
5. Exit 2 with a `pull-main.py` message on stderr and no stdout for the four bad inputs: pass. `:105-120` table, plus model transitions `usage`, `invalid-branch`, `not-a-directory`, `no-code-repo` with `{script}` messages.
6. A failing guard git command exits with git's status and prints no line: pass. `:93-103` compares with the real `git status` exit status under a corrupt index; `pull-main.py:84-92` exits with `done.returncode`.
7. Path may be the code repo, a checkout, or the state dir, and acts on the main checkout: pass. `:69-76`, `:140-147`; `find_repo` goes through `plugin.script_cmd("code-repo", path)` (`pull-main.py:48`), as a subprocess, never by import.
8. The missing-model check passes with the `.sh` gone; a test asserts `.sh` absent and `.py` present: pass. `pull-main` is in `modelcheck.BASE_NAMES` and `models/pull-main.json` exists; `test_pull_main_model.py:258-260`.
9. Shebang, docstring names `pull-main.py` with no `pull-main.sh` or `code-repo.sh`, runs without the exec bit: pass. The file mode is 100644 and the tests run it as `python3 <path>` (`fixture.py:95-100`). A diff of the docstring against the old header shows exactly the two allowed name changes.
10. `test_allow_coverage.py` passes with the `.py` call line; the `.sh` rule is not printed: pass (run inside `commands.lint`, 20 OK). `allow.py:61` emits the `.sh` rule only while the file exists.
11. No `pull-main.sh` in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, `README.md`, and the call line uses the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.py"` form: pass. `manage.md:669`, `upgrade.md:68`. A grep finds no other mention outside the model's `origin.path` and the tests' gone-assertions.
12. Other pre-existing tests keep their assertions, and load budget, allow coverage, and lint pass: pass. `test_allow_coverage.py:157` changes only the call line, and the count of 7 stays. The `test_pull_main.py` edits are the `SCRIPT` rename, skip rows taken from the model (criterion 3), tighter status and message checks (criteria 5 and 6), and two separate tests folded into model rows whose old checks the snapshot keeps. These are the rules the implementer names. `commands.lint` exit 0.
13. No INVARIANTS.md regressions: pass (below).

## Invariants

- Rules agree across agents: holds. manage.md and upgrade.md change together, and nothing else names the script.
- Plugin paths stay portable: holds. The call line keeps `${CLAUDE_PLUGIN_ROOT}`.
- Merging stays gated: holds. No `gh` call, and no PR is opened.
- State upgrades are never skipped: not touched (no templates, migrations, or state format change).
- No owner answer is lost: not touched (no `bot/` change).

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so no bot ran.

## Lint

`commands.lint` exit 0: bash -n, py_compile, shellcheck (where present), test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-304-implementer-7.md` exited 0 with no item findings. The only output was that it skipped the model JSON as an unrecognized test file kind, and the record covers that file with two transition breaks. The hash is current. I read the failing lines: each is the item's own assertion. The claim-row gap is finding 3.

## Correctness trace (port vs `.sh`)

The marker loop exits with git's status when `rev-parse` fails, like `set -e`. `symbolic-ref` treats any failure as detached HEAD, like `|| skip`. A failing `status` exits with git's status, like an assignment under `set -e`. The fetch runs in its own session, gets TERM at 60 s and KILL 5 s later, uses the same refspec and `--no-auto-maintenance`, and discards stderr. This matches GNU `timeout`, which signals its own process group. The two `merge-base --is-ancestor` calls treat any failure as false, the `.sh` quirk the implementer filed as a follow-up. `merge --ff-only` discards stdout and stderr. The shas are cut to 12 characters. I found no inverted condition and no changed output.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- `pull-main.py:48`: if `scripts/code-repo.py` were missing, `plugin.script_cmd` raises `FileNotFoundError`, which gives a traceback and exit 1 where the `.sh` gave exit 2. The file always ships, so no production run reaches this.
- `test_pull_main.py:127` and `test_pull_main_model.py:259` both assert the `.sh` is gone. The duplication is harmless.
- The generated `test_skips_<transition id>` tests (`test_pull_main.py:211-212`) have no separate claim rows. The per-row breaks under item `:207` check each one's claim (that state skips with its own reason).
- Follow-up from the implementer: a `merge-base --is-ancestor` error is read as "not fast-forwardable" (a `.sh` quirk kept on purpose). It belongs in BACKLOG as `[follow-up ENG-304]`.

## Coverage

Reviewed: `scripts/pull-main.py`, `scripts/pull-main.sh` (deleted, compared line by line), `tests/acceptance/models/pull-main.json`, `tests/acceptance/test_pull_main_model.py`, `tests/acceptance/test_pull_main.py`, `tests/acceptance/test_allow_coverage.py`, `commands/manage.md`, `commands/upgrade.md`. Context read: `modelcheck.py` (ModelCase, BASE_NAMES), `fixture.py` `run`/`old_scripts`, `plugin.script_cmd`, `allow.py:61`. Siblings compared: `scripts/ci-wait.py:34-36` (plugin import shape) and `scripts/retro-gather.py:529` (killpg). Review checklist: Every diff (no REPO.md field change, readers grepped, plugin paths correct), Engine prompts (the call line runs from manage.md Reconcile with `$FACTORY_DIR`, headless-safe), Scripts (the usage header matches the parsing and exits; every git call runs with `-C <repo>` after `find_repo` validates it; no destructive step). No LSP was used.

## Required fixes

- [ ] tests/acceptance/test_pull_main_model.py:6 - (text) Replace the sentence "Every state builder starts from the clean checkout on main, makes origin's main one commit (remote.txt) ahead, and then applies its own change, so a state's facts are all it differs by." with exactly:
  "Every state builder starts from the clean checkout on main, makes origin's main one commit (remote.txt) ahead (except `ahead`, which instead commits local.txt to the checkout and leaves origin as it is), and then applies its own change, so a state's facts are all it differs by."
- [ ] tests/acceptance/test_pull_main_model.py:69 - (text) Replace the docstring "Origin's main gets remote.txt, which `relation` says whether the checkout also holds." with exactly:
  "Origin's main gets remote.txt unless `relation` is `ahead`; `relation` says what the checkout holds: remote.txt too (`at`), a local.txt commit origin lacks (`ahead`, `diverged`), or neither (`behind`)."
- [ ] tests/acceptance/test_pull_main_model.py:258 - Add two claim rows to the next implementer report's Mutation checks: `claim tests/acceptance/test_pull_main_model.py:258 the live sh is gone` (break: create scripts/pull-main.sh; failing tests/acceptance/test_pull_main_model.py:259) and `claim tests/acceptance/test_pull_main_model.py:258 the py exists` (break: move pull-main.py away; failing tests/acceptance/test_pull_main_model.py:260). No code change.

## Verdict
verdict: REQUEST_CHANGES
tip: 38a9bfd436c03db3862e2d9cced39a0a0c484a03
text-only: no
