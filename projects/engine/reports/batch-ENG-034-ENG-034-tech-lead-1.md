# Tech-lead: batch ENG-034-ENG-034

## Decision
PASS. Draft PR opened. No blockers, no untested hotspots.

## PRs (bottom to top)
- https://github.com/NicholasKChoi/code-factory/pull/81, base `main`, **new**, head `6dc0d64303318ecabf76f132274eb75574e89c64` (ENG-034, branch `eng-034-update-pr-stale-risk`)

### Merge risk
**low** - prompt text only. A revert fully undoes it, and it touches no API, schema, CLI, config, or `criticalPaths` file. The new Auto-merge condition can only stop merges, never allow more.

### Review focus
No hotspots: the change is prose in two prompts that no test can pin. If the manager overlooks the stale-body file, behavior is the same as on the base branch: the PR keeps its old body. The only new action is a body PATCH, and no added step opens, readies, or merges a PR.

## What was reviewed
- Range `origin/main..eng-034-update-pr-stale-risk`: 4f76215 and 6dc0d64, both on `main`.
- Files: `agents/tech-lead.md` (+13/-4), `commands/manage.md` (+22/-2), `CHANGELOG.md` (+6).
- Reviewable LoC: +35/-6 (CHANGELOG excluded).
- Invariants checked:
  - Merging stays gated: no added `gh pr create`, `ready`, or `merge`. The manager's new action is a body PATCH only.
  - Rules agree across agents: I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and README for the non-fast-forward stop, "no PRs opened", stale-body, and the Auto-merge conditions. tech-lead.md and manage.md agree on the file name `pr-<n>-stale-body-<k>.md`, the per-update rewritten/failed report, and the retry and close rules. Mode `babysit` merges only "under Auto-merge", so it picks up the new condition.
  - State upgrades are never skipped: its Paths do not match the diff. The stale-body file is optional: no file means no item, so no migration is needed.
- Stack check: a single branch on `main`, and the diff holds only this task. No existing PR for the branch before opening.
- PR body file: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/pr-81-tech-lead-body.md`. No issue line, because the ticket Source is a BACKLOG item. No Preview checks, because Unverified assumptions is none.

## Non-blocking notes
- Closing a stale-body item when a later tech-lead report says the body was rewritten depends on the manager linking that report to the file. If it misses the link, the next Batch gate entry would PATCH an older body over the newer one. The prose states the rule clearly. It is noted here as the one ordering assumption in the change.
- The manager finds stale-body files by listing `reports/`. The prose says "for every such file present" without naming the listing command. Low impact.
