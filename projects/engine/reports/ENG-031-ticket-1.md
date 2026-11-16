# ENG-031 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-031-stacked-rework-batching.md

Summary: Bug, component commands (also touches agents/tech-lead.md), Milestone none, Priority standard, Risk high (changes the batch gate, a core control loop; strongModelTriggers). About 30 lines of prose, no code. Depends on none. Root cause: manage.md Batch gate step 1 requires every dependency to be in the batch or `integrated`; a lower task with an open PR and unchanged tip is `in_review` and skipped, so a reworked upper task never batches. Same definition sits in `run` step 5 and tech-lead's description; tech-lead's Load also assumes every needed branch is a batch member. Fix: a dependency with an open PR (`in_review`/`awaiting_merge`, unchanged tip) is satisfied as a "base only" (not simplified, not pushed, no PR work), with tech-lead accepting and scratch-listing it. Criteria cover the eligibility rule with a worked scenario, the negative case (other statuses), base-only handling, tech-lead agreement, rule agreement across files, doc search, diff-scope, lint/unit, CHANGELOG.

Diagram: flowchart (read/act/record) of the batch gate.
Open questions: none.
Overlap: two BACKLOG items touch the same step but are out of scope (a `tested` task whose tip equals its recorded head never returns to `in_review`; update PRs pushed before a non-fast-forward rejection). Not merged in; the first may touch step 1's skip rule, so sequence them.
Lint: ticket-lint.py clean. Reads were at origin/main; the main checkout's manage.md has uncommitted owner edits (not used).
