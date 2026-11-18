# ENG-096 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-096-open-pr-pass-step-5-failed-merge.md

Summary: Chore, component commands, Milestone none, Priority low, Risk standard (adjacent invariants "Rules agree across agents" and "Merging stays gated"). About 6 business lines, prose only, no dependencies. Scope rewords commands/manage.md Open-PR pass step 5 to cover a failed commit message preparation and a failed merge like Batch gate step 5, and adds one CHANGELOG `## Unreleased` bullet. The ticket notes one trap. A failed merge already ran `gh pr ready`, so step 5's "keeps its current state" must not be claimed for it (Auto-merge, Failed merge). A preparation failure does keep its state. Criteria cover both outcomes, the no-behavior-change Chore rule, and the CHANGELOG bullet. Auto-merge section, Batch gate step 5 and scripts are out of scope, so this does not collide with ENG-097 or ENG-098.

Diagrams: none (single-component, no diagram required).
Open questions: none.
Overlap: none. ENG-098 edits Auto-merge only; this ticket is restricted to Open-PR pass step 5.
Lint: ticket-lint.py clean. No scratch checkout used.
