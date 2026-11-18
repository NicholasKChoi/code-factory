# ENG-095 ticket (report 3): re-spec 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-095-reconcile-cleans-merge-body.md

Summary: "Reconcile removes a merged PR's leftover merge-body files". Chore, component commands, Milestone none, Risk standard, about 10 business-logic lines, no dependencies. It adds a `merge-message.sh clean "$PROJECT_DIR" <n>` call to commands/manage.md `Mode: run` step 0 Merges, run for each tracked PR the batched reconcile read reports merged. A non-zero exit logs an `issue:` line and changes no outcome. It adds a new test in tests/acceptance/test_merge_message.py and a CHANGELOG bullet that says "merged". The criteria cover: the instruction and its failure handling; a separate pin keyed on `## Mode: \`run\`` via `manage_sections()`, which fails when the instruction is removed or moved out of step 0; pre-existing tests and the script unchanged; the CHANGELOG bullet; and invariants.

Gaps folded in:
- Gap 1: narrowed to merged PRs. Closed-unmerged detection is in Out of scope as a later item. Old criterion 3 (closed and PR number) is dropped. Context explains why the batched read, which runs only when the base tip moved, sees every merge. The trigger is stated once.
- Gap 2: the pin is now its own table and test class on `## Mode: \`run\``, separate from `PROSE`, `prose_problems`, and `AutoMergeProseTest`. It reuses `CLEAN` and `norm`, includes a dropped-phrase case, and checks that the instruction sits in step 0, before step 1 begins.

Diagrams: none (the one-line "no diagram required" sentence).
Open questions: none.
Overlap: none. Note for the manager: the TASK-GRAPH row title already reads "merged PR's", which now matches the narrowed ticket. The ticket title changed to "Reconcile removes a merged PR's leftover merge-body files"; align the row wording if wanted.
Lint: `ticket-lint.py` passes with no output.
