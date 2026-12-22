# ENG-301 implementer report 3

- Ticket: ENG-301, port `decided.sh` to `decided.py` with a state-machine model
- Branch: `eng-301-port-decided`, tip `dd35144d07fddd3964b0f1d324eddbe3eafe39fb`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-301-port-decided`
- Base: `origin/main` = `c4a1099df1b306d8d2d0c2dd2762187f0e46f759` (the model's `origin.commit`)
- The checkout existed before the call with no `origin/eng-301-port-decided` ref and tip equal to the base, so the own-commit check was skipped.

## Files touched

- `scripts/decided.py` (new, renamed from `decided.sh`): the module docstring is the old header with `decided.sh` changed to `decided.py`. The heredoc body is unchanged apart from the name in the stderr prefix. The shell checks became Python: exit 2 when there are fewer than two arguments or any argument is empty, and exit 1 with `decided.py: <dir>/PROJECT.md not found`. The `bot/` and `scripts/` import paths come from `os.path.abspath(__file__)`.
- `scripts/decided.sh`: deleted.
- `tests/acceptance/models/decided.json` (new): 6 states, 12 inputs, 52 transitions, no `impossible` entries. `kind` is `one-shot`, `exits` is `[0,1,2]`, and `origin` is `scripts/decided.sh` at the base tip.
- `tests/acceptance/test_decided_model.py` (new): a `ModelCase` with `MODEL = "decided"`. It imports `PROJECT`, `DESIGN`, `GRAPH_HEAD`, `row`, and `item` from `test_decided.py`. Each state is an exact file set for the project dir.
- `tests/acceptance/test_decided.py`: the script path is now `.py` in two places, and one test is added.
- `agents/research.md`: the call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/decided.py" ...`.
- `commands/upgrade.md`: the allow-rule check list entry is `decided.py`.
- `templates/QUESTIONS.md`: the `Decided so far` comment names `scripts/decided.py`.

## Tests run

- `python3 -m unittest test_decided test_decided_model test_modelcheck` (from `tests/acceptance`): 149 tests, all pass. This includes the model on both impls, so each of the 52 transitions runs twice.
- The `sh` impl runs the old script extracted from the base commit, since `decided.sh` is now deleted. So the model proves `decided.py` against the base `decided.sh`.
- `test_allow test_plugin_callers test_plugin test_modelcheck`: 66 tests, pass. The `test_modelcheck` missing-model check passes for `decided`.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests, OK, 66 skipped (discord.py absent, per Tooling gaps).
- Invariants the tests encode:
  - Output order is project, then design, then answered.
  - Each line prints once.
  - Whitespace is folded.
  - `blocks` matches its first token only.
  - A task is found in `ARCHIVE.md` when it is missing from `TASK-GRAPH.md`.
  - A `none` milestone, no row, or no design file gives no design lines.
  - A state file that is not valid UTF-8, or a table with a bad cell count, exits 1.
  - A missing `PROJECT.md` exits 1.
  - Usage errors exit 2 and name `decided.py`.
  - The script writes no state file.
  - The script runs from another working directory.

## Pre-existing tests edited

- `tests/acceptance/test_decided.py:DecidedCase.decided` and `Exits.test_usage_errors_exit_2`: only the script path changed, `decided.sh` to `decided.py`. The ticket's Scope 4 allows this.
- No assertion text was changed. The one new test is `Exits.test_imports_resolve_from_another_working_directory`.

## Doc claims

- `scripts/decided.py` docstring: the old header with `decided.sh` changed to `decided.py`. It holds because the body keeps the same arguments, stdout forms, and exit codes.
- `agents/research.md:60`: "call `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/decided.py" "$PROJECT_DIR" <the item's blocks ids>`". It keeps the bare-call wording that was already there.
- `commands/upgrade.md:59`: the allow-rule entry `decided.py`.
- `templates/QUESTIONS.md:36`: "the research agent calls `scripts/decided.py`".
- Comments I wrote: a docstring on `DecidedModel._sh_path` in `test_decided_model.py` ("The old script imports `board` from `<scripts>/../bot`, which `old_scripts` does not extract."). It is true because `_extract_scripts` runs `git archive <commit> scripts` only (`fixture.py:191`).

## Pinned outputs

None. Every line the model pins comes from running the base `decided.sh`, and the model passes on both impls.

## Search for other scripts naming `decided.sh` (Scope 6)

- I grepped `agents commands templates docs README.md references pipelines hooks bot scripts tests migrations`.
- The only sites were the five the ticket lists: `agents/research.md`, `commands/upgrade.md`, `templates/QUESTIONS.md`, and two lines in `test_decided.py`.
- No script, `bot/` file, hook, migration, or prompt prints or parses the name `decided.sh`. So there is no message to change and no parser to widen.
- After the change, `grep decided.sh` finds only the model's `origin.path` (`scripts/decided.sh`), which is correct.
- `scripts/allow.py:60` already lists `decided`, so the allow table is untouched.

## Mutation checks

`mutation-items.sh` ran at `at dd35144d07fddd3964b0f1d324eddbe3eafe39fb 4bce53b286df0e5e`.

Breaks ran in the `mutate-301` scratch, which I created with `checkout.sh scratch` at the branch tip. I made no change to the task checkout. No dependencies needed installing; the tests are stdlib only. I re-created the scratch after each commit that changed a test file.

