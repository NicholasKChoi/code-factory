# ENG-051: Apply pending unattended state migrations in a manager pass

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: standard
- **Risk**: high
- **Invariants**: State upgrades are never skipped (adds a REPO.md field and a migration header field); Rules agree across agents (manage.md, upgrade.md, init.md, README, docs/guide.md all state who runs upgrades)
- **Unverified assumptions**: none
- **LOC estimate**: 120 (prose in `commands/manage.md` and `commands/upgrade.md`, `templates/REPO.md` field, one `.md` migration, doc and CHANGELOG lines; no script logic)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #85; `$FACTORY_DIR/discovery/standalone-2026-11-15-4.md` item 3

## Context

When the plugin updates, a repo's state lags until the owner runs `/code-factory:upgrade` by hand. Today `commands/manage.md` ("Load state") makes a pass stop with `blocked: state upgrade required` when a `required` migration is pending, and nags "run `/code-factory:upgrade`" every pass when only `optional` ones are. `/code-factory:upgrade` also refuses to run under a live manager lock, so the owner must time it around a drive. The version check runs before the manager lock is taken, so the manager cannot upgrade where it checks today.

Note on Type: the manager set Chore, but this changes what a drive does to state (owner-visible). The ticket keeps the type as given; the report flags it.

## Scope

