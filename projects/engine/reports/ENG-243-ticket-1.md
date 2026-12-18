# ENG-243 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-243-babysitter-step1-stop-wording.md

Summary: Bug, component commands, standalone, standard risk, ~10 LOC of prose. Root cause: `commands/manage.md` Mode `babysit` "No verdict word" bullet keys the quiet end on the absence of a verdict word, so a garbled report is treated as the benign step-1 stop. Fix: the quiet route applies only to the three step-1 stop cases from `agents/babysitter.md` Tick step 1; any other verdict-less report is handled as a missing report (rerun once, `issue:`, Needs you if the rerun is also malformed). `agents/babysitter.md` `description` also names the stop report. Prose only, so the criteria are two input scenarios (garbled report, real stop), the description check, and the load-budget and allow-coverage tests.

Type: launch Bug, written Bug. Diagrams: none required. Open questions: none. Docs line: `commands/manage.md` Mode `babysit`, `agents/babysitter.md` Tick (no Proposed docs item).

Depends on ENG-242 because both edit `commands/manage.md` (hub file, shared `MANAGE_LIMIT`), though in different sections (step 0.5 vs Mode `babysit`).

Lint warnings left: sibling-overlap with ENG-244 on `docs/guide.md`: this ticket only names it as unchanged (stays true), it edits no doc. review-only on the prose criterion: allowed for text no test can run.

Scratch checkout: none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-243-babysitter-step1-stop-wording.md
risk: standard
questions: 0
