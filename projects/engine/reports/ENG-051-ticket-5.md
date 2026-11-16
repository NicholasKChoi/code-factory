# ENG-051 ticket re-spec 4

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-051-auto-upgrade-state-in-manager-pass.md (ticket-lint clean)

## Summary

ENG-051 "Apply pending unattended state migrations in a manager pass" (Chore, commands, Risk high, no dependencies; LOC estimate raised from 140 to 200). This re-spec folds in the tech-lead hotspot from batch-ENG-051-ENG-051-tech-lead-1.md:
- New Scope 8 adds `scripts/upgrade-plan.sh <FACTORY_DIR> <PROJECT_DIR>`, which makes the two mechanical decisions.
  - Its pending list comes from `state-version.sh`, which it calls; that script's output is unchanged.
  - The repo guard runs first. Another project's live lock on the same `repo` makes it exit 4 and print that holder's project, mode, and phase. The caller's own lock, a lock on another repo, and a lapsed lease are ignored.
  - It prints the runnable migrations in `<file> required|optional` form, up to the first migration with `unattended: no` in its first five lines. That migration is printed as a final `stop <file>` line.
- Scope 1's Plan, Run, and Stop bullets now have manage.md run the script and act on its exit code and output. manage.md no longer restates the guard comparison or the header rule.
- Scope 7 adds `tests/acceptance/test_upgrade_plan.py`. Four `(respec 4)` criteria cover the four cases in the report: the stop at the first `unattended: no`, the five-line rule, the guard tripping, and the guard ignoring own, other-repo, and lapsed locks. Each criterion names the break its test must catch.
- Other updates:
  - A lint criterion for the script.
  - Invariants: adds Merging stays gated (`scripts/**`).
  - Out of scope: still excludes changes to `state-version.sh` output and `lock.sh`, and now also leaves upgrade.md step 1's lock check unchanged.
- All owner decisions from Re-spec 1 to 3 are kept.
- Branch be09722 stands except manage.md Auto-upgrade steps 2 and 3, which become script calls. The CHANGELOG entry gains the script.

## Diagrams

One Mermaid flowchart of the pass-start control path, updated: after the lock is acquired, the pass runs upgrade-plan.sh. Exit 4 or another nonzero exit goes to the fallback, a stop line leads to a commit and then the fallback, and the release edge before the blocked stop stays.

## Open questions

none

## Overlap

None with open tickets. ENG-057 touches the commands/upgrade.md Permissions check, a different section.

## Not folded in

- The tech-lead's non-blocking notes 1 and 2 are not folded in, because the manager did not ask for them:
  - Note 1: with only optional migrations left, a project sent to the fallback by the guard goes on while another project's manager upgrades the state.
  - Note 2: two drive loops on one repo starve each other's auto-upgrade.
- If either should be handled, it is an owner call.
- No scratch checkout was used.
