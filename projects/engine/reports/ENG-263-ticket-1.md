# ENG-263 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-263-guide-load-budget-caps.md

Summary: Docs ticket (component commands, standalone, Risk standard, about 20 lines of prose, no dependencies). It rewrites the `docs/guide.md` "Load budget" section. The section now has to cover all four caps in `tests/acceptance/test_load_budget.py`: `MANAGE_LIMIT`, `REFERENCE_LIMITS`, `TOTAL_LIMIT`, and the drive pass's `DRIVE_PASS_LIMIT`. It also has to say a new reference file needs its own entry, extend the set, lower, and raise rules to every cap, extend the trim guidance to any capped file, and quote no byte figures. A search of docs, README, agents, commands, pipelines, and references for `MANAGE_LIMIT`, load budget, and `load_budget` found only this section. No diagram. No open questions. No `## Proposed docs item`.

Overlap: lint warns `sibling-overlap` with ENG-261 on `README.md` and `commands/manage.md`. These are only mentions in prose, because Scope names the files as out of scope or as claims. ENG-261 edits `agents/planner.md` and ENG-263 edits only `docs/guide.md`, so they can run in parallel. ENG-262 has no row yet and does not touch `docs/guide.md`. Lint also gives three `review-only` warnings. They stand because the criteria are on doc text, which no test can run.

Lint errors: Invariants was missing three entries guarding `commands/manage.md`. I added them, and lint now reports no errors.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-263-guide-load-budget-caps.md
risk: standard
questions: 0
