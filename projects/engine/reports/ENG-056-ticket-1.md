# ENG-056 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-056-auto-merge-match-head-commit.md
Lint: ticket-lint.py passed with no errors.

Summary: Bug, component commands, standalone, Priority standard, Risk high (it changes behavior the "Merging stays gated" invariant guards). About 25 lines of prose, no dependencies. The fix is prose only in commands/manage.md Auto-merge: `gh pr merge` gets `--match-head-commit <sha>`, where sha is the head the checks evidence was taken at (the head checks-evidence.sh printed, or the recorded openPRs.<PR>.headSha for Batch gate step 5 and babysit GREEN), never a head read fresh before the merge. A refusal because the head moved counts as not qualified this pass, with no retry. The ticket also covers the rebase case, agreement across callers, doc greps and a CHANGELOG entry. The acceptance criterion uses the prose-only scenario (qualified at head A, pushed to B, must not merge B).

Diagrams: none (single-component, one-line sentence).
Open questions: none.
Unverified assumption: GitHub refuses the merge on a head mismatch, also with `--admin`.
Overlap: other Auto-merge backlog items touch the same section of manage.md (the `not auto-merged:` form, ci-wait cost, allow.sh upgrade check). They are excluded in Out of scope, and their tickets will edit nearby lines.
Scratch checkout: none made.
