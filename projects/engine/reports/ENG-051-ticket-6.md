# ENG-051 ticket author 6 (Re-spec 5)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-051-auto-upgrade-state-in-manager-pass.md

Lint: `ticket-lint.py` passes with no errors.

## Summary

ENG-051 "Apply pending unattended state migrations in a manager pass" (commands, Chore, Milestone none, Risk high, about 210 LOC, no dependencies). Re-spec 5 closes the three gaps in spec gate 5 using the fixes it proposed:

1. **What is left after a stop**: new Scope 1 step "What is left". After the run or any stop (a plan `stop` line, exit 3, another nonzero exit, a denied call, a repo-guard skip, or a plan error), manage.md re-runs `state-version.sh` and takes the remaining `required|optional` kinds from its output alone. Exit 0 from the re-run means nothing is left. Criterion 3 (respec 5) covers two cases: an optional stop migration with a required one behind it, and a runtime stop that has no plan line.
2. **Plan output**: Scope 8 says stdout holds only the migration lines and the `stop` line, with no `current/target` line. The commit message's version reached comes from `state-version.sh` or `REPO.md` (Scope 1 Commit, criterion 1).
3. **Exit codes**: 0 for a plan (including nothing pending; `state-version.sh` exit 1 is normal), 4 when the guard trips, 2 for errors: wrong argument count, missing `REPO.md`, or a failing `lock.sh status`. A failing `lock.sh status` is an error, never read as a clear guard. A new test criterion covers the output and exit codes.

**allow.sh check**: a rule is needed. `scripts/drive-loop.sh` runs `claude -p` with no permission-mode flag, and `commands/upgrade.md`'s Permissions check states that a drive pass is denied a call that has no rule. The `allow.sh` base group lists neither `state-version.sh` nor any migration path. New Scope 9 adds base rules for `scripts/upgrade-plan.sh`, `scripts/state-version.sh`, and `.sh` files under `migrations/`, and names them in the header's "Always allowed" list. A new criterion follows the `test_checks_evidence.py` allow-rule test pattern. Scope 1 treats a denied call as a stop that falls back and names the `allow.sh` command. Two items are added to Out of scope: further `allow.sh` changes, and adding the new rules to upgrade.md's Permissions check.

I made the `migrations/` rule a judgment call. Without it, a `.sh` migration can never run unattended. If you want the change kept to the two scripts only, drop that rule from Scope 9 and the criterion; a denied call then stops the auto-upgrade at that migration.

## Other changes

- The diagram routes every stop, guard skip, and plan error through "re-run state-version.sh" before the fallback.
- The Invariants note for "Merging stays gated" says the new allow rules allow no gh command.

All owner decisions are unchanged: 007 writes `auto: true`, and a missing header means safe.

## Branch work

The task checkout `eng-051-auto-upgrade-state-in-manager-pass` at be09722 has no `upgrade-plan.sh` or its test yet. Its upgrade.md, docs, template, migration 007 and its test still apply. manage.md's Auto-upgrade steps change.

## Diagrams

One flowchart (control loop at the start of a pass), updated.

## Open questions

none

## Overlap

No overlap found with other tickets.
