# ENG-051 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main. The two open owner questions (007 default value, meaning of a missing `unattended:` header) are
filed separately and not re-judged, but both decide main-path behavior, so the ticket is not READY until they are answered.

## Gaps

1. Scope 1, "takes the lock first (every mode except status)" - `next` does not know its mode until it has picked one
   (manage.md Mode: `next` step 3 takes the lock under the chosen mode's name, and "no active milestone" takes no lock).
   The New project path has no `$PROJECT_DIR` to lock at all, and `state-version.sh` runs before it. An implementer would
   guess the lock mode name for `next` and what a new-project pass does at exit 1. Fix: state the rule, e.g. "`next`
   and `drive` acquire under their own name before the upgrade, and the pick re-acquires under the chosen mode (re-acquire is
   fine); New project and a `next` that ends with no lock fall back to today's behavior (no auto-upgrade)".

2. Scope 1 / Context - the lock is per project (`lock.sh`, file keyed by PROJECT_DIR hash) but migrations rewrite repo-wide
   state (`REPO.md`, state-dir layout). `upgrade.md` step 1 refuses under any live manager lock whose `repo` is this repo;
   the ticket drops that guard, so two projects' managers can migrate or run on a half-migrated state. Fix: require the
   auto-upgrade to check `lock.sh status` for another live lock with the same `repo`, and say what happens (skip the
   auto-upgrade and fall back to today's behavior, with the held-by line in the handoff or Needs you).

3. Scope 1 - the commit says "staged by explicit paths or `git add -u`", while `commands/upgrade.md` step 3 (which the
   ticket says is the single description) uses `git add -A` in the state dir. A migration that creates a file (005 converts,
   future ones add files) is missed by `-u`. Fix: either one rule in both (step 3 owns the commit and manage points at
   it) or say how new files are staged (migration-listed paths, or `git add -A` inside `$FACTORY_DIR` is fine since the
   dotfile problem is the code repo's). Pick one and make both files agree (Rules agree across agents).

4. Acceptance criterion 7 / Scope 7 - "template's `stateVersion` equalling the highest migration number" already exists:
   `tests/acceptance/test_task_clones_migration.py::test_template_version_is_the_highest_migration_and_state_version_agrees`
   passes unchanged once 007 and the template bump land, so a new case would be a duplicate. Also "pending at version 6"
   pins a number that goes stale. Fix: the new case asserts that `state-version.sh` on a state at the version before 007
   lists the 007 file as `optional`, and that its first five lines carry `required: no` and `unattended: yes`; no
   duplicate of the template check. If the owner answers question 2 as "add the header to 001 to 006", add a row for each
   migration having the header in its first five lines.

5. Invariants field - the ticket edits `commands/**`, which `Plugin paths stay portable` guards (new text will carry
   `${CLAUDE_PLUGIN_ROOT}` paths). Add it to the field.

## Notes

- Type is Chore but the change alters what a drive does to state; the ticket already flags it. Consider Type `Feature`/
  owner-visible so the report and CHANGELOG read right.
- Migration 005 (`allow.sh` writing permission rules into the code repo's settings, when the owner had allowed scripts)
  would run unattended under auto if a missing header means `yes`. Include it when answering open question 2.
- Doc grep targets confirmed on main: README.md:77, docs/guide.md:57, :73 (UP node), :106, :119, :132, :143, commands/init.md:24
  and :29, manage.md lines 26-30, 252, 502, 728. Lines 252 (read-only state commit) and 502 (legacy worktree handoff) also
  name `/code-factory:upgrade` and need a check that they agree after auto-upgrade; the ticket lists only the Handoffs list.
- Risk `high` is right (order of operations, invariant paths). Unverified assumptions `none` is fine: no external service.
- No open ticket in the graph removes or replaces the code this touches.
