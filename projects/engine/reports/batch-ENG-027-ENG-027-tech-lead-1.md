# Tech-lead: batch ENG-027-ENG-027

## Decision

APPROVE: draft PR opened. No blockers and no untested hotspots.

## PRs (bottom to top)

- ENG-027: https://github.com/NicholasKChoi/code-factory/pull/65 - base `main` - **new** - head `8415a7133f16aa8228a0b47992281f9259d95883` (draft)

  ## Merge risk
  **low** - prompt and template-comment text only; no public surface, no `criticalPaths` entry, and a revert fully undoes it.

  ## Review focus
  No hotspots: prompt text with no script reader; a wrong issue line closes or leaves open a GitHub issue, which a human reopens or closes by hand.

Body file: `$PROJECT_DIR/reports/pr-65-body.md`.

## Reviewed

- Range: `origin/main..eng-027-close-source-issue-on-merge`, one commit `8415a71`.
- Files: `agents/tech-lead.md` (+13), `agents/ticket.md` (+3), `templates/ticket.md` (+3), `CHANGELOG.md` (+4). Reviewable +19/-0.
- Invariants checked: Rules agree across agents (grepped agents/, commands/, pipelines/, references/, templates/, scripts/ for PR body and `Source` statements; rebase.md rewrites only the stack footer, manage.md auto-merge reads only the merge-risk line, debug.md passes the RCA path as Source and the new ticket.md bullet covers adding the issue); State upgrades are never skipped (template change is an HTML comment, no field added; `ticket-lint.py` blanks comments, and the template plus the ENG-027 ticket lint clean); Merging stays gated (no new gh pr create/ready/merge path).
- Open questions: PROJECT.md has none; the ticket has none.

## Non-blocking notes

- The PR body carries `Fixes #46` as the last Summary line, applying the rule this PR adds (ENG-027 is the only ticket naming `GitHub issue #46`). The issue closes when PR 65 merges into `main`. The tech-lead prompt in force does not yet require that line; remove it from the body if the owner wants #46 closed by hand.
- The rule scans tickets "whatever its status", as the ticket specifies. A discarded or superseded ticket naming the same issue that depends on the shipping ticket would leave the shipping PR with `Refs` only, and the issue would never close. The scan also covers only this project's `tickets/`, so a ticket in another project naming the same issue is not compared. Both are spec choices; consider them for a follow-up.
- `gh pr edit` failed on the Projects (classic) GraphQL deprecation error, so I set the body with `gh api -X PATCH repos/<repo>/pulls/65 -F body=@<file>`. Other agents that call `gh pr edit --body-file` (tech-lead, rebase) may hit the same error.
- The PR body omits the Claude Code attribution line because the stack footer has to stay last (rebase replaces everything from the marker to the end). This matches earlier factory PR bodies.
