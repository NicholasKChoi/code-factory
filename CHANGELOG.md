# Changelog

## Unreleased

- Merge spec-review and code-review into one `review` agent; it also reads REVIEW.md.
- Per-ticket risk tier (`low | standard | high`) drives models and which gates run.
- Reworks re-run only the bouncing gate in full; the others check the delta. `reworkCap` 3,
  `respecThreshold` 2.
- CI is watched by `scripts/ci-wait.sh`; the babysitter runs only on a red result.
- Agents load only the files their role needs and write full reports to `reports/`.
- Cheaper default models: haiku for suite and babysitter, sonnet for spec-gate, acceptance-test,
  ticket, and implementer.
- Simplify runs once per batch; tech-lead runs a reduced check on all-low-risk batches.
- Per-repo `babysit` switch in REPO.md to turn CI watching off.
- Optional native GitHub stacks (`stacking: gh-stack`).
- Retro gathers PR comments with `scripts/pr-comments.sh` and runs at cap hits and milestone close.
- REPO.md review checklist drafted by init for the repo's stack.

## 0.1.0

- Initial engine: manager, init, new-project commands; 12 agents; templates; state-dir scripts.
