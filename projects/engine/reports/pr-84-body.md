## Summary
The closing sentence of the backlog-intake paragraph in `commands/manage.md` had the wrong subject: it read as if milestone stage 0 files no second question for any item it already filed or tagged, at any time. It now says stage 0 files no second question for an item that intake already filed or tagged in this pass, which matches the rule in `pipelines/milestone.md`. Wording only; no behavior change. Non-goals: any other manage.md text.

## Merge risk
**low** - docs-only wording fix in one prompt paragraph; a revert fully undoes it, no public surface or critical path is touched.

## Review focus
No hotspots: a one-sentence prose fix that now agrees with the matching statement in `pipelines/milestone.md`.

## Reviewer guide
Reviewable change: +1/-1 LoC (CHANGELOG entry excluded)
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/84/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - the closing sentence of the intake paragraph now names intake, in this pass, as the filer; check it matches `pipelines/milestone.md` stage 0.

## Invariants and scope
Invariants touched: none (the sentence still agrees with `pipelines/milestone.md`). Does not change any intake or stage 0 behavior.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #84
