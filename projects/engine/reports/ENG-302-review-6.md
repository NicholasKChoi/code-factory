# ENG-302 review 6

- Branch `eng-302-port-fold-knowledge`, tip `c8ff891615fd18df12d9bc75d68aa15fb0b51d0e`, base `origin/main` = `c4a1099df1b306d8d2d0c2dd2762187f0e46f759`. Full review (first review of this ticket).
- Scratch `review-eng-302-port-fold-knowledge`; diff `git diff origin/main...HEAD` (6 files: `scripts/fold-knowledge.sh` renamed to `scripts/fold-knowledge.py`, `tests/acceptance/models/fold-knowledge.json`, `tests/acceptance/test_fold_knowledge_model.py`, `tests/acceptance/test_allow_coverage.py`, `commands/manage.md`, `commands/upgrade.md`).

## Blocking findings

None.

## Acceptance criteria

1. Model passes for `sh` on the live `.sh` before the `.py`, both after; covers Scope item 1; `origin.commit` the base tip: **pass**. `origin.commit` is `c4a1099`, which is `origin/main`. Commit `d731fe8` adds only the model and test (no `.py`). The implementer's record shows 37 OK (18 sh, 18 py, 1 origin). By reading, every Scope item 1 case has a state or transition: no argument and empty argument from `*` (exit 1, `usage: {script} <FACTORY_DIR>$`, `to: =`); `no-projects` (exit 1, `^no projects/ under \S+$`, tree unchanged); `bare` (`nothing to fold`); `fold-new`/`fold-onto` (title, marker, append without H1, sources removed, `changed:` order); `empty-files` (headings and comment, table rules, zero bytes, empty CONTEXT; listed in `changed:`, `by hand:` follows); `context-new`/`context-onto`/`context-project-only` (case-insensitive exact heading, empty sections dropped, PROJECT.md created or appended); `two-projects` (sorted order, `NOTES.txt` skipped); a `folded-*` rerun for every fold; `exits` [0, 1].
2. Knowledge files appended under the marker, or the root created with its title, source deleted: **pass**. The `folded-new`/`folded-onto` trees pin the whole content, and `holds` compares the whole tree, so a kept source or a missing marker fails.
3. CONTEXT sections routed by heading: **pass**. `CONTEXT` uses `COMPONENT MODEL`, `key Surfaces`, `Design Docs`, plus `Key surfaces area`, which goes to PROJECT.md. The implementer recorded the drop-`.lower()` and swap-route breaks failing.
4. Empty file deleted and appends nothing; rerun prints `nothing to fold` with no change: **pass** (`empty-files-run`, `folded-*-run` with `to: =`).
5. Missing argument, empty argument, and no `projects/` exit 1 with their stderr and write nothing: **pass** (`scripts/fold-knowledge.py:13-19`; the model's `to: =` on all three).
6. A test asserts the `.sh` is absent while the `.py` is present; the missing-model check passes: **pass**. `test_fold_knowledge_model.py:180` asserts the `.sh` is gone, and `:181` errors when the `.py` is missing (see notes). `modelcheck.py:27` lists `fold-knowledge`, and the model exists. The implementer records `test_modelcheck.py` 35 OK.
7. Shebang `#!/usr/bin/env python3`, docstring names `.py` and no `.sh`, runs without the exec bit: **pass**. The file mode is 100644, and the `py` impl runs it through `sys.executable`. Asserted at `:183-185`.
8. No `fold-knowledge.sh` in commands/references/agents/pipelines/docs/templates/README; the call line has the quoted `python3 "${CLAUDE_PLUGIN_ROOT}/..."` form: **pass**. A grep of the tree finds the name only in the two prompt lines, both `.py`. `commands/manage.md:184` matches the form exactly.
9. `test_allow_coverage.py` green, `test_load_budget.py` passes: **pass** (I ran both inside `commands.lint`: 20 OK, 8 OK).
10. Other pre-existing tests keep their assertions; `commands.lint` passes: **pass**. The only pre-existing test edit is the one call line in `test_allow_coverage.py:153`, which Scope item 3 allows. Lint exit 0.
11. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: holds. `manage.md` and `upgrade.md` change together. No other statement in `agents/`, `commands/`, `pipelines/`, or `references/` names the script.
- Merging stays gated: holds. The script makes no gh or git call.
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}` kept).
- State upgrades are never skipped: not matched by Paths. No format, layout, or REPO.md field changes.
- No owner answer is lost: not touched. Nothing in `bot/` reads the script or its messages.

## Contract and correctness

- The port is behavior-identical. The module body is the heredoc unchanged. `if len(sys.argv) < 2 or not sys.argv[1]` matches bash `${1:?}` (unset or empty), with exit 1 and stderr. `os.path.isdir(os.path.join(root, "projects"))` matches `[[ -d $dir/projects ]]`. The destructive `os.unlink` still runs only after `append_root` returns, so a failed write raises before the unlink, as at the base.
- The docstring line it adds ("Exits 1 on a missing or empty argument, or a directory with no projects/.") is true of `:13-19`.
- Spec-checklist: no Key surfaces touched, nothing out of scope, no invented constant, and the plugin-root reference is kept.
- `mutation-items.sh check` over `origin/main` with implementer report 5: exit 0, with no missing item or stale hash (it skipped the `.json` model as a non-test kind). The claim rows for `:178` are present.
- REPO.md Review checklist, Every diff and Scripts: the usage header matches the parsing. No git commands. The staging rule does not apply. The destructive step fails closed. Engine prompts: the call line keeps the Plugin script calls shape (the coverage test is green). Bot and Hook: not touched.

## Lint

`commands.lint` run in the scratch: `bash -n`, `py_compile`, `shellcheck -S warning`, `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK), and `migration-check.sh`, exit 0. No issues.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

