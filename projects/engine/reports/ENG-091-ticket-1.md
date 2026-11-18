# ENG-091 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-091-squash-commit-type-badge-and-body.md

Summary: Chore, component commands, about 30 lines of prose, Risk standard, Depends on none. The ticket covers two things:
- agents/tech-lead.md step 4 gives the PR title a type prefix (feat/fix/chore/docs, highest type wins for a mixed batch).
- commands/manage.md Auto-merge passes `--subject "<title> (#<n>)"` and `--body-file` for squash and merge, and neither for rebase. The body holds the summary lines (not the issue line), Source, Merge risk, Pipeline, and the co-author trailer, with no ticket ids.

Criteria: a prose-only scenario criterion, the title rule, the per-method flags, the unchanged pin and admin handling, a clean body file, consistency by grep, lint, and invariants.

Depends on ENG-088: none. ENG-088 edits Batch gate step 2. This ticket edits Auto-merge, the Batch gate step 5 summary line only if the grep finds it stale, and tech-lead.md step 4. If the grep makes this ticket touch step 2, add the dependency.

Diagrams: none (one-line statement in the ticket).

Open questions:
- owner: keep ticket ids out of the commit body (the default written into the ticket) or allow them in `Source:`.

Out of scope, from the issue: proposal 3 (hidden suggested-message block for hand merges) and proposal 4 (`autoMerge.commitStyle`, which needs a migration and stateVersion bump). Both would be separate tickets.

No overlap with other open tickets found. Lint passed. No scratch checkout was made, so none to remove.
