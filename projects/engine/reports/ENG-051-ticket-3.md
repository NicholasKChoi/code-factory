# ENG-051 ticket 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-051-auto-upgrade-state-in-manager-pass.md
Lint: `ticket-lint.py` clean.

## Summary

ENG-051 "Apply pending unattended state migrations in a manager pass", component `commands`, standalone, Risk high, about 140 LOC of prose plus one acceptance test class, no dependencies. Re-spec 2 resolves all five gaps from `ENG-051-spec-gate-2.md` and the doc-spot note, deciding each from the code at origin/main:

1. Lock rule: every lock-taking mode acquires under its own name before the auto-upgrade. `next` acquires under `next` and the pick's re-acquire only updates the mode (`lock.sh acquire` by the holder updates `mode`). A `next` that ends at "No active milestone" releases its lock. New project (no `$PROJECT_DIR`) and `status` run no migration and behave as today. HELD runs none.
2. Repo guard: after acquiring, `lock.sh status` (all projects) must show no other live lock with the same `repo` and a different `project` (lock JSON carries both). Otherwise fall back to today's behavior and name the holder. New criterion added.
3. Staging: `commands/upgrade.md` step 3 (`git -C "$FACTORY_DIR" add -A`) owns the commit. manage.md points at steps 2 and 3. `-A` is right for the state clone, and the dotfile problem is the code repo's. The `-u` text is removed, and a criterion requires a single staging rule.
4. Tests: the new case checks that `state-version.sh` one version below 007 lists 007 as `optional`, and that 007's first five lines carry `required: no` and `unattended: yes`. The duplicate template-version check and the hard-coded version 6 are gone. 007's idempotency and keep-owner-value behavior are checked by review reading its text, as the criterion now says.
5. Invariants: added `Plugin paths stay portable`.

Doc spots: Scope 5 is now a rule. Each `/code-factory:upgrade` mention in README, guide, init.md, and manage.md is checked. One that says a pending migration always needs the owner, or that a drive never upgrades, gets fixed. Mentions of steps the owner still runs by hand stay: init, auto false, a repo-guard skip, exit 3, `unattended: no`, and the legacy handoff. The base mentions are listed as examples, including manage.md Commits, Legacy handoff, and Handoffs.

## Diagrams

One Mermaid flowchart (read version, lock, act, record). It now shows HELD and the repo guard.

## Open questions

none

## Flags for the manager

- Type stays Chore. The change is owner-visible, which reads as Feature, but `templates/ticket.md` says a Feature never has Milestone `none`. Making it a Feature means planning it in a milestone. The manager's or owner's call.
- Overlap: none found with open tickets.
