# ENG-304 implementer report 7

- Ticket ENG-304, branch `eng-304-port-pull-main`, tip `38a9bfd436c03db3862e2d9cced39a0a0c484a03`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-304-port-pull-main`. Commits on top of `origin/main` (5351180).
- Fresh checkout (no pre-call record, no own-commit check needed).

## Files touched

- `scripts/pull-main.py` (new): the port; code repo found via `plugin.script_cmd("code-repo", path)`; guard git failures exit with git's status; fetch runs in its own process group, 60 s, TERM then KILL after 5 s.
- `scripts/pull-main.sh`: deleted.
- `tests/acceptance/models/pull-main.json` (new): 18 states, 5 inputs, `origin.commit` e6cba9ea448213bf3a7c11069465684cdc810c32 (on main, holds `pull-main.sh` and `code-repo.py`; not the base tip).
- `tests/acceptance/test_pull_main_model.py` (new): `ModelCase` subclass; states are fact tuples read off the scratch repo, so predicates are disjoint; plus a test that the `.sh` is gone and the `.py` exists.
- `tests/acceptance/test_pull_main.py`: `SCRIPT` to `.py`; skip rows now generated from `load_model` transitions (a model state with no `case_<state>` fails); snapshot also covers the index, and untracked files with contents; new tests for ahead, exact git status on guard failure, per-case usage messages, shebang, docstring.
- `commands/manage.md`: Reconcile call line now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.py" "$FACTORY_DIR" <baseBranch>`.
- `commands/upgrade.md`: allow-check entry `pull-main.py`.
- `tests/acceptance/test_allow_coverage.py`: the pull-main call line names the `.py` (form `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.py" ...`).

## Tests run

- `test_pull_main_model.py`: 45 pass. Run once with the live `.sh` present (sh impl = live file) and once at the final state: `.sh` deleted, sh impl replayed from e6cba9e via `git archive`, py impl live; both OK.
- `test_pull_main.py`: 23 pass. `test_modelcheck.py` 35 pass, `test_allow_coverage.py` pass, `test_load_budget.py` pass, `commands.unit` OK (66 skipped: discord.py absent locally).
- Invariants encoded: fast-forward with no merge commit and untracked files not blocking; every skip leaves HEAD, index, tree, branches, and untracked files unchanged; `current` for at-tip and ahead; exit 2 with a message naming `pull-main.py`, no stdout; guard failure exits with git's own status, no stdout; the argument's own repo is never the one pulled.
- No acceptance spec outside the unit-style `tests/acceptance` modules was added; the files above were each run alone (`python3 -m unittest discover -s tests/acceptance -p <file>` via `run.sh`, `commands.acceptanceSetup` empty).

## Pre-existing tests edited

