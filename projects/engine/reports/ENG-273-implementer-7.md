# ENG-273 implementer report 7 (Re-spec 1 pass)

- Ticket: ENG-273 (Port graph.sh to graph.py with a state machine model)
- Branch: `eng-273-port-graph`
- Tip: `d094b091d4b466db840feffcf57a69bb25d5a538`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-273-port-graph`
- Base: `origin/main` at `c4a1099df1b306d8d2d0c2dd2762187f0e46f759`. The model's `origin.commit` is still that SHA.

Re-spec 1 says every commit through `d1fdd6a` still stands. This pass adds one commit on top, `d094b09`. It changes only `Driver.script`'s callee text and the `test_run_pass.py` callee-name test.

Checkout: `checkout.sh task` reused the checkout and printed `d1fdd6a…`. The checkout holds no `origin/eng-273-port-graph` ref, so I took no pre-call record and ran no own-commit check (common.md Skips).

## Files touched (this pass)

- `scripts/run-pass.py`:
  - New tuple `PORTED = ("graph",)`, holding the base names whose failure text names the `.py`.
  - `Driver.script` builds `what` from it, giving `graph.py` for graph and `<name>.sh` for every other callee.
  - `what` is used both in the `sh(..., what=...)` failure and in the `FileNotFoundError` branch's `exit 127` text.
- `tests/acceptance/test_run_pass.py`:
  - `test_a_failed_py_callee_is_named_by_its_sh_name` is renamed to `test_a_failed_callee_names_the_py_only_once_ported`. Its `graph` row now expects `graph.py exit 3`, and its `code-repo` row still expects `code-repo.sh exit 4`.
  - New `test_a_missing_graph_script_is_named_graph_py` covers the exit-127 branch I changed.

The earlier files are unchanged since `d1fdd6a`; implementer report 3 lists them.

## Tests run

- `test_run_pass` (whole module, run alone through `run.sh`, from `tests/acceptance`): 125 tests, OK.
- `test_plugin_callers test_driver_handoff test_drive_loop` (the other modules that reference run-pass): 105 tests, OK.
- `scripts/test-parallel.sh` (full acceptance suite) at `d094b09`: 103/103 modules passed in 256s.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests, OK, 66 skipped. The skips are discord.py, which REPO.md Tooling gaps names.
- Invariants these tests encode:
  - A failed checked `graph` call names `graph.py`.
  - An unported callee still names `<name>.sh`, even when its only file is a stub `.py`, so the text is not derived from the resolved file.
  - A missing graph script is reported as `graph.py exit 127: no script named graph`, and the pass stops (exit 10).

### Acceptance spec files added or edited

- `tests/acceptance/test_run_pass.py`. Command: `bash scripts/run.sh <checkout> "cd tests/acceptance && python3 -m unittest test_run_pass"` (`commands.acceptanceSetup` is empty). Result: 125 tests, OK.

## Pre-existing tests edited

- `tests/acceptance/test_run_pass.py:test_a_failed_py_callee_is_named_by_its_sh_name`, renamed to `test_a_failed_callee_names_the_py_only_once_ported`.
  - Each row now carries its expected name. `graph` expects `graph.py exit 3`, and `code-repo` keeps `code-repo.sh exit 4`.
  - Rule: Scope item 3 (respec 1), "Existing test rule". It changes the `graph` row, keeps the `code-repo` row, and allows the rename.

## Doc claims

- Comment at `scripts/run-pass.py` `PORTED`: "Callees whose failure text names the .py. Not derived from the file script_cmd resolves: an unported callee keeps its .sh name even while a stub .py runs."
  - True per `Driver.script`: `what` depends only on `name in PORTED`, never on `cmd`.
  - Proven by the `code-repo` row with a stub `code-repo.py`, and by the resolved-file break below.

## Pinned outputs

None.

## Mutation checks

at d094b091d4b466db840feffcf57a69bb25d5a538 6fd873aa09845b6b

| item | break | failed at |
|------|-------|-----------|
| tests/acceptance/test_graph_model.py:366 | `scripts/graph.sh` restored from `origin/main` in the scratch | tests/acceptance/test_graph_model.py:367 |
| claim tests/acceptance/test_graph_model.py:366 | claim "the live graph.sh is gone"; break: `scripts/graph.sh` restored from `origin/main` | tests/acceptance/test_graph_model.py:367 |
| tests/acceptance/test_graph_model.py:367 | `scripts/graph.sh` restored from `origin/main` | tests/acceptance/test_graph_model.py:367 |
| tests/acceptance/test_rebase.py:514 | `scripts/rebase.sh:326` `stop failed 1 0 "graph.py list: …"` → `"graph.sh list: …"` | tests/acceptance/test_rebase.py:514 |
| tests/acceptance/test_reconcile.py:219 | `scripts/reconcile.py:348` `WriteFailed("graph.py %s failed: …")` → `"graph.sh %s failed: …"` | tests/acceptance/test_reconcile.py:219 |
| tests/acceptance/test_run_pass.py:993 | `scripts/run-pass.py:170` `PORTED = ("graph",)` → `PORTED = ()` (the base behavior); the `[graph]` subtest fails | tests/acceptance/test_run_pass.py:1005 |
| claim tests/acceptance/test_run_pass.py:993 | claim "a ported callee (graph) names the py"; break: `PORTED = ()`; `[graph]` subtest got `graph.sh exit 3: boom` | tests/acceptance/test_run_pass.py:1005 |
| claim tests/acceptance/test_run_pass.py:993 | claim "only once ported: an unported callee keeps .sh"; break, the rejected alternative as a working implementation: `scripts/run-pass.py:253` `what=what` → `what=os.path.basename(cmd[1])` (name taken from the resolved file); `[code-repo]` subtest got `code-repo.py exit 4: boom`, and the graph row still passed | tests/acceptance/test_run_pass.py:1005 |
| tests/acceptance/test_run_pass.py:1005 | `PORTED = ()` fails the `[graph]` row; `what=os.path.basename(cmd[1])` fails the `[code-repo]` row | tests/acceptance/test_run_pass.py:1005 |
| tests/acceptance/test_run_pass.py:1007 | `scripts/run-pass.py:251` the exit-127 text `f"{what} exit 127…"` → `f"{name}.sh exit 127…"` (the base behavior) | tests/acceptance/test_run_pass.py:1013 |
| claim tests/acceptance/test_run_pass.py:1007 | claim "a missing graph script stops the pass"; break: `scripts/run-pass.py:250` `if check:` → `if False:` (no raise); the pass ended `result: ok`, exit 0 | tests/acceptance/test_run_pass.py:1012 |
| claim tests/acceptance/test_run_pass.py:1007 | claim "is named graph.py"; break: the exit-127 text → `f"{name}.sh exit 127…"` | tests/acceptance/test_run_pass.py:1013 |
| tests/acceptance/test_run_pass.py:1012 | `scripts/run-pass.py:250` `if check:` → `if False:`; got `0 != 10 : result: ok` | tests/acceptance/test_run_pass.py:1012 |
| tests/acceptance/test_run_pass.py:1013 | the exit-127 text → `f"{name}.sh exit 127…"`; got `graph.sh exit 127: no script named graph` | tests/acceptance/test_run_pass.py:1013 |
| tests/acceptance/test_task_clones_migration.py:733 | `scripts/allow.py:56` `("graph", " *")` dropped from the table, so no `python3 …/graph.py *` rule is written | tests/acceptance/test_task_clones_migration.py:733 |

I ran every break again at `d094b09`, the earlier items included.
- The scratch was `mutate-ENG-273`, created with `checkout.sh scratch … mutate-ENG-273 eng-273-port-graph eng-273-port-graph` at `d094b09…` and since removed.
- The task checkout's status listing was empty, so nothing needed copying or committing in the scratch.
- No provisioning was needed: the code is stdlib Python, there is no lockfile, and `commands.codegen` is empty.
- After each break I reset the file with `git checkout -- <file>` and ran `git diff --exit-code`. The restored `graph.sh` was deleted with `rm` and checked with `git status --short`.

The criterion-level breaks from report 3 apply to `graph.py`, which is unchanged since `d1fdd6a`. They still stand.

`tree-record.sh` on the task checkout:
- Before the scratch: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After removing it: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- They match.

## Codegen, build, lint

- codegen: not set.
- build: not set.
- lint (`commands.lint` through `run.sh`): exit 0. That covers `bash -n`, `py_compile`, `shellcheck -S warning`, `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), and `migration-check.sh`.
- No stage was skipped. No acceptance spec is blocked.

