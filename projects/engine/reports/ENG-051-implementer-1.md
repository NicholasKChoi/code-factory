# ENG-051 implementer report 1

- Ticket: ENG-051 (apply pending unattended state migrations in a manager pass)
- Branch: eng-051-auto-upgrade-state-in-manager-pass
- Tip: 1034472
- Base: origin/main (b1028c1)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-051-auto-upgrade-state-in-manager-pass
- Status: needs_review

## Files touched

- `commands/manage.md`: Load state gets the Auto-upgrade steps (lock under own mode name, `next` under `next`; repo guard via `lock.sh status`; run per upgrade.md step 2; stop rules; commit per step 3; log and cleanup routing) and the Fallback (old behavior, release before `blocked: state upgrade required`). Manager lock says the lock is taken at Load state when an auto-upgrade runs. `next` "No active milestone" releases the `next` lock; step 3 notes the acquire only updates the mode. Handoffs list and the Commits read-only note are reworded.
- `commands/upgrade.md`: header now says when a manager pass runs steps 2 and 3 itself and when the command is still left to the owner. Writing a migration documents `unattended: yes|no`, and says a missing header means safe and a shell step that needs a normal shell stops itself with exit 3. Steps 1 to 3 are unchanged; `add -A` stays.
- `templates/REPO.md`: `stateVersion: 7`; new `upgrade:` / `auto: true` block after `worktreeRoot`, with a comment line saying what it gates.
- `migrations/007-upgrade-auto.md`: new; `required: no`, `unattended: yes`. Adds the block when missing, says to skip any part already done, and leaves an existing `upgrade` block and `auto` value alone.
- `README.md`, `docs/guide.md`: upgrade mentions rewritten (guide: the upgrade paragraph, the diagram edge, the headless/terminal table, the task-worktree conversion note).
- `CHANGELOG.md`: Unreleased entry.
- `tests/acceptance/test_upgrade_auto_migration.py`: new acceptance case from Scope 7.

## Tests

- New `tests/acceptance/test_upgrade_auto_migration.py` (2 tests, pass). They check that `state-version.sh` on the template REPO.md set to one version below 007's number exits 1 and lists the 007 file as `optional`, and that 007's first five lines contain `required: no` and `unattended: yes`. The "one below" version is computed from 007's file number, not pinned. The template-version check is not repeated.
- Base check: with 007 absent (as at base), both tests fail on `AssertionError: 0 != 1 : []` (setUp asserts exactly one 007 file).
- Full suites: `commands.unit` 71 tests OK (18 skipped, discord.py missing). `commands.acceptance` 296 tests OK, which includes the pre-existing `test_template_version_is_the_highest_migration_and_state_version_agrees` with template 7 and max migration 7.
- The implementer instructions say to author no acceptance-harness tests, but ticket Scope 7 explicitly asks for this case, so I followed the ticket.

## Pre-existing tests edited

None.

## Mutation checks

- `migrations/007-upgrade-auto.md:1` set to `required: yes`. `test_listed_as_optional_one_version_below` failed on `AssertionError: '<path>/007-upgrade-auto.md optional' not found in [..., '<path>/007-upgrade-auto.md required']`. Undone.
- `migrations/007-upgrade-auto.md:2` set to `unattended: no`, with line 1 restored. `test_headers_in_first_five_lines` failed on `AssertionError: 'unattended: yes' not found in [...]`. Undone, and the committed file shows `required: no` / `unattended: yes`.

## Codegen, build, lint

- codegen and build are not set in REPO.md.
- lint passed: `bash -n`, `py_compile` (new test included), and shellcheck, which is installed at /usr/bin/shellcheck.

## Doc claims

- upgrade.md header: "a manager pass that holds its project's lock runs steps 2 and 3 itself for the migrations that can run unattended (manage.md Load state)". Source: manage.md Load state Auto-upgrade steps 1, 3, 4.
- upgrade.md header: left to the owner "when `upgrade.auto` is false or missing, when another project's manager on this repo holds its lock, and from the first migration that stops the auto-upgrade". Source: manage.md Fallback and Auto-upgrade steps 2 and 3.
- upgrade.md Writing a migration: "a missing `unattended:` line means safe to run unattended, so a `.sh` step that needs a normal shell stops itself with exit 3 and a `normal-shell:` line". Source: migrations/001-state-clone.sh header (exit 3 with `normal-shell:`) and test_task_clones_migration `test_migration_passes_convert_exit_code_and_output_through` (005 exit 3).
- manage.md Commits: "in a sandbox, its conversion runs once from a normal shell". Source: migrations/001-state-clone.sh lines 6-7.
- guide.md: "migration 007 adds it to older state". Source: migrations/007-upgrade-auto.md.
- guide.md: "Task worktrees from older versions are converted by a state upgrade (`/code-factory:upgrade`, or a manager pass's auto-upgrade); when the sandbox blocks the conversion, it prints a command to run once from a normal shell". Source: migrations/005-task-clones.sh exit 3 path (tested in test_task_clones_migration).
- README / guide: "the next manager pass on an existing project (any mode but `status`)" with `upgrade.auto: true`. Source: manage.md Load state (New project and status excluded).
- Template comment: "true: a manager pass applies pending migrations that can run unattended (manage.md Load state); false: the owner runs /code-factory:upgrade". Source: manage.md Load state.

## Invariant check

- State upgrades are never skipped: upheld. The new `upgrade.auto` field ships with migration 007 and the template moves to `stateVersion` 7. The acceptance test confirms template = highest migration.
- Rules agree across agents: manage.md defers to upgrade.md steps 2 and 3 for how a migration runs and how state is staged and committed, so there is one staging rule (`add -A`, which also picks up files a migration creates). README, guide, init.md, and the Handoffs list agree on who runs upgrades. init.md's two mentions are interactive-init cases and stay unchanged. common.md exit 5 stays. No reader in agents/, pipelines/, or scripts/ handles `blocked: state upgrade required` or the header (grepped).
- Plugin paths stay portable: the new manage.md text names `${CLAUDE_PLUGIN_ROOT}/commands/upgrade.md`, and the 007 migration names `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`.

## Unverified assumptions added

None.

## For the manager

- Existing repos have no `upgrade.auto` until 007 is applied. 007 is `optional`, and with `upgrade.auto` missing the pass only nags, so each existing repo needs one manual `/code-factory:upgrade` (or a hand edit) before auto-upgrade takes effect. This follows the ticket ("upgrade.auto false or missing: nothing changes"). The README and guide say so ("while `upgrade.auto` is false or not yet in `REPO.md`"). The owner may want to know.
- Type: the ticket flags that this reads as a Feature but stays a Chore because Milestone is `none`.

## Out-of-scope findings

- `tests/acceptance/test_task_clones_migration.py:test_changelog_unreleased_has_an_entry_for_migration_005` passes whenever any "005" appears in Unreleased, so it is weak. Not changed.
