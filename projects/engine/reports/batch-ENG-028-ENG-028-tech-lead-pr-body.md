## Summary
`/code-factory:init` now warns when the owner enables `autoMerge` (non-empty `maxMergeRisk`) while `requireChecks` is true and the repo has no GitHub Actions workflows. In that state no PR has checks, so none ever auto-merges. The Confirm reply shows the warning and offers setting `requireChecks` false or keeping it; `requireChecks` stays true until the owner answers. With CI, or with `maxMergeRisk` empty, nothing changes. `babysit` and the warning now share one CI check (workflow files under `.github/workflows/`). Source: GitHub issue #45. Non-goals: detecting non-Actions CI, changing the merge path in manage.md.

## Merge risk
**low** - prose change to the init command prompt; no script, schema, config field, or `criticalPaths` symbol touched, and a revert undoes it.

## Review focus
No hotspots: prompt prose in one command file plus a changelog line; no logic to break and no state or REPO.md format change.

## Reviewer guide
Reviewable change: +12/-3 LoC (prose in a command prompt; CHANGELOG line included)
- [`commands/init.md`](https://github.com/NicholasKChoi/code-factory/pull/63/files#diff-7528de41e7db58db3e60d449ef4ddea402a6de7c8f31facf87e47e46cfba33e3) - adds a CI detection bullet, the autoMerge warning rule, and the Confirm reply line; verify the warning fires only for non-empty `maxMergeRisk` with `requireChecks` true and no workflows, and never flips `requireChecks` itself.

## Invariants and scope
Invariants touched: none. `requireChecks` is never changed by init without the owner's answer; the default for `babysit` is unchanged in effect.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #63

🤖 Generated with [Claude Code](https://claude.com/claude-code)
