# ENG-032 implementer report 1

- Branch: eng-032-prune-merged-openprs, tip fa21abd907a2fb0d13b40c368591c868e5792242
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-032-prune-merged-openprs

## Files touched
- commands/manage.md: run step 0.4 now removes the openPRs entry (headSha, rerunTally) of each PR step 0.2 found merged; "Recorded PR head" says a merged PR has no entry and is not refilled.
- CHANGELOG.md: one Unreleased line.

## Doc claims
- "Remove the `openPRs` entry (its `headSha` and `rerunTally`) of every tracked PR step 0.2 found merged in this pass." (manage.md step 0.4; step 0.2 Merges marks merged PRs from the batched gh pr list.)
- "A merged PR has no entry and is not refilled." (manage.md Recorded PR head; the fill-once rule is already scoped to open PRs.)

## Checks
- Grep of commands, pipelines, agents, references, templates for openPRs: other hits (Batch gate, Rebases, babysit headSha writes; pipelines/milestone.md initial `{}`) act on open PRs only, unchanged. migrations/006 untouched.
- Prose only: no tests, codegen, build, lint, or script changes; no mutation checks apply. No closed-unmerged handling added.
- Invariant "Rules agree across agents": no other doc states a conflicting openPRs rule.

## Out-of-scope findings
none

Status: needs_review
