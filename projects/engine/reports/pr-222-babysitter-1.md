# PR #222 babysitter tick 1 (ENG-149, question bot --only)

Verdict: ESCALATE (no checks ever started; PR has merge conflicts with main)

- PR state: OPEN, draft, headRefOid f2a5e4d91497c1471b5081ff2678acb01c50596f (matches expected).
- `gh pr checks 222`: "no checks reported on the 'eng-149-question-bot-only-one-board' branch".
- `gh pr view 222 --json statusCheckRollup`: empty rollup.
- `gh run list --branch eng-149-question-bot-only-one-board`: no runs.
- `mergeStateStatus`: DIRTY (conflicts with the base).
- `.github/workflows/ci.yml` (origin/main) triggers on `pull_request` and `push` to main. A PR with
  merge conflicts usually gets no `pull_request` run, which fits the empty run list. The draft flag
  does not block `pull_request` runs, so it is not the cause.

Classification: not a check failure, so no rerun or fix was attempted. Resolving a conflict with main is
a logic decision, not a mechanical fix. No scratch checkout was created, and nothing was pushed.

Needed from the owner or implementer: rebase or merge `origin/main` into
`eng-149-question-bot-only-one-board`, resolve the conflicts, and push. Then the next tick should see
CI runs on the new head SHA.
