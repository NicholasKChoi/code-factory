# ENG-054 implementer 3 (Rework 2, text)

- Ticket: ENG-054 (Rework 2)
- Branch: eng-054-auto-merge-callers-not-auto-merged-line
- Tip: 658bad1335d4ebf0281f2a8e2e8a263f09c75c28 (parent 5c35a1b)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-054-auto-merge-callers-not-auto-merged-line
- checkout.sh task: exit 0, reused at 5c35a1b. Own-commit check skipped: the checkout held no
  `origin/<branch>` ref before the call (common.md Checkouts, Skips); post-call tip equalled pre-call tip.

## Files touched

- commands/manage.md: Handoffs, "Filing happens only at Final summary step 4" replaced verbatim with
  "A decline is filed only at Final summary step 4"; rest of sentence kept.
- CHANGELOG.md: Unreleased ENG-054 entry, condition replaced verbatim with "and only when the PR has no
  earlier decline line, its class differs from the PR's latest decline line, or a later
  `resolved: ... (merged|closed)` line follows that line;" (lines rewrapped to the file's width only).
- Ticket: both Rework 2 boxes ticked.

## Doc claims

- manage.md Handoffs: "A decline is filed only at Final summary step 4, so a single-session `drive`
  files a decline its first pass logged at the session's end." True per Final summary step 4 (handoff
  filing for a drive pass with `questionBoard` true); narrowed to declines, so it no longer contradicts
  the same paragraph's immediate required-upgrade handoff.
- CHANGELOG: the condition now matches manage.md Auto-merge, Decline line, repeat rule (new line when
  no decline line exists, a different class, or a later `resolved: ... (merged|closed)` line).

## Tests / stages

Prose-only text rework: no code, tests, codegen, build, or lint apply. Scenario records from
implementer-2 stand; review 2 passed every other criterion. No mutation checks (no tests).

## Invariant check

Merging stays gated; Rules agree across agents: upheld (wording only; Handoffs and CHANGELOG now agree
with the Auto-merge rule).

## Unverified assumptions added

none

## Out-of-scope findings

none

## Status

needs_review
