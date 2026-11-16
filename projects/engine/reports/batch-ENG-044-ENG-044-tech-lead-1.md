# Tech-lead: batch ENG-044-ENG-044

## Decision

PASS. Draft PR opened. No blockers and no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/93
  - Base: main
  - Type: new
  - Pushed head: e9a05385ede683752451d4bd391712b16ecb1f68

### Merge risk
**low** - prompt text and a test only; a revert fully undoes it, it touches no script, state format, `REPO.md` field, or `criticalPaths` symbol, and the new test pins the git behavior the new rule relies on.

### Review focus
No hotspots: the change is prompt wording plus a test. The git behavior the rule depends on (copy dropped, conflict exits non-zero, abort restores HEAD) is asserted by the new test cases.

## What I reviewed

- Commit range: origin/main..e9a0538 (ead008d, 2bc66a0, e9a0538).
- Files:
  - commands/manage.md: +11/-2 (Batch gate step 2)
  - CHANGELOG.md: +8
  - tests/acceptance/test_checkout.py: +96 (new `SimplifyRebaseOnCopyOfLowerReworkTest`)
- Checks:
  - INVARIANTS.md: "Rules agree across agents" and "Merging stays gated".
  - I grepped agents/commands/pipelines/references for `rebase --onto` and `rebase --abort`. `agents/rebase.md:44` already aborts and leaves the branch unpushed, which agrees with the new rule. The new stop matches the step 2 fetch stop and the step 4 human-stop wording.
  - No `criticalPaths` symbol changed.
  - No open question was answered (PROJECT.md: none).
- Test run: I ran the new test class in the scratch with `python3 -m unittest test_checkout.SimplifyRebaseOnCopyOfLowerReworkTest` from tests/acceptance. All 3 cases pass (git 2.43).
- Stack check: a single branch on main whose diff holds only its own task.
- Issue line: none. The ticket's Source is a BACKLOG item and names no GitHub issue.

## Non-blocking notes

- I put the PR attribution line above the `<!-- cf-stack -->` marker, not at the very end. The footer contract runs from the marker to the end of the body, and the rebase agent rewrites that block.
- Preview checks has one entry: confirm the new test passes in the PR's CI run, which uses a newer git than the sandbox. This covers the ticket's Unverified assumptions about git rebase behavior.
- The test helpers `step_two` and `run_case` branch on a sub-case name instead of using a table. This is a style matter that earlier gates accepted.
