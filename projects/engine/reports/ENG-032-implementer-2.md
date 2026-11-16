# ENG-032 implementer 2 (Rework 1)

- Branch eng-032-prune-merged-openprs, tip a1f905e0c218bbe3ef9f5279315814d403e1a46e (was fa21abd).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-032-prune-merged-openprs

## Files touched
- commands/manage.md: run step 0.2 (Merges) now says "Merged -> `integrated` and remove its `openPRs` entry (`headSha`, `rerunTally`) from `checkpoint.json`"; step 0.4 restored to base wording; Recorded PR head says "Never fill it for a merged PR.", rewrapped (max 101 columns).
- CHANGELOG.md: Unreleased entry now names run step 0.2 (Merges).

## Required fixes
- [x] Removal moved from 0.4 to 0.2; 0.4 restored.
- [x] "Never fill it for a merged PR"; lines about 100 columns.
- [x] CHANGELOG names step 0.2 (Merges).

## Checks
- Prose-only change; no code, tests, or assertions touched. Lint/unit/acceptance not run (no code or script changed). No codegen/build configured.
- Auto-merge section and babysit already reconcile per step 0 (Merges); grep of `openPRs` in manage.md shows no contradicting wording (remaining mentions are headSha/rerunTally writes on open PRs).
- Doc claims: step 0.2 sentence and CHANGELOG sentence are true of the manage.md text at step 0.2; Recorded PR head sentence is a rule statement.
- Mutation checks: none (no tests).
- Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
