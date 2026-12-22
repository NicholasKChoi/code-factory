# ENG-288 ticket report 3 (re-spec)

File: `projects/engine/tickets/ENG-288-port-serve.md` (Feature, scripts, M7, standard, LOC 70, depends on ENG-264, ENG-266, ENG-268, ENG-287).

Both spec-gate gaps were `[mechanical]`, so I applied the stated fixes without re-exploring:
- Scope 4 `scripts/allow.py` bullet: it named a `serve.sh` docstring that is not at `origin/main`. It now says no edit is needed, with a conditional edit if a mention exists once ENG-287 is integrated.
- "Tests that depend on the change": the "same rule" sentence now covers tests that call or name the script as a target. `test_python_allow_rules_migration.py` is named as left unchanged, since its rows are the frozen migration's input and output.
- Pattern search: `git grep serve\.sh` at `origin/main` over `scripts`, `tests`, `agents`, `commands`, `references`, `docs`, `pipelines`, `README.md` and `templates` (not `migrations`) found no other site. Every hit is already in Scope except the frozen migration test and `design/M7.md`.
- I appended `## Re-spec 1 - 2026-12-22`. The ticket had no earlier Re-spec section, so N is 1, and no criterion changed, so there are no `(respec N)` criterion tags. The two Scope edits are tagged `(respec 1)`.

Lint: `ticket-lint.py` printed warnings and no `error:` lines. The output was truncated in the middle, so I did not see every line.
- The `path ... does not exist` warnings are for new or dependency files: `serve.py`, `run-command.py`, `design/M7.md`.
- The `sibling-overlap` warnings are on hub files, plus `origin/main` and `/dev/null`, which the lint takes for paths. They are mechanical rebase conflicts, as the spec gate and the M7 design say. I added no `Depends on`.

Diagrams: none. Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-288-port-serve.md
risk: standard
questions: 0
