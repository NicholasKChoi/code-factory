# ENG-279 implementer report 5

- Ticket ENG-279, branch `eng-279-port-pr`, tip `0cb70d558af139cbb4962dd4b74d2ce953306238` (three commits on `origin/main` 5351180519d178bd78d64707de780835537982d9).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-279-port-pr`. New checkout, so no own-commit check applied.

## Files touched

- `scripts/pr.py` (new): the port. Module docstring equals the old header with `.sh` -> `.py` (checked with a diff against `git show origin/main:scripts/pr.sh`, identical). The `next` call goes through `plugin.script_cmd("next", ...)`.
- `scripts/pr.sh`: deleted.
- `tests/acceptance/models/pr.json` (new): 16 states (7 sources, 9 result states; the 9th result state `base-unchanged` was added after the first live run), 28 inputs, exits 0 1 2 3 4, `origin.commit` 5351180519d178bd78d64707de780835537982d9 (the base tip, which holds `scripts/pr.sh` and no `scripts/next.sh`).
- `tests/acceptance/test_pr_model.py` (new): the model case on `ModelCase`, a fake `gh` that logs argv and applies a PATCH, plus a check that `pr.sh` is gone and `pr.py` exists.
- `tests/acceptance/test_pr.py`: script path to `pr.py`; `counter_copy` copies `pr.py`, `mdtable.py`, `plugin.py`; added `gh_call_problem`, a per-case cleanup that checks every recorded gh call, `GhCallRuleTest`, `PortTest` (pr.sh absent, usage text names pr.py, origin.commit ancestor/has pr.sh/no next.sh with `require_history`).
- `tests/acceptance/test_allow.py`, `tests/acceptance/test_checkout.py`: expected allow rule/script name `pr.sh` -> `pr.py` (rule form `Bash(python3 <scripts>/pr.py *)`).
- `agents/tech-lead.md`, `agents/rebase.md`: call lines `bash ${CLAUDE_PLUGIN_ROOT}/scripts/pr.sh` -> `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/pr.py` (existing unquoted shape kept), prose `pr.sh` -> `pr.py`.
- `commands/manage.md` (lines 66, 657), `commands/init.md`, `commands/upgrade.md`, `references/manage/prs.md`: `pr.sh` -> `pr.py`.
- `scripts/rebases.py` (docstring), `scripts/stale-body.py` (docstring): `pr.sh` -> `pr.py`.

Grep of `pr\.sh` over agents, commands, references, pipelines, docs, README.md, templates, scripts, bot, hooks: no hit. Left alone as the ticket says: `test_python_allow_rules_migration.py` (rule strings that are migration input) and the frozen migrations.

## Tests run

- `test_pr` 32 + new; `test_pr_model` 129 (65 transitions x impl, `sh` = archived `pr.sh` at origin.commit, `py` = live): all pass. First, on the live `pr.sh` alone, 65 rows passed (before `pr.py` existed).
- `python3 scripts/test-parallel.py`: 129/129 modules passed. `test_load_budget`, `test_allow_coverage`, `test_allow`, `test_rebases`, `test_stale_body` pass individually.
- Invariants encoded: every exit/stdout/stderr per (state, input); no PATCH on an unchanged base or after a failed read; saved body only on exit 3 with its head line; nothing saved on exit 4; title field only with ids; `create` always `--draft`; only `pr create`, `pr view`, `api` ever called (model rows and every `test_pr` case); standalone stacked create refused with exit 2 and no gh call.
- Acceptance specs (single files): the model and `test_pr` are unit-level scratch cases run as `python3 -m unittest test_pr_model` and `test_pr` from `tests/acceptance`; no `commands.acceptanceSetup` is set.

## Pre-existing tests edited

- `test_pr.py` `PrCase.setUp`: script path `pr.sh` -> `pr.py` (ticket Scope 3, Tests); assertions kept.
- `test_pr.py` `BodyTest.counter_copy`: copies `pr.py` plus `plugin.py` (Scope 4, stub `next.py` in a copy); assertions kept.
- `test_allow.py` (with-flags script loop) and `test_checkout.py::test_allow_with_prs_and_merge_adds_gh_rules_once`: expected name/rule for `pr` (Scope 3, Tests).

## Doc claims

- `pr.py` docstring: unchanged header text with `.py`; true by diff above.
- `test_pr_model.py` module docstring describes states and the `*` inputs; true of the builders and `PrModel` transitions.
- Prompt sentences changed only by the file name or interpreter word.

## Pinned outputs

None pinned from the engine beyond the header's lines; the title texts in the model come from the model's own fixtures.

## Bug ticket

Not a Bug.

## Mutation checks

`at 0cb70d558af139cbb4962dd4b74d2ce953306238 5913d0b472dc2bb6` (from `mutation-items.sh` at the final tip). `mutation-items.sh` skips `pr.json` ("unrecognized test file kind"), so the model rows are covered by the extra table below. All breaks ran in the `mutate-279` scratch (`checkout.sh scratch`, stdlib only, so no install or codegen needed), reset with `git checkout --` after each, scratch removed. `tree-record.py` on the task checkout before and after: status listing empty (clean tree) and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times.

| item | break | alternative / claim | failing line |
|------|-------|---------------------|--------------|
| tests/acceptance/test_pr.py:33 | `scripts/pr.py` create: add `run_gh(["pr","ready","57"])` after the create | a gh call other than create/view/api | tests/acceptance/test_pr.py:33 |
| tests/acceptance/test_pr.py:411 | `gh_call_problem` returns None for everything | the test's rows (see 422) | tests/acceptance/test_pr.py:423 |
| tests/acceptance/test_pr.py:422 | `gh_call_problem` returns None for the `pr create` without `--draft` | row 2 (create without draft) | tests/acceptance/test_pr.py:423 |
| tests/acceptance/test_pr.py:423 | `gh_call_problem` always flags create (`"pr create without --draft" if True`) | row 1 (draft create passes) | tests/acceptance/test_pr.py:423 |
| claim tests/acceptance/test_pr.py:422 views pass | drop the `pr view` allowance | views pass | tests/acceptance/test_pr.py:423 |
| claim tests/acceptance/test_pr.py:422 api calls pass | drop the `api` allowance | api calls pass | tests/acceptance/test_pr.py:423 |
| claim tests/acceptance/test_pr.py:422 `pr ready` fails | allow `pr ready` | ready is flagged | tests/acceptance/test_pr.py:423 |
| claim tests/acceptance/test_pr.py:422 `pr merge` fails | allow `pr merge` | merge is flagged | tests/acceptance/test_pr.py:423 |
| claim tests/acceptance/test_pr.py:422 other subcommands fail | return None for everything | `issue list` flagged | tests/acceptance/test_pr.py:423 |
| tests/acceptance/test_pr.py:427 | create `scripts/pr.sh` | pr.sh absent | tests/acceptance/test_pr.py:428 |
| tests/acceptance/test_pr.py:428 | create `scripts/pr.sh` | pr.sh absent | tests/acceptance/test_pr.py:428 |
| tests/acceptance/test_pr.py:430 | see claims | usage errors name pr.py | see below |
| tests/acceptance/test_pr.py:432 | `pr.py` `usage()` exits 1 | exit 2 | tests/acceptance/test_pr.py:432 |
| tests/acceptance/test_pr.py:434 | message prefix `pr.sh: ` | `pr.py:` message line | tests/acceptance/test_pr.py:434 |
| tests/acceptance/test_pr.py:435 | usage block text `.replace("pr.py","pr.sh")` | `usage: pr.py` block | tests/acceptance/test_pr.py:435 |
| tests/acceptance/test_pr.py:436 | `usage()` runs `gh pr view` first | no gh call | tests/acceptance/test_pr.py:436 |
| claim tests/acceptance/test_pr.py:430 usage names pr.py | message prefix `pr.sh: ` | names pr.py | tests/acceptance/test_pr.py:434 |
| tests/acceptance/test_pr.py:438 | see claims below | origin commit | see below |
| tests/acceptance/test_pr.py:446 | `pr.json` origin.commit = tip of `origin/code-factory-state` (not an ancestor) | ancestor of HEAD | tests/acceptance/test_pr.py:446 |
| tests/acceptance/test_pr.py:448 | origin.commit = root commit aa2b41a (an ancestor with no scripts/pr.sh) | tree holds pr.sh | tests/acceptance/test_pr.py:448 |
| tests/acceptance/test_pr.py:449 | origin.commit = 42dbe684 (holds next.sh) | no next.sh | tests/acceptance/test_pr.py:449 |
| claim tests/acceptance/test_pr.py:438 has the sh | root commit as above | has pr.sh | tests/acceptance/test_pr.py:448 |
| claim tests/acceptance/test_pr.py:438 no next.sh | 42dbe684 as above | no next.sh | tests/acceptance/test_pr.py:449 |
| tests/acceptance/test_pr_model.py:129 | `footer()` first runs `gh issue list` (footer from `patch-down`; the other predicates still hold) | gh call rule over the model log | tests/acceptance/test_pr_model.py:129 |
| tests/acceptance/test_pr_model.py:404 | see claims | pr.sh gone, pr.py exists | see below |
| tests/acceptance/test_pr_model.py:405 | create `scripts/pr.sh` | pr.sh gone | tests/acceptance/test_pr_model.py:405 |
| tests/acceptance/test_pr_model.py:406 | remove `scripts/pr.py` | pr.py exists | tests/acceptance/test_pr_model.py:406 |
| claim tests/acceptance/test_pr_model.py:404 sh is gone | create `scripts/pr.sh` | gone | tests/acceptance/test_pr_model.py:405 |
| claim tests/acceptance/test_pr_model.py:404 py exists | remove `scripts/pr.py` | exists | tests/acceptance/test_pr_model.py:406 |

Model rows and pre-existing assertions on the port (run with the `py` impl in `-k` selected rows; the failing line is in the checker, `tests/acceptance/modelcheck.py`):

| break in `scripts/pr.py` | row / test | failing line |
|--------------------------|------------|--------------|
| `base`: drop the `cur == target` early return (PATCH on unchanged base) | `test_py_base_main_from_on_target` | modelcheck.py:375 (stdout `base #57 unchanged`) |
| `footer`: ignore a failed `gh pr view` (footer sent after a failed read) | `test_py_footer_from_gh_down` | modelcheck.py:375 |
| exit-4 path also writes `reports/pr-57-stale-body-1.md` (save on exit 4) | `test_py_body_with_ids_from_no_next` | modelcheck.py:381 -> `is_patch_failed_no_next` false |
| `create` without `--draft` | `test_py_create_standalone_from_ok` | modelcheck.py:381 (`is_created` false) |
| title field sent without ids | `test_py_body_without_ids_from_ok` | modelcheck.py:381 |
| title field never sent | `test_py_body_with_ids_from_ok` | modelcheck.py:381 |
| stacked standalone allowed | `test_py_create_stacked_standalone` (17 states) | modelcheck.py:371 (exit) |
| badge rank ignored (graph order only; the rejected alternative to "highest wins") | `test_py_title_highest_wins` | modelcheck.py:375 |
| tie broken by argument order, not graph order | `test_py_title_graph_order_breaks_tie` | modelcheck.py:375 |
| footer keeps the old marker block (`at = len(old)`) | `test_py_footer_from_ok` | modelcheck.py:381 |
| saved body without the head line | `test_py_body_with_ids_from_gh_down` | modelcheck.py:381 |
| `unsaved (next.sh exit` in the unsaved line | `test_py_body_with_ids_from_no_next` | modelcheck.py:375 |
| base PATCH with `-F` not `-f` | `test_py_base_main_from_ok` | modelcheck.py:381 |
| `next` called with `merge-body` | `test_the_stale_body_path_is_next_py_called_with_the_report_arguments` | test_pr.py:202 |
| unsaved line shows exit 1 always | `test_an_unsaved_body_names_next_py_and_its_exit` | test_pr.py:210 |
| `base`: a failed read does not stop the PATCH | `BaseTest.test_failed_read_sends_no_patch` | test_pr.py:380 |

