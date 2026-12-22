# ENG-286 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-286-port-locate.md`

Summary: Port `scripts/locate.sh` to `locate.py` (Feature, M7, component scripts, about 30 LOC, risk standard).
locate is not in REPO.md criticalPaths and hits no strongModelTrigger, so I confirmed the planner's risk.
Depends on ENG-264, ENG-266, ENG-268, ENG-269.

Scope follows the port recipe: a total model (`models/locate.json` plus `test_locate_model.py`) that passes on the live `.sh` first;
`locate.py` calling `code-repo` through `script_cmd`; the call lines in the prompts (`drive.md`, `file.md`, `init.md`, `manage.md`, `upgrade.md`);
the `upgrade.md` allow-check list; the shell caller `run.sh`; every test that runs or names `locate.sh`; then deleting the `.sh`.
`register.ts` and the allow table are already handled by ENG-265 and ENG-267, so I left them out.

Criteria cover the model and its two impls, env-over-config precedence (including an empty env value),
resolution through `code-repo` from inside the state dir, a failing `code-repo` call not turning into success,
`run.sh` still working, the docstring and prompt wording, allow-coverage and load-budget, and unchanged assertions in existing tests.
The base's quirks (bad JSON, non-string `stateDir`, running outside a repo) are recorded by the model, not fixed.
Owner answer Q1: the search found no message that names `locate.sh`, and the ticket tells the implementer to re-grep and accept both forms in any parser.

Diagrams: none (single component, no control loop).
Open questions: none.

Lint (`ticket-lint.py --graph --spec`): no errors. Warnings that remain:
- `path ... does not exist at origin/main` for `locate.py` and the allow program: the first is new by design; the second is only named as out of scope.
- `depends ... ENG-268, ENG-269 have no graph row`: the rows are not yet in the graph, and the ids are the ones the manager gave.
- `sibling-overlap` with ENG-267 (`init.md`, `manage.md`, `upgrade.md`, `run.sh`, `test_allow_coverage.py`, `test_checkout.py`, `test_task_clones_migration.py`).
  ENG-268 depends on ENG-267, so this ticket follows it transitively through ENG-268. The shared prompt and allow-coverage files are hubs (the rebase agent resolves them).
- `sibling-overlap` with ENG-282 (checkout model) on `test_checkout.py`: ENG-282 adds a model for the live checkout script, and this ticket edits one line there that runs `locate.sh`.
  The plan sets no edge between them, and the conflict is a mechanical one-line rebase.

No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-286-port-locate.md
risk: standard
questions: 0