| item | break | alternative | failing line |
|------|-------|-------------|--------------|
| tests/acceptance/test_decided.py:136 | `scripts/decided.py`: `len(sys.argv) < 3` changed to `< 2`, so a project dir alone passes the check | | tests/acceptance/test_decided.py:136 (row `(p,)`, `0 != 2`) |
| tests/acceptance/test_decided.py:136 | `scripts/decided.py`: the `or "" in sys.argv[1:]` check removed | | tests/acceptance/test_decided.py:136 (rows `(p, "")` and `("", "ENG-1")`) |
| tests/acceptance/test_decided.py:145 | `scripts/decided.py`: `here = os.getcwd()` | the import path derived from the working directory | tests/acceptance/test_decided.py:149 |
| claim tests/acceptance/test_decided.py:145 the imports resolve (`board` and `mdtable`) | `scripts/decided.py`: the `sys.path.insert` of `../bot` replaced by `pass` | | tests/acceptance/test_decided.py:149 |
| claim tests/acceptance/test_decided.py:145 from another working directory | `scripts/decided.py`: the design file read from `design/<ms>.md` relative to the working directory | the cwd-relative read | tests/acceptance/test_decided.py:150 |
| tests/acceptance/test_decided.py:149 | `scripts/decided.py`: `here = os.getcwd()` | | tests/acceptance/test_decided.py:149 |
| tests/acceptance/test_decided.py:150 | `scripts/decided.py`: the design read made relative to the working directory | | tests/acceptance/test_decided.py:150 (`2 != 5`) |

Breaks against the model (`test_decided_model`; JSON rows are not listed by `mutation-items.sh`). Each failed on the transitions named:
- Print `sorted(out)`: the source-order transitions fail, for example `archived-full`, line 1.
- `if line not in seen` changed to `if True`: `several-full` prints 12 lines.
- `" ".join(text.split())` changed to `text.strip()`: `archived-full`, because the project decision holds three spaces and a tab.
- `blocks` matched on any token, the rejected alternative to first-token: `gloss-word-full`.
- `ARCHIVE.md` dropped from the lookup: `archived-full`.
- The `none` guard removed: `no-milestone-full`.
- `strict=False` on the table read: `*-bad-table`, exit `0 != 1`.
- `except OSError` only: `*-bad-encoding`, stderr is a traceback.
- Missing `PROJECT.md` exits 2: `*-no-project-md`.
- Usage text changed to `decided.sh`: `usage-dir-only`.
- `PROJECT.md` message changed to `decided.sh`: `*-no-project-md`.
- `return task` changed to `return "none"`: `milestone-full`.
- The `item.answer` guard removed: `several-full`, `StopIteration`.

Two model gaps turned up in the first pass and I fixed them before the table above. The whitespace break survived until the model's `PROJECT.md` held repeated spaces and a tab. The `none` guard break and the any-token break survived until the model held `design/none.md` and a `blocks` gloss of `ENG-175 the title`.

Task-checkout record from `tree-record.sh`, taken before and after (outside the sandbox, since the sandbox's untracked dotfile placeholders make it exit 1 with `could not open '.bash_profile'`):
- Status listing: empty.
- Before: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- The two match.

## Codegen, build, lint

- `codegen` and `build` are empty in `REPO.md`.
- `commands.lint` pieces run:
  - `bash -n` over `scripts/*.sh` and `migrations/*.sh`: pass.
  - `py_compile` over `bot/*.py scripts/*.py tests/acceptance/*.py`: pass.
  - shellcheck: not installed, so skipped with its note (per Tooling gaps).
  - `test_allow_coverage`: 20 tests, OK.
  - `test_load_budget`: 8 tests, OK.
  - `migration-check.sh`: pass.
- I did not run the whole acceptance suite; that is acceptance-test's job.
- No acceptance-harness spec outside `tests/acceptance/test_*.py` unit-style files was added. `test_decided.py` and `test_decided_model.py` are mutation-checked above.

## Invariant check

- Rules agree across agents: the call line in `research.md` and the `upgrade.md` allow-rule entry both name `decided.py`. The allow table already emits both forms.
- Plugin paths stay portable: the call keeps `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: only a comment in `templates/QUESTIONS.md` changed, with no field or format change, so there is no migration.
- Merging stays gated: the script reads state files only and runs no `gh` call.
- No owner answer is lost: `bot/board.py` is imported read-only and nothing in `bot/` changed.

## Unverified assumptions added

- Added: `Scratch.old_scripts` extracts `scripts/` only, but the old `decided.sh` imports `board` from `<scripts>/../bot`. `test_decided_model.py` overrides `_sh_path` to also `git archive <commit> bot` into the same extraction dir. The fake is that archive at the base commit. I did not edit the ticket file.

## Defects fixed in code this ticket adds or changes

None found in the added code beyond the model gaps above.

## Out-of-scope findings

- `tests/acceptance/fixture.py:191` (`_extract_scripts`) archives only `scripts`. Any later port whose script imports from `bot/` (this one does) needs the same workaround, or `old_scripts` should also extract `bot`. I worked around it in the model test and did not change `fixture.py`.

## Verdict

verdict: needs_review
tip: dd35144d07fddd3964b0f1d324eddbe3eafe39fb
