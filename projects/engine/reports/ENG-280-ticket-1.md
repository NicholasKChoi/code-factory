# ENG-280 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-280-port-merge.md`

Summary: "Port merge.sh to merge.py" (Feature, M7, scripts). About 220 lines of business logic. It depends on ENG-264, ENG-266, ENG-268 and ENG-277; ENG-265 and ENG-267 come in through ENG-266 and ENG-268.

The ticket covers:
- the model and its model test, added first on the live `.sh`;
- `merge.py` with the same argument order, usage messages and exits;
- a docstring that is the old header with `merge.sh` changed to `merge.py`;
- `qualify`, `open` and `refresh` handing off to `automerge.py` and `refresh.py` through `script_cmd`;
- `decline` importing `declines`;
- `run` keeping its order exactly;
- Q1 message renames in `automerge.py`, `refresh.py` and the docstrings;
- the prompt call lines;
- the tests that name the script;
- deleting `merge.sh`.

Type: the launch Type was Feature and I wrote Feature. No Type change.

Risk: high. The planner said standard. `merge.sh run` readies and merges PRs, which is the code the "Merging stays gated" invariant guards. The order of ready, merge and clean decides the result. No `criticalPaths` entry applies.

Diagram: a read/act/record flowchart of `run` (Mermaid), because the ordering decides the result.

Findings:
- No shell script calls `merge.sh`, so there is no shell call line to edit.
- Python callers go through `script_cmd`, so they need only docstring and comment edits.
- No reader parses a line that names `merge.sh`. The lines naming it are the stderr lines in `automerge.py` and `refresh.py`. The ticket says that if the implementer finds a parser, it accepts both forms (Q1).
- `merge.sh`'s own messages `merge-message.sh prepare exited` and `clean failed` end up as `merge-message.py ...`. ENG-277 may already have changed them in `merge.sh`.
- Hub-file conflicts (`commands/manage.md`, the `commands/upgrade.md` allow-check list, `test_allow*.py`) are left to the rebase agent. The ticket's rule is to edit what remains after rebasing on ENG-267.

Lint (`ticket-lint.py --graph ... --spec`): no errors.
- Two `sibling-overlap` warnings remain, both against ENG-282 (the checkout model): `REPO.md` and `tests/acceptance/test_checkout.py`.
- ENG-282 only adds `models/checkout.json` and `test_checkout_model.py`. It does not edit `test_checkout.py`, so the two can run in parallel. My ticket's `test_checkout.py` edits are the merge-rule assertions in its allow tests, and the `REPO.md` hit is a path reference only.
- The two warnings are the sibling ticket's file mentions, so I did not add a dependency.

Open questions: none.

Not run: no scratch checkout or mutation check. No criterion names a command to run.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-280-port-merge.md
risk: high
questions: 0
