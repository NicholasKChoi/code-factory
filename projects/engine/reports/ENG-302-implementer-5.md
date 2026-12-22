# ENG-302 implementer report 5

- Ticket ENG-302, branch `eng-302-port-fold-knowledge`, tip `c8ff891615fd18df12d9bc75d68aa15fb0b51d0e`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-302-port-fold-knowledge`.
- Base `origin/main` = `c4a1099df1b306d8d2d0c2dd2762187f0e46f759` (the model's `origin.commit`).
- Commits in the ticket's order: model (passes on live `.sh`, 18 sh tests), `.py` (model passes both impls), callers plus `.sh` delete, one model follow-up.

## Files touched

- `tests/acceptance/models/fold-knowledge.json` (new): 16 states, inputs `run` / `no-argument` / `empty-argument`, 18 transitions, exits [0, 1].
- `tests/acceptance/test_fold_knowledge_model.py` (new): `ModelCase` subclass; each state is a whole tree of files (`TREES`), builders write it, predicates compare it; plus `ModelOriginTest` (`.sh` gone, `.py` present with shebang and docstring).
- `scripts/fold-knowledge.py` (new): the heredoc as module body, argument and `projects/` checks in Python.
- `scripts/fold-knowledge.sh` (deleted).
- `commands/manage.md`: call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fold-knowledge.py" "$FACTORY_DIR"`.
- `commands/upgrade.md`: allow-rule check list entry `fold-knowledge.sh` to `fold-knowledge.py`.
- `tests/acceptance/test_allow_coverage.py`: synthetic call line becomes `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/fold-knowledge.py`.

## Tests run

- `test_fold_knowledge_model.py`: 37 tests OK (18 sh, 18 py, 1 origin). The `sh` impl runs the copy at `origin.commit` from history once the `.sh` is gone.
- `test_allow_coverage.py` 20 OK, `test_load_budget.py` 8 OK, `test_modelcheck.py` 35 OK, `test_model.py` 11 OK, `bot/tests` 163 OK (66 skipped, discord.py absent).
- Invariants encoded: source files deleted after folding; marker and title present; routing of CONTEXT sections case-insensitively by exact heading; empty bodies append nothing but the source is still removed and listed; rerun prints `nothing to fold` with no file change; usage / no-projects exits write nothing; sorted slug order; changed paths relative, once each.
- No acceptance spec file was added (the model test is the unit-level pin). No `acceptanceSetup` is set.

## Pre-existing tests edited

- `tests/acceptance/test_allow_coverage.py:test_base_rules_cover_the_prompt_scripts_and_push_and_rebase_need_with_prs`: only the call line `bash ...fold-knowledge.sh` became `python3 ...fold-knowledge.py` (Scope item 3 rule). The `len(calls) == 7` and other assertions are unchanged.

## Doc claims

- `scripts/fold-knowledge.py` docstring is the old header with the name changed plus a last line "Exits 1 on a missing or empty argument, or a directory with no projects/." True: the first two `if` blocks at the top of the file exit 1.
- `commands/manage.md` and `commands/upgrade.md`: name change only.

## Pinned outputs (recorded as the `.sh` behaves)

- A new PROJECT.md written from a CONTEXT.md split starts with two blank lines (`"\n\n<!-- from CONTEXT.md -->..."`): `context-new-run`, `context-project-only-run`.
- A heading that merely starts with a repo section name (`## Key surfaces area`) goes to PROJECT.md: `context-new-run`.
- With the old shell, a missing argument prints the bash prefix `<path>: line 11: 1: usage: ...`; the model pattern is `usage: {script} <FACTORY_DIR>$` unanchored at the start so both impls match.

## Mutation checks

`at c8ff891615fd18df12d9bc75d68aa15fb0b51d0e e72dc4c1ab548ff8`