## Codegen, build, lint

- codegen, build: not set. Lint pieces run: `bash -n` over scripts/migrations, `py_compile` over bot, scripts, tests, `scripts/migration-check.py`, `test_allow_coverage`, `test_load_budget`: pass. `shellcheck` was not needed (a shell file was deleted, none changed).
- `commands.unit` (`bot/tests`) was not run; no bot file changed.

## Invariant check

- Merging stays gated: the only gh calls are `pr create --draft`, `pr view`, `api`; asserted over every model row and `test_pr` case.
- Rules agree across agents: every `pr.sh` mention in agents/commands/references changed together; grep clean.
- Plugin paths stay portable: call lines keep `${CLAUDE_PLUGIN_ROOT}`.

## Unverified assumptions

None added; the ticket's list already covers the `gh` output shapes the fake stands in for.

## Defects / quirks recorded (kept or noted, no BACKLOG edit)

- Behavior change in text only: a missing or unreadable `TASK-GRAPH.md` made `pr.sh` print a Python traceback (title: the whole traceback, exit 1; create: `failed: cannot read the task graph: Traceback (most recent call last):`). `pr.py` prints `failed: <OS error>` / `failed: cannot read the task graph: <OS error>`, exit 1 unchanged. Not in the model (the model uses a malformed row, whose text is identical).
- Kept quirk: a failed write of the saved body file (after `next` named the path) prints a stderr message and still reports `saved <path>` with exit 3, in both impls. Follow-up for BACKLOG: report unsaved (exit 4) when the write fails.
- Kept quirk: `footer`'s prefix check compares the new body against the same bytes it was spliced from, so it cannot fail.
- `footer` marker containing a newline: `grep -F` treated lines as separate patterns; `pr.py` matches the whole marker. Not modeled.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 0cb70d558af139cbb4962dd4b74d2ce953306238
