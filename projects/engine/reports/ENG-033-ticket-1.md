# ENG-033 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-033-tested-same-head-in-review.md (lint clean)

Summary: Bug, component commands, Milestone none, Priority standard, Risk high (changes a task state-machine transition in manage.md Batch gate; strongModelTriggers). About 15 lines of prose in commands/manage.md. Depends on none. Cause: Batch gate step 1 (and the restated skip sentence after step 5) skips a `tested` task whose tip equals the PR's recorded `headSha` but sets no status. The only `tested` to `in_review` transition is step 4 after a tech-lead push, so the row stays `tested` and run's "tested batch pending" check keeps re-entering `run`. Fix: set the skipped task `in_review` at once, with no push and no gate agents; a batch whose tasks are all skipped runs no simplify, suite, or tech-lead; the restatements agree. The hunk is kept narrow because ENG-031 edits step 1. Diagram: a state diagram of the added transition.

Invariants adjacent: Rules agree across agents; Merging stays gated.
Open questions: none.
Overlap: ENG-031 edits the same Batch gate step 1. Merge order is flexible if the hunk stays confined to the skip sentences. The dependency-closure case for a `tested` task above an `in_review` task is left out of scope.
Size: well under 400 lines; no split or design needed.
No scratch checkout was made. No criterion names a command.
