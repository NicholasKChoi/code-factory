# Tech-lead report: batch ENG-198-ENG-198

Decision: no blockers, no untested hotspots. Opened the draft PR.

PR: https://github.com/NicholasKChoi/code-factory/pull/285 (base main, new, head 3c635bbd5a9752b6904a40c99ceb7839f1327344)

## Merge risk
**medium** - changes the manager's base-behind routing and the rebase agent's push authority in prompt files read by every pass; backward-compatible, and a revert restores the old routing.

## Review focus
No hotspots: prose-only change to prompts with no script or code path; the one force-push path (rebase agent, `--force-with-lease` through `push.sh`) already existed for stack conflicts, and the new merge case pushes without force.

## Reviewed
Commits 949e5ad5, 53cb715b, 3c635bbd against origin/main: README.md, agents/docs.md, agents/implementer.md, agents/rebase.md, commands/manage.md, docs/guide.md. +130/-33, all prose.

Invariants checked: rules agree across agents, merging stays gated (no merge or un-draft added), plugin paths portable. No open questions answered. No migration needed (no REPO.md or state format change). Stack check: standalone, no stack.

## Notes (non-blocking)
- The change is prose, so no test pins it. The ticket's review-checked-prose rule covers this, and `tests/acceptance/test_rebase.py` is unchanged.
- The rebase agent now force-pushes a standalone PR after resolving a conflict it judges mechanical. The only guard is the agent's own judgment. Semantic or uncertain conflicts abort.
- The ticket's unverified assumption (GitHub `rebase` merge method with a merge commit in the branch) is untested. The repo uses `squash`, so it does not apply here.

## Verdict
verdict: OPENED
pr: ENG-198 285 3c635bbd5a9752b6904a40c99ceb7839f1327344 new
