# ENG-137 ticket 7 (re-spec)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-137-drive-pass-babysit-ci-wait-foreground.md

## Summary

ENG-137 "In a drive pass, babysitting waits on CI in the foreground under a bound" (Bug, component commands, Milestone none, Risk standard, about 45 LOC of prose, no dependencies). Re-spec folds in review 6 (NEEDS_SPEC):

- (a) `commands/upgrade.md` Permissions check: the `checks-evidence.sh` lookup now runs when `autoMerge.maxMergeRisk` is set or `babysit` is true. `merge.sh` and `merge-message.sh` keep the `maxMergeRisk`-only condition. The "three lookups are skipped" sentence and the cost sentence are fixed. The flag mapping is unchanged (plain `allow.sh`).
- (b) Denied babysit call: handled like the Auto-merge permission paragraph (log an `issue:`, plus a handoff item with plain `allow.sh`). Then babysitting ends for the pass, with no GREEN, no babysitter, and no retry for that PR or the PRs above it. The permission paragraph also states the babysit case, so "stop merging" is not its only action.
- (c) Decided without an owner question: accept and state it. After exit 124, a later open-PR pass re-checks the PR only when `maxMergeRisk` is set and `requireChecks` is true. Otherwise no later pass waits on its CI, and the failure reaches the owner through GitHub, as with `babysit` false. A new re-check mechanism is out of scope.
- Blocking text findings, now Scope rules and criteria:
  - The rule is keyed on `CODE_FACTORY_DRIVE_PASS=1` everywhere. The Mode `drive` intro must not claim an interactive `drive once` waits in the foreground.
  - The Auto-merge checks bullet names every source: `ci-wait.sh` exit 0, babysit's drive-pass call, and the open-PR pass's own step 3 call. No source excludes another.
  - Every "later/next open-PR pass re-checks" sentence (manage.md, CHANGELOG.md) carries the condition.

There are 12 criteria, each a scenario for the prose-only record. The first scenario is now a `drive-loop.sh` pass. Six criteria are new: interactive `drive once`, 124 with no re-check config, open-PR step 3 as a checks source, denied call, the upgrade lookup, and the contradiction sweep, which now also covers `docs/`.

History: one `## Re-spec 1` section already existed, so this one is `## Re-spec 2 - 2026-11-22` and the changed lines are tagged `(respec 2)`. The launch prompt asked for "Re-spec 1", but the template's numbering rule (existing count + 1) is what ticket-lint checks. Branch work at 1cb56a9 stands. The rework touches the Mode `drive` intro, the Auto-merge checks bullet and permission paragraph, the babysit 124 sentence and denial path, `commands/upgrade.md`, and the CHANGELOG entry.

## Diagrams

None ("no diagram required"; single component, not a control loop).

## Open questions

none

## Overlap

None found.

## Lint

`ticket-lint.py --graph --spec origin/main`: no errors, no warnings. Risk is standard, so spec-gate runs the checklist; I ran no self-check. Criteria contain no runnable commands. The quoted base text matches origin/main b393358: "start `ci-wait.sh` again", the `requireChecks` bullet, and the upgrade skip rule.
