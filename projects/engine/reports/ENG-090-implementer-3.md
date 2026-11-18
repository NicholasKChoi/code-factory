# ENG-090 implementer report 3

- Branch: eng-090-designer-trace-caller-arguments, tip 230563b083fb6e9d73196a9bac63196158a53aed, base main b52db7f.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-090-designer-trace-caller-arguments
- Status: needs_review

## Files
- agents/designer.md: new Write bullet (caller table per added or changed contract, found by reading code incl. pre-state paths); new Check line placed after the ENG-084 occupant check. ENG-084 text untouched.
- agents/planner.md: design-question list adds "an input a caller of a new or changed contract does not have".
- templates/DESIGN.md: Contracts comment names the caller table (the only other restatement of the designer's checklist; grep of agents/commands/pipelines/references found no others).
- CHANGELOG.md: one Unreleased entry.

## Tests
No tests read these prose files. commands.unit: 83 run, OK (21 skipped, discord.py absent). Lint: bash -n on scripts and migrations, py_compile OK; shellcheck was not seen to run (output not shown), and no script changed. No acceptance run (not harness work). No mutation checks: no tests written.

## Doc claims
Wording is generic; no repo script or agent is named as the rule. Sentences follow ticket Scope verbatim in substance.

## Invariants
Rules agree across agents: designer, planner, DESIGN.md all name the caller case.

Pre-existing tests edited: none. Unverified assumptions added: none. Out-of-scope findings: none.
