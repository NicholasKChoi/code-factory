# ENG-032 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-032-prune-merged-openprs.md

## Summary

ENG-032 "Prune merged PRs from checkpoint.json openPRs" is a Chore in the `commands` component, about 6 prose lines in `commands/manage.md` plus one CHANGELOG line. It has no dependencies. The spec-gate gap is fixed with the owner's decision: the rule covers merged PRs only. At origin/main, step 0.2 detects merged PRs (the batched `gh pr list` call when the base tip moves) and has no closed-unmerged handling.

Changes:
- Step 0.4 now says the `openPRs` entry of a PR that step 0.2 found merged is removed, along with its `headSha` and `rerunTally`.
- Closed-unmerged PRs are explicitly out of scope.
- Criterion 2 now reads: a merged PR is not refilled from `gh pr view`.
- A new criterion forbids adding closed-PR detection.
- Scope notes that the Batch gate, Rebases, and babysit `headSha` writes need no change.

Changed criteria are tagged `(respec 1)`, and a `## Re-spec 1 - 2026-11-15` section was added. ticket-lint passes with exit 0.

## Diagrams

None. The ticket has the "no diagram required" line.

## Open questions

none

## Overlap

None found. The spec gate also found none.