Ran in scratch `mutate-ENG-302` (scratch of the task branch at the tip; no provisioning needed, stdlib only; every break was reset with `git checkout --`). `tree-record.sh` of the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, equal.

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_fold_knowledge_model.py:178 | the four breaks below, one per claim | none | tests/acceptance/test_fold_knowledge_model.py:180 |
| claim tests/acceptance/test_fold_knowledge_model.py:178: the live `.sh` is gone | create `scripts/fold-knowledge.sh` | none | tests/acceptance/test_fold_knowledge_model.py:180 |
| claim tests/acceptance/test_fold_knowledge_model.py:178: the port stands in its place | move `scripts/fold-knowledge.py` away | none | tests/acceptance/test_fold_knowledge_model.py:181 |
| tests/acceptance/test_fold_knowledge_model.py:180 | create `scripts/fold-knowledge.sh` | none | tests/acceptance/test_fold_knowledge_model.py:180 |
| tests/acceptance/test_fold_knowledge_model.py:183 | shebang `#!/usr/bin/python3` | none | tests/acceptance/test_fold_knowledge_model.py:183 |
| tests/acceptance/test_fold_knowledge_model.py:184 | docstring usage line names `fold-knowledge` | none | tests/acceptance/test_fold_knowledge_model.py:184 |
| tests/acceptance/test_fold_knowledge_model.py:185 | add `fold-knowledge.sh` to the docstring | none | tests/acceptance/test_fold_knowledge_model.py:185 |

Model rows (not `mutation-items` items; each break in `scripts/fold-knowledge.py`, failing test of the model, failing check named by its own line pattern):

| criterion | break | failing model test |
|---|---|---|
| sorted slug order | `sorted(..., reverse=True)` | test_py_two_projects_run (line 2 `changed: projects/beta/...` vs alpha) |
| exact heading, case-insensitive | drop `.lower()` | test_py_context_new_run, context_onto_run |
| repo heading match substring/other alternative | match without lowercase on raw head | same two |
| empty rule | remove `if empty(text): return` | test_py_empty_files_run, test_py_context_project_only_run |
| table rules count as empty | table-rule clause `False` | test_py_bare_run and others |
| comment-only / heading-only | drop `startswith("#")` clause | test_py_empty_files_run |
| root file exists: append | `os.path.exists(dest)` to `False` | fold_onto, context_onto, two_projects |
| root rstrip | drop `.rstrip("\n")` | same three |
| no PROJECT.md written for empty | `if kept or True` | test_py_empty_files_run |
| routing swapped | swap repo/proj | context_new, context_onto, context_project_only |
| empty project section dropped | `kept = proj` | context_new, context_onto, empty_files |
| empty repo section dropped | drop the filter on `repo` | context_new, context_onto |
| changed once each | no `dict.fromkeys` | test_py_two_projects_run |
| paths relative | print absolute | all fold runs |
| source unlinked | drop `os.unlink` | empty_files, fold_new, fold_onto, two_projects |
| `nothing to fold` | `if not changed and False` | bare and all folded-* runs |
| no projects/ check | `if False` | test_py_no_projects_run |
| empty-string argument (rejected alternative: treat as `len(argv) < 2` only) | `if len(sys.argv) < 2:` | test_py_empty_argument in 16 states |
| exit code 1 on usage | `sys.exit(2)` | no_argument, empty_argument |

## Build, lint

- `commands.lint` steps run: `bash -n` of all `.sh`, `py_compile` of `bot scripts tests`, `shellcheck -S warning` (installed, exit 0), `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.sh` (exit 0). `commands.unit` OK. No codegen or build set.

## Invariant check

- No owner answer is lost: grep of `bot/`, `hooks/`, `tests/` found no reader of the script or its messages; no bot change.
- Rules agree across agents: `manage.md` and `upgrade.md` change together; grep of `agents/ pipelines/ references/ docs/ templates/ README.md` finds no `fold-knowledge.sh`.
- Merging stays gated, plugin paths portable (`${CLAUDE_PLUGIN_ROOT}` kept), state upgrades: no format change, no migration.
- `scripts/allow.py` `BASE` table left as is (emits the `.py` rule).
- No module in `scripts/` is named `os`, `re`, or `sys` (checked).

## Unverified assumptions

None added.

## Defects fixed in code this ticket adds

None.

## Out-of-scope findings

- BACKLOG candidate `[follow-up ENG-302]`: `scripts/fold-knowledge.py` skips non-directory entries under `projects/` with an `isdir` check, but that skip is unobservable (a file entry has no `INVARIANTS.md` child, so processing it would change nothing). The model keeps the `projects/NOTES.txt` case as the ticket requires, but no break can fail it; this one guard is an equivalent mutant.
- Quirk: a PROJECT.md created from CONTEXT sections begins with two blank lines. Recorded, not fixed.

## Verdict
verdict: needs_review
tip: c8ff891615fd18df12d9bc75d68aa15fb0b51d0e
