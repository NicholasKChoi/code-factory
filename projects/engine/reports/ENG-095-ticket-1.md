# ENG-095 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-095-reconcile-cleans-merge-body.md
Lint: `ticket-lint.py` printed no errors.

Summary: "Reconcile removes a merged or closed PR's leftover merge-body files". Component commands, Chore, Milestone none, Priority low, Risk standard (adjacent invariants "Rules agree across agents" and "Merging stays gated", because commands/manage.md matches their Paths). About 10 lines of prose in commands/manage.md `Mode: run` step 0 "Merges". It tells the manager to run `merge-message.sh clean "$PROJECT_DIR" <n>` for each tracked PR recorded as merged or closed. A non-zero exit logs an `issue:` line and changes no outcome. `scripts/merge-message.sh` is unchanged: `clean` already removes only `pr-<n>-merge-body-<k>.md` and exits 0 when there are none. Scope also adds a prose pin in tests/acceptance/test_merge_message.py beside the existing Auto-merge pins, and a CHANGELOG.md `## Unreleased` bullet. The size is well under 400 lines and needs no design.

Depends on: none.
- ENG-093 also edits commands/manage.md, but its ticket file did not exist yet, so I could not tell whether it touches step 0 Merges. If it does, the manager should set Depends on ENG-093.
- The ticket's Out of scope line keeps this change to that one passage.

Diagrams: none (the "no diagram required" line).
Open questions: none.
Overlap with existing tickets: none found. ENG-094 (scripts/simplify-proof.sh) is unrelated.
Scratch checkouts: none made. Commands run were read-only.