1. `commands/manage.md`, "Load state" and "Manager lock": when `state-version.sh` exits 1 and `REPO.md` `upgrade.auto` is true, the pass takes the lock first (every mode except `status`), then runs the pending migrations itself, in the printed order, exactly as `commands/upgrade.md` step 2 does (`.sh` as `bash <file> "$FACTORY_DIR"`, `.md` by following its instructions), setting `stateVersion` in `REPO.md` after each one. Then it commits the state (`code-factory: upgrade state to v<n>`, staged by explicit paths or `git add -u`, never `-A`), pushes when `pushState` is true, and goes on with its mode in the same pass. A migration that cannot run unattended stops the auto-upgrade at that point: a `.sh` exiting 3 with a `normal-shell:` line, any other nonzero exit, or a migration whose header says `unattended: no`. Then the pass falls back to today's behavior for what is left: `required` left means the handoff plus `blocked: state upgrade required`; only `optional` left means "run `/code-factory:upgrade`" under Needs you. The handoff names the remaining migration and, for exit 3, the printed `normal-shell:` command. `stateVersion` stays at the last migration applied. With `upgrade.auto` false or missing, nothing changes from today. `status` keeps only reporting.
2. Every `cleanup:` line a migration prints during an auto-upgrade goes into a handoff item (Mode `drive`, Handoffs) or Needs you, not dropped. One log line per migration applied goes in the run log and the pass summary.
3. `commands/upgrade.md`: the header sentence "A drive pass never runs it" and the "Writing a migration" section change. Writing a migration documents the `unattended: yes|no` header, within the first five lines next to `required:`, which says whether the migration can run with no owner present (no question to the owner, no need for a normal shell beyond its own `normal-shell:` exit 3). Step 2 stays the single description of how a migration is run; manage.md points at it rather than restating it. `/code-factory:upgrade` run by hand after an auto-upgrade finds nothing pending.
4. `templates/REPO.md`: new `upgrade:` block with `auto: true`, with a comment line stating what it gates. `stateVersion` in the template goes to the next migration number. New migration `migrations/007-upgrade-auto.md` (`required: no`, `unattended: yes`) adds the block to an existing `REPO.md` when missing, copied from the template, and changes no value the owner set.
5. Docs that the change makes untrue, to be found by grep and fixed (names only, wording is the implementer's): `README.md` (the line telling the owner to run `/code-factory:upgrade`), `docs/guide.md` (the upgrade section and its diagram, and the sandbox conversion note that says upgrade is by hand), `commands/init.md` where it sends the owner to `/code-factory:upgrade`, `commands/manage.md` mentions of a required upgrade as a handoff (Handoffs list). `references/common.md` exit 5 pointer to `/code-factory:upgrade` stays.
6. `CHANGELOG.md` `## Unreleased` entry.
7. Tests: the repo has no harness for manager prompts. Existing acceptance tests that check migration or upgrade text (for example `tests/acceptance/test_task_clones_migration.py`, `tests/acceptance/test_checkout.py` asserting `/code-factory:upgrade` in stderr) keep their assertions. Add an acceptance case for the migration (`migrations/007-upgrade-auto.md` is followed by hand, so the case covers `state-version.sh` reporting it pending at version 6 and the template's `stateVersion` equalling the highest migration number); the implementer adds more only where a script changes.

**Out of scope:** changing `scripts/state-version.sh` output format; changing `scripts/migrate-state.sh` or migration 005; auto-running migrations in `status`, `init`, or interactive sessions beyond what the lock-holding modes already do; auto-pruning stale `.git/worktrees` dirs (GitHub issue #66); retrying a failed migration within a pass.

## Diagrams

Changes the order of operations at the start of a manager pass (read version, lock, act, record):

```mermaid
flowchart TD
  A[read: state-version.sh] -->|exit 0| Z[go on with mode]
  A -->|exit 1| B{upgrade.auto?}
  B -->|false or missing| C[today: required blocks, optional nags]
  B -->|true| D[act: acquire manager lock]
  D --> E[act: run next pending migration]
  E -->|ok| F[record: set stateVersion in REPO.md]
  F -->|more pending| E
  F -->|none left| G[record: commit state, push if pushState]
  G --> Z
  E -->|unattended no, exit 3, other nonzero| H[record: commit what applied, handoff for the rest]
  H -->|required left| X[blocked: state upgrade required]
  H -->|optional only| Z
```

## Acceptance criteria

- [ ] With `upgrade.auto` true, a pass at a state with only unattended migrations pending (required or optional) applies them in order under the manager lock, leaves `stateVersion` at the plugin's target, commits the state with a message naming the version reached, and continues with its pick in the same pass; no upgrade handoff is filed and the pass does not end `blocked: state upgrade required`.
- [ ] `stateVersion` is written after each migration, so a failure partway leaves it at the last one applied; a rerun resumes from the next.
- [ ] A migration with `unattended: no`, a `.sh` exiting 3 with `normal-shell:`, or any nonzero exit stops the auto-upgrade there: later migrations are not run, `stateVersion` stays at the last one applied, what was applied is committed, and the handoff names the remaining migration (and the printed command for exit 3). A `required` migration left ends the pass `blocked: state upgrade required`; with only `optional` left the pass goes on and lists the manual step under Needs you.
- [ ] With `upgrade.auto` false or missing, the pass behaves as before this change (required blocks, optional nags), and no migration runs in a manager pass.
- [ ] The auto-upgrade runs only after the lock is held; a pass that gets `HELD` runs no migration. `status` runs none.
- [ ] `cleanup:` lines printed by an auto-applied migration reach a handoff item or Needs you, and one log line per migration applied appears in the run log and pass summary.
- [ ] `/code-factory:upgrade` run by hand after an auto-upgrade reports the state current; its text no longer says a drive never runs migrations, and "Writing a migration" documents the `unattended:` header and what a missing header means.
- [ ] `templates/REPO.md` carries `upgrade.auto`; its `stateVersion` equals the highest number in `migrations/`; `migrations/007-upgrade-auto.md` is idempotent and keeps every value the owner set.
- [ ] No README, `docs/guide.md`, `commands/init.md`, or `commands/manage.md` text still says that a pending migration always needs the owner to run `/code-factory:upgrade` by hand.
- [ ] Pre-existing tests keep their assertions; `commands.lint`, `commands.unit`, and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: What value does migration 007 write for `upgrade.auto` in an existing repo? The issue says default true for new repos and that the migration adds the field, but unattended state writes by a drive are an owner-trust change, so existing repos may need false (opt in) instead of true.
- owner: What does a migration with no `unattended:` header mean? The existing migrations 001 to 006 have none. Treating missing as `yes` relies on `.sh` migrations stopping themselves with exit 3 and `.md` ones 002, 003, 004, 006 being plain config edits; the alternative is adding `unattended: yes` to those six files.