- `test_pull_main.py`: `SCRIPT` path (Scope item 3 rule). The two separate tests `test_an_untracked_file_the_commit_would_overwrite_skips_and_survives` and `test_unfetchable_origin_skips` became table rows (the row set derives from the model; the survival check is inside the extended snapshot), `test_bad_arguments_and_unresolvable_path_exit_nonzero` and `test_a_failing_git_guard_stops_the_script_without_pulling` were tightened (exact status, messages). Allowed by criteria 3, 5, 6 of the ticket (skip rows from the model; messages naming the script; git's own status).
- `test_allow_coverage.py:test_base_rules_cover_the_prompt_scripts_and_push_and_rebase_need_with_prs`: call line `.sh` to `.py` form only; count 7 unchanged.

## Doc claims

- `scripts/pull-main.py` docstring: the old header with `pull-main.sh` to `pull-main.py` and `code-repo.sh` to `code-repo`, otherwise verbatim; checked by `test_the_docstring_names_the_py_and_no_sh_script`.
- `fetch()` docstring: "Runs the fetch in its own process group, so a hang kills git and its remote helper alike." True: `start_new_session=True` and `os.killpg`.
- `git()` docstring: "a failure ends the script with git's status, as `set -e` did, unless `tolerate`". True per `pull-main.py:git`.
- Model state text in `pull-main.json` and the module docstring of `test_pull_main_model.py` describe `facts()` and the builders.

## Pinned outputs

None beyond the model's regexes (`pulled <12 hex> -> <12 hex>`, `current <12 hex>`, each `skipped:` text), which the `.sh` printed at e6cba9e.

## Mutation checks

`mutation-items.sh` line: `at 38a9bfd436c03db3862e2d9cced39a0a0c484a03 b9e5df84c25f574c`. The model JSON is listed by the script as "unrecognized test file kind"; its transitions are run by the 45 model tests, and two extra breaks on them are in the last rows.

Breaks ran in scratch `mutate-ENG-304` (a checkout of the branch, plus a scratch-only commit of the test file as it was then), provisioned only by `checkout.sh scratch` (stdlib only; no install, no codegen). `tree-record.py` on the task checkout before the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing; after removing the scratch: identical hash, empty listing. Every break was reset with `git checkout --` before the next. After the table was built I deleted one assertion (`assertNotIn(git_status, (0, 1, 2))`, a control no production break can fail) and committed; no other test line changed.

| item | break (file:change) | failing line |
|------|---------------------|--------------|
| tests/acceptance/test_pull_main.py:85 | `scripts/pull-main.py` current check drops the `--is-ancestor` branch, so ahead is not current | tests/acceptance/test_pull_main.py:90 |
| claim tests/acceptance/test_pull_main.py:85 is current | same break | tests/acceptance/test_pull_main.py:90 |
| claim tests/acceptance/test_pull_main.py:85 changes nothing | `git branch extra` before printing `current` | tests/acceptance/test_pull_main.py:91 |
| tests/acceptance/test_pull_main.py:90 | `old[:7]` in the current line | tests/acceptance/test_pull_main.py:90 |
| tests/acceptance/test_pull_main.py:91 | `git branch extra` before printing `current` | tests/acceptance/test_pull_main.py:91 |
| tests/acceptance/test_pull_main.py:93 | `git()` returns None on failure instead of exiting (maps a guard failure into the pull) | tests/acceptance/test_pull_main.py:101 |
| claim tests/acceptance/test_pull_main.py:93 exits with git's status | `sys.exit(1)` in `git()` (rejected alternative: exit 1) | tests/acceptance/test_pull_main.py:101 |
| claim tests/acceptance/test_pull_main.py:93 prints no line | `git()` prints `skipped: tracked changes` then exits with git's status | tests/acceptance/test_pull_main.py:102 |
| tests/acceptance/test_pull_main.py:101 | `sys.exit(1)` in `git()` | tests/acceptance/test_pull_main.py:101 |
| tests/acceptance/test_pull_main.py:105 | usage branch returns 1 | tests/acceptance/test_pull_main.py:118 |
| claim tests/acceptance/test_pull_main.py:105 exits 2 | usage branch returns 1 | tests/acceptance/test_pull_main.py:118 |
| claim tests/acceptance/test_pull_main.py:105 names the script | `die` prefix `pull-main.sh:` | tests/acceptance/test_pull_main.py:120 |
| claim tests/acceptance/test_pull_main.py:105 no stdout | `die` prints to stdout | tests/acceptance/test_pull_main.py:119 |
| tests/acceptance/test_pull_main.py:116 | row (argv=[]) usage returns 1; row bad name: `check-ref-format` check removed; row nowhere: `isdir` check removed; row outside: `find_repo` failure returns the path | tests/acceptance/test_pull_main.py:118, :118, :120, :118 |
| tests/acceptance/test_pull_main.py:118 | usage branch returns 1 | tests/acceptance/test_pull_main.py:118 |
| tests/acceptance/test_pull_main.py:119 | `die` prints to stdout | tests/acceptance/test_pull_main.py:119 |
| tests/acceptance/test_pull_main.py:120 | `die` prefix `pull-main.sh:`; `isdir` check removed | tests/acceptance/test_pull_main.py:120 |
| tests/acceptance/test_pull_main.py:126 | create `scripts/pull-main.sh`; shebang `#!/usr/bin/python3` | tests/acceptance/test_pull_main.py:127, :130 |
| claim tests/acceptance/test_pull_main.py:126 sh is gone | create `scripts/pull-main.sh` | tests/acceptance/test_pull_main.py:127 |
| claim tests/acceptance/test_pull_main.py:126 py starts with the shebang | shebang `#!/usr/bin/python3` | tests/acceptance/test_pull_main.py:130 |
| tests/acceptance/test_pull_main.py:127 | create `scripts/pull-main.sh` | tests/acceptance/test_pull_main.py:127 |
| tests/acceptance/test_pull_main.py:130 | shebang `#!/usr/bin/python3` | tests/acceptance/test_pull_main.py:130 |
| tests/acceptance/test_pull_main.py:132 | docstring usage line `pull-main`; `(was pull-main.sh)` appended; `code-repo.sh` in docstring | tests/acceptance/test_pull_main.py:135, :136, :137 |
| claim tests/acceptance/test_pull_main.py:132 names the py | docstring usage line `pull-main` | tests/acceptance/test_pull_main.py:135 |
| claim tests/acceptance/test_pull_main.py:132 no sh script | `(was pull-main.sh)` appended; `code-repo.sh` in docstring | tests/acceptance/test_pull_main.py:136, :137 |
| tests/acceptance/test_pull_main.py:135 | docstring usage line `pull-main` | tests/acceptance/test_pull_main.py:135 |
| tests/acceptance/test_pull_main.py:136 | `(was pull-main.sh)` appended to the docstring | tests/acceptance/test_pull_main.py:136 |
| tests/acceptance/test_pull_main.py:137 | `code-repo.sh` in the docstring | tests/acceptance/test_pull_main.py:137 |
| tests/acceptance/test_pull_main.py:205 | `skip()` returns 3 | tests/acceptance/test_pull_main.py:205 |
| tests/acceptance/test_pull_main.py:207 | per skip row: detached text, each of the six markers removed from `MARKERS`, tracked-changes text, not-fast-forwardable text, fetch check removed (unreachable, diverged, untracked-in-the-way rows) | tests/acceptance/test_pull_main.py:207 |
| tests/acceptance/test_pull_main_model.py:258 | create `scripts/pull-main.sh`; move `pull-main.py` away | tests/acceptance/test_pull_main_model.py:259, :260 |
| tests/acceptance/test_pull_main_model.py:259 | create `scripts/pull-main.sh` | tests/acceptance/test_pull_main_model.py:259 |
| tests/acceptance/test_pull_main_model.py:260 | move `pull-main.py` away | tests/acceptance/test_pull_main_model.py:260 |
| choice: untracked files do not block (rejected alternative) | status with `--untracked-files=normal` | tests/acceptance/test_pull_main.py `test_untracked_files_do_not_block` `assertTrue(... "pulled")` |
| choice: fast-forward, no merge commit (rejected alternative) | `merge --no-ff` | tests/acceptance/test_pull_main.py `test_fast_forwards_a_clean_checkout_behind_origin` HEAD equals new |
| choice: act on the code repo, not the argument's (rejected alternative) | `repo = path` | `test_a_checkout_path_resolves_to_the_main_checkout`, `test_the_factory_dir_acts_on_the_code_repo` |
| model transition pull-detached (py) | skip text `skipped: detached` | `test_py_pull_detached` stdout regex |
| model transition pull-untracked-in-the-way (py) | pull-failed skip replaced by `pass` | `test_py_pull_untracked_in_the_way` stdout regex |

## Build, lint

- codegen, build: not set. Lint (`commands.lint` text, run via `run.sh`): `bash -n` over `migrations/*.sh`, `py_compile` for `bot/*.py scripts/*.py tests/acceptance/*.py`, `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.py`: all pass; shellcheck is not installed, the command skips it with a note. The `bash -n` loop alone was rerun without a pipe and printed ok.

## Invariant check

Merging stays gated: no `gh` call. Plugin paths portable: the call line keeps `${CLAUDE_PLUGIN_ROOT}`. Rules agree across agents: manage.md and upgrade.md names updated together; grep of `commands/ references/ agents/ pipelines/ docs/ templates/ README.md bot/ hooks/ scripts/ tests/` finds no `pull-main.sh` other than the model's `origin.path` and the model test's `.sh`-is-gone assertions. State upgrades, owner answers: untouched. The grep for readers of a `pull-main.sh:` message found none.

## Unverified assumptions added

None added to the ticket; the ticket already lists the two it relies on (the fake: the test run uses real git; the 60 s kill is not waited out by a test).

## Defects fixed

None in pre-existing code.

## Out-of-scope findings and notes

- `.claude/code-factory/REPO.md` Conventions still says `pull-main.sh`; that is the ticket's On merge edit, done by the manager. (I briefly edited it by accident and restored the original.)
- Quirk the model records and the port keeps: a failing `merge-base --is-ancestor` (exit other than 1) is treated as "false" in both branches, so a corrupt object store reports `not fast-forwardable`. Backlog item `[follow-up ENG-304]`.

## Verdict
verdict: needs_review
tip: 38a9bfd436c03db3862e2d9cced39a0a0c484a03
