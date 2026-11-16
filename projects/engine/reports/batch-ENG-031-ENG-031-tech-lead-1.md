# Tech-lead: batch ENG-031-ENG-031

Decision: **APPROVE - PR opened**. There were no blockers and no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/79
  - Base: `main`. Status: `new`, draft. Head pushed: `af3ca8aee47fefdad6d4db4f532edc27b31f91ea`.
  - PR body: /home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/batch-ENG-031-ENG-031-tech-lead-pr-body.md

  ## Merge risk
  **low** - prose-only change to the manager and tech-lead prompts with no config field, CLI argument, state file format, or `criticalPaths` code; a revert fully undoes it.

  ## Review focus
  No hotspots: the change edits only prompt text, which no test can pin. It narrows what tech-lead pushes rather than widening it: a base-only branch is never pushed and its PR is never created or edited.

No issue line: the ticket's Source is a BACKLOG.md item and names no `GitHub issue #<n>`.

## What I reviewed

- Commits: `origin/main..af3ca8a` (341ba91, af3ca8a).
- Files: `commands/manage.md` (+27/-8), `agents/tech-lead.md` (+30/-19), `CHANGELOG.md` (+5/-0). Total +62/-27.

Invariants:
- **Merging stays gated:** no new `gh pr create`, ready, or merge path. The change only restricts pushes (a base-only branch is never pushed or PR-edited).
- **Rules agree across agents:** I searched `commands/`, `agents/`, `pipelines/`, `references/`, `docs/guide.md`, and `README.md` for "dependency-closed", "in the batch or `integrated`", "all in the batch", "every branch in the batch", and "each task branch". The only matches left are the updated Checkouts row and the new step 1 rule. `pipelines/standalone.md` delivery (a standalone task is ready only when every dependency is `integrated`) still agrees.
- **Plugin paths stay portable:** only `${CLAUDE_PLUGIN_ROOT}` references are used.

Tech-lead Load item 3 is feasible. `scripts/checkout.sh` `branch_source` falls back to `refs/remotes/origin/<branch>` when the branch has no task checkout. A base-only branch has an open PR, so it is on origin and the scratch can fetch it as a local branch.

## Non-blocking notes

- Merge risk is `low` although no test pins the change. The change is prose with no testable surface, the same call as the earlier prompt-only batches (ENG-028, ENG-030).
- Process note: in tech-lead push step 3, the added sentence "Never push a base-only branch." makes an already long line longer. No action needed.
