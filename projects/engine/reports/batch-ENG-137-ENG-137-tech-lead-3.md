# Tech-lead: batch ENG-137-ENG-137

Decision: **OPENED** (no blockers, no untested hotspots)

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/195: draft, base `main`, **new**. Pushed head `31b808e5c06064ea71af4d5a3071c98fd1fa75c1`. The title comes from `pr.sh create`.

### Merge risk
**medium** - changes the manager command's babysit and Auto-merge checks rules and the upgrade permission lookup (the plugin's command surface); backward-compatible prose that a revert fully undoes, with no script, schema, or `criticalPaths` change.

### Review focus
No hotspots: prose-only change. The script it calls, `checks-evidence.sh`, is unchanged, and `tests/acceptance/test_checks_evidence.py` pins its exit codes (0, 124, other). The new prose only routes those exits, and merging still goes only through Auto-merge.

## What I reviewed

- Commit range: `949ca8d` (merge-base with origin/main) to `31b808e`, 4 commits.
- Files: `commands/manage.md` (+40/-12), `commands/upgrade.md` (+4/-3), `CHANGELOG.md` (+1). Total: +45/-15 LoC.
- Checks:
  - INVARIANTS.md: Rules agree across agents, Merging stays gated, and Plugin paths stay portable. No violation found.
  - The `checks-evidence.sh` usage header matches the new call, with 4 arguments and the default bound.
  - The Auto-merge checks bullet lists every source without making any one exclusive.
  - The upgrade lookup condition and the cost sentence match each other.
- Issue line: ENG-137 and ENG-122 (integrated) both name GitHub issue #179. Neither depends on the other, so the higher id, ENG-137, carries `Fixes #179`.
- Stack check: one member on `main`; no open PR existed before this run.

## Non-blocking notes

- When the PR's current head differs from the recorded head, `checks-evidence.sh` waits on the current head, but babysit logs GREEN at the recorded head. `ci-wait.sh` on the base behaves the same way, and the merge pin (the recorded head) makes GitHub refuse such a merge. This is not a regression.
- With `checks-evidence.sh`, a `gh pr view` failure gives exit 1, and in a drive pass that launches the babysitter. This matches the "any other non-zero" rule in the ticket.
