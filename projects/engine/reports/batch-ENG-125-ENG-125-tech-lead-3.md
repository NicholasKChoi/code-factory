# Tech-lead: batch ENG-125-ENG-125

## Decision
PASS. No blockers and no untested hotspots, so the draft PR is open.

## PRs
- https://github.com/NicholasKChoi/code-factory/pull/186 - base `main` - new - head 413a26677cf1cbf101e09c403ddaba6ec7cc8f52

### Merge risk
**low** - prose-only prompt change. A revert undoes it fully. It touches no API, schema, CLI, config, or `criticalPaths` symbol. Repo policy rules out wording tests for prompts, so no test pins this text.

### Review focus
No hotspots: prompt prose with no executable logic. The single statement of the procedure is in `references/common.md`, and the two agent files only point at it.

## Reviewed
- Range: 8dec12f290d6acb6e7c49d8d6311a0b4b1163427...413a26677cf1cbf101e09c403ddaba6ec7cc8f52 (2 commits)
- Files: CHANGELOG.md, agents/acceptance-test.md, agents/implementer.md, references/common.md
- Size: +46/-9, all prose
- Invariants checked:
  - Rules agree across agents: no agent, command, pipeline, or reference outside the diff still says to undo a break in the task checkout. `agents/review.md` reads the mutation record but makes no claim that conflicts with the new rule.
  - Merging stays gated: no new PR path.
  - Plugin paths stay portable: the diff uses only `${CLAUDE_PLUGIN_ROOT}`.
  - State upgrades: no state format change.
- PR body: `Fixes #178`. ENG-125 is the only ticket whose Source names `GitHub issue #178`.

## Non-blocking notes
- `references/common.md` step 1 pipes `git diff --binary HEAD | git hash-object --stdin` without `pipefail`. A failed diff would hash empty input on both sides, and the before/after comparison would still match.
- A `checkout.sh clean` that runs while a mutation check is in progress could remove the `mutate-<id>` scratch, because clean removes this project's scratches. Existing `review-<branch>` and `regress-<id>` scratches already carry the same risk, so this is not new.