- `test_fold_knowledge_model.py` follows `test_allow_model.py:102-104` (a `ModelOriginTest` beside the `ModelCase`) and the ModelCase `state_`/`is_`/`input_` method shape. The `state_*` one-liners are the methods ModelCase looks up by name, not repeated test blocks; the shared work is already in the `build`/`holds` helpers.
- Mixed file modes in `scripts/*.py` (8 are 100755, 24 are 100644), so 100644 follows existing practice.

## Non-blocking notes

- `tests/acceptance/test_fold_knowledge_model.py:181`: the "port stands in its place" claim fails through a `FileNotFoundError` from `open` rather than an assertion. The test still goes red when the `.py` is missing, and it is the only guard then, since the `py` model tests are generated only when the file exists. An explicit `self.assertTrue(os.path.isfile(...))` before the open would make the failing line an assertion.
- The implementer's follow-up is correct: the `isdir` skip at `scripts/fold-knowledge.py:60` is an equivalent mutant, because `os.path.exists` on `projects/NOTES.txt/INVARIANTS.md` returns False. The `NOTES.txt` part of `two-projects` therefore cannot fail. The ticket requires it, so it stays. File the `[follow-up ENG-302]` BACKLOG item as reported.
- Dropping `python3 -I` means `PYTHONPATH` can now shadow `re`. The ticket accepts this explicitly.

## Coverage

- Reviewed all 6 changed files in full, plus `tests/acceptance/modelcheck.py` (stream matching, impl generation), `scripts/allow.py` BASE (emits the `.py` rule), and `tests/acceptance/test_allow_model.py` as the sibling.
- Not run, per review rules: the model test and `test_modelcheck.py`. I judged them by reading and by the implementer's run record.
- No UI and no `commands.preview`, so there was no UI inspection.
- LSP: not available.

## Verdict
verdict: APPROVE
tip: c8ff891615fd18df12d9bc75d68aa15fb0b51d0e
