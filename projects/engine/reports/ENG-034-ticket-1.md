# ENG-034 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-034-update-pr-stale-risk.md (lint clean)

Summary: Bug, component agents, Milestone none, Priority high, Risk high (order of operations a result depends on, Batch gate control loop; adjacent invariants Rules agree across agents and Merging stays gated). About 20 lines of prose, no dependencies, On merge none.

Root cause: tech-lead pushes all branches (step 3) before rewriting bodies (step 5). A non-fast-forward stop at step 3 leaves already-pushed update PRs with new commits but the old body and Merge risk. The manager records them in_review and Auto-merge reads the stale risk.

Fix scoped: on a non-fast-forward stop, tech-lead rewrites the bodies of update PRs already pushed (no further push, no PR creation, no force), and reports rewritten or failed. A narrow manage.md Batch gate step 4 clause (the non-fast-forward sentence only) says a PR whose rewrite failed is not eligible for Auto-merge until rewritten.

Diagram: control-loop flowchart (read, act, record).
Open questions: none. Overlap: ENG-031/033 are not in tickets/ yet; the manage.md hunk is confined to step 4's non-fast-forward sentence to avoid conflict with their step 1 edits.
Not run: no mutation or search criteria; none needed. No scratch checkout made.