## Invariant check

- **Rules agree across agents:** upheld. No prompt changed in this pass. A search of `scripts/`, `bot/`, `hooks/`, and `tests/` found no reader of a `graph.sh exit` or `.sh exit 127` line, so no parser needed both forms.
- **Merging stays gated:** upheld. No gh call was added.
- **Plugin paths stay portable**, **State upgrades are never skipped**, **No owner answer is lost:** untouched in this pass. They hold as recorded in report 3 and review 4.

## Unverified assumptions added to the ticket

None.

## Defects fixed in code this ticket adds or changes

- `scripts/run-pass.py` `Driver.script`: a failed `graph` call named the deleted `graph.sh` (review 4's blocking finding). It now names `graph.py`. Tests: `test_a_failed_callee_names_the_py_only_once_ported` and `test_a_missing_graph_script_is_named_graph_py`.

## Out-of-scope findings

- Report 3's `[follow-up ENG-273]` backlog candidates still stand:
  - the awk `-v` escape processing of arguments;
  - numeric id comparison;
  - `add` to a header with no separator line;
  - the other quirks it lists.
- Report 3 also said `test_drive_loop` fails in the sandbox at the base. It passed in this session (105 OK together with two other modules, and in the full suite).

## Verdict
verdict: needs_review
tip: d094b091d4b466db840feffcf57a69bb25d5a538
