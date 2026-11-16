# ENG-051: Apply pending unattended state migrations in a manager pass

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: standard
- **Risk**: high
- **Invariants**: State upgrades are never skipped (adds a REPO.md field and a migration header field); Rules agree across agents (manage.md, upgrade.md, init.md, README, docs/guide.md all state who runs upgrades, how a migration is run, and how the state is committed; manage.md and upgrade.md agree with `scripts/upgrade-plan.sh` on the header and guard rules); Plugin paths stay portable (new text in `commands/manage.md` and `commands/upgrade.md` names plugin files only as `${CLAUDE_PLUGIN_ROOT}/...`); Merging stays gated (the new script under `scripts/` makes no gh PR call, and the rules `scripts/allow.sh` gains allow no gh command)
- **Unverified assumptions**: none
- **LOC estimate**: 210 (prose in `commands/manage.md` and `commands/upgrade.md`, `templates/REPO.md` field, one `.md` migration, new `scripts/upgrade-plan.sh` of about 60 lines, a few `scripts/allow.sh` rule and header lines, doc and CHANGELOG lines; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #85; `$FACTORY_DIR/discovery/standalone-2026-11-15-4.md` item 3

## Context

When the plugin updates, a repo's state lags until the owner runs `/code-factory:upgrade` by hand. Today `commands/manage.md` ("Load state") makes a pass stop with `blocked: state upgrade required` when a `required` migration is pending, and nags "run `/code-factory:upgrade`" every pass when only `optional` ones are. `/code-factory:upgrade` also refuses to run under a live manager lock whose `repo` is this repo (step 1), so the owner must time it around a drive. The version check runs before the manager lock is taken, so the manager cannot upgrade where it checks today.

Locks and state are scoped differently: `scripts/lock.sh` keeps one lock per project (`acquire <PROJECT_DIR> <mode>`, JSON with `project` (the realpath of its PROJECT_DIR), `slug`, `repo` (from `scripts/code-repo.sh` on the PROJECT_DIR at acquire), `mode`, `phase`), while migrations rewrite repo-wide state in `$FACTORY_DIR` (`REPO.md`, the state dir layout) that every project of the repo reads. `lock.sh status` with no argument prints one JSON line per live lock across all projects (a lapsed lease is not printed). `lock.sh acquire` by a session that already holds the lock only updates its `mode`. A `drive-loop.sh` pass works under the loop's lock, so its acquire is a re-acquire.

The state dir is its own git clone (`$FACTORY_DIR`), not the code repo; the dotfile placeholders that make `git add -A` fail sit in the code repo, so `commands/upgrade.md` step 3's `git -C "$FACTORY_DIR" add -A` is the right staging for the state and also picks up files a migration creates.

The two decisions a headless manager makes before rewriting repo-wide state with nobody watching (which pending migrations may run unattended, and whether another project's manager on the same repo is live) are mechanical, and a misreading of prose loses writes or runs an owner-interactive migration under `claude -p`. They live in a script with acceptance tests, not in manage.md prose; manage.md runs the script and acts on its output.

Note on Type: this changes what a drive does to state, which the owner sees, so it reads as a Feature. The template forbids a Feature with Milestone `none`, so the ticket keeps Chore as given; the report flags it for the manager.

## Scope

1. (respec 2) `commands/manage.md`, "Load state" and "Manager lock": when `state-version.sh` exits 1 and `REPO.md` `upgrade.auto` is true, the auto-upgrade runs in these passes, in this order:
   - **Which passes**: every mode that takes the manager lock, acquired under its own mode name (`run`, `drive`, `babysit`, `milestone <id>`, `debug`, `retro`, `discover`) before the auto-upgrade, instead of later in the mode. `next` acquires under `next` before its pick; step 3's acquire under the chosen mode then only updates the mode. A `next` whose pick ends with no lock ("No active milestone") releases the `next` lock before it stops. `status` runs none and only reports. A pass with no `$PROJECT_DIR` (New project) runs none and keeps today's behavior, since it has no project lock to hold. A pass that gets `HELD` stops as today and runs no migration.
   - (respec 4) **Plan**: after the lock is held, the pass runs `bash ${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.sh "$FACTORY_DIR" "$PROJECT_DIR"` (Scope 8). Exit 4 (another project's manager on this repo holds a live lock) means no migration runs: the pass falls back to today's behavior below, and the handoff or Needs you item names the holder the script printed (project, mode, phase), as `commands/upgrade.md` step 1 does. (respec 5) Any other nonzero exit (the script's exit 2), or a permission denial of the call, also runs no migration and falls back, naming the script's error; (respec 7) a denied `upgrade-plan.sh` or `state-version.sh` names plain `allow.sh` as the command that adds the rule (Scope 9). manage.md does not restate the guard's comparison or the header rule; it points at the script.
   - (respec 4) **Run**: exactly the migrations the plan listed, in its order, each as `commands/upgrade.md` step 2 says (manage.md points at step 2; it does not restate how a `.sh` or `.md` migration is run or when `stateVersion` is written). A `stop` line in the plan stops the auto-upgrade before that migration.
   - **Commit**: the state is committed as `commands/upgrade.md` step 3 says (manage.md points at it; staging and message come from step 3, so the two files cannot disagree), pushed when `pushState` is true, and the pass goes on with its mode in the same pass. (respec 5) The version reached that the message names is read from `state-version.sh` (its `current` value) or `REPO.md` `stateVersion` after the run, never from the plan's output.
   - (respec 4) **Stop**: the auto-upgrade stops at the plan's `stop` migration (one whose header says `unattended: no`), or at run time at a `.sh` exiting 3 with a `normal-shell:` line, any other nonzero exit, or a denied call. A migration with no `unattended:` header is treated as safe (same as `unattended: yes`); migrations 001 to 006 keep no header and are not edited, because `.sh` migrations stop themselves with exit 3 when they need a normal shell. What was applied is committed per step 3, and `stateVersion` stays at the last migration applied.
   - (respec 5) **What is left**: after the run or a stop of any kind (a plan `stop` line, an exit 3, another nonzero exit, a denied call, a repo-guard skip, or a plan error), manage.md re-runs `state-version.sh` on `$FACTORY_DIR` and takes the remaining pending migrations and their `required|optional` kinds from that output. It does not derive kinds from the plan's lines (the `stop` line carries no kind, and nothing after it is printed) or from migration headers. Exit 0 from the re-run means nothing is left and the pass goes on.
   - **Fallback** (a stop, a repo-guard skip, a plan error, or `upgrade.auto` false or missing): today's behavior for what is pending, as the re-run reports it: `required` left means the handoff plus `blocked: state upgrade required`; only `optional` left means "run `/code-factory:upgrade`" under Needs you. The handoff names the remaining migration and, for exit 3, the printed `normal-shell:` command. With `upgrade.auto` false or missing, nothing changes from today.
   - (respec 3) **Release on a required stop**: a pass that holds the lock and ends `blocked: state upgrade required` (after a migration stop, a repo-guard skip, or an exit 3) runs `bash ${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh release $PROJECT_DIR` before it ends, because `commands/upgrade.md` step 1 refuses to run under a live manager lock on this repo and the handoff sends the owner there. A drive-loop pass runs the same release; `lock.sh` leaves the lock to the loop for it (`RELEASED (kept by the drive loop)`), so manage.md adds no separate drive-loop rule.
2. Every `cleanup:` line a migration prints during an auto-upgrade goes into a handoff item (Mode `drive`, Handoffs) or Needs you, not dropped. One log line per migration applied goes in the run log and the pass summary.
3. (respec 2) `commands/upgrade.md`: the header sentence "A drive pass never runs it" changes to say when a manager pass does. Step 1's live-lock refusal stays. Step 2 stays the single description of how a migration is run, and step 3 the single description of how the state is committed after an upgrade (its `git -C "$FACTORY_DIR" add -A` stays); manage.md points at both. "Writing a migration" documents the `unattended: yes|no` header, within the first five lines next to `required:`, which says whether the migration can run with no owner present (no question to the owner, no need for a normal shell beyond its own `normal-shell:` exit 3). The section states that a missing header means safe to run unattended and that a shell step needing a normal shell stops itself with exit 3. `/code-factory:upgrade` run by hand after an auto-upgrade finds nothing pending.
4. `templates/REPO.md`: new `upgrade:` block with `auto: true`, with a comment line stating what it gates. `stateVersion` in the template goes to the next migration number. New migration `migrations/007-upgrade-auto.md` (`required: no`, `unattended: yes`) adds the block to an existing `REPO.md` when missing, with `auto: true` for existing repos too (so a drive upgrades state unattended right away), and changes no value the owner set, including an `upgrade.auto` already present.
5. (respec 2) Docs: grep `README.md`, `docs/guide.md`, `commands/init.md`, and `commands/manage.md` for `/code-factory:upgrade` and "upgrade" and check each mention against the new behavior. A mention that says or implies a pending migration always needs the owner to run `/code-factory:upgrade` by hand, or that a drive never upgrades, is fixed (wording is the implementer's). A mention of a step the owner still runs by hand stays: an interactive `init`, `upgrade.auto` false, a repo-guard skip, an exit-3 `normal-shell:` command, a migration with `unattended: no`, and the legacy-worktree handoff at `stateVersion` 5. Mentions found at the base, as examples: `README.md` (the line telling the owner to run `/code-factory:upgrade` after a plugin update), `docs/guide.md` (the upgrade section, the `/code-factory:upgrade` node in its diagram, the "required upgrade" edge to handoffs, and the two conversion notes), `commands/init.md` (the two places that send the owner to `/code-factory:upgrade`), `commands/manage.md` (Load state, Commits' read-only state dir note, the Legacy handoff paragraph, and the Handoffs list under Mode: `drive` including "a required upgrade found while loading state"). `references/common.md` exit 5 pointer to `/code-factory:upgrade` stays.
6. `CHANGELOG.md` `## Unreleased` entry, naming the new script.
7. (respec 4) Tests: the repo has no harness for manager prompts. Existing acceptance tests that check migration or upgrade text (for example `tests/acceptance/test_task_clones_migration.py`, whose `test_template_version_is_the_highest_migration_and_state_version_agrees` already checks the template version against the highest migration, and `tests/acceptance/test_checkout.py` asserting `/code-factory:upgrade` in stderr) keep their assertions. One acceptance case for migration 007: `state-version.sh` on a state whose `stateVersion` is one below 007's number lists the 007 file as `optional`, and 007's first five lines carry `required: no` and `unattended: yes`; it does not repeat the template-version check. New `tests/acceptance/test_upgrade_plan.py` on `tests/acceptance/fixture.py` (the `REPO.md` `acceptanceHarness` shape, `tests/acceptance/test_lock.py` as the exemplar for lock setup under the fixture's `XDG_STATE_HOME`) covers the cases in the criteria. `state-version.sh` finds migrations relative to its own directory; how the test controls which migrations are pending is the implementer's choice.
8. (respec 4) New `scripts/upgrade-plan.sh <FACTORY_DIR> <PROJECT_DIR>`, with a header comment giving usage, output, and exit codes like its sibling scripts. It holds the auto-upgrade's two mechanical decisions:
   - **Pending list**: from `scripts/state-version.sh` on `<FACTORY_DIR>` (called, not re-implemented, so the two agree on version, order, and `required|optional`); its output format is unchanged.
   - **Repo guard**, checked before any migration is listed: from `scripts/lock.sh status` (no argument), any live lock whose `repo` equals this project's repo (resolved as `lock.sh acquire` resolves it) and whose `project` differs from this project's realpath trips it. Then the script exits 4, prints each such holder's project, mode, and phase, and lists no migration. The caller's own lock, a lock on another repo, and a lapsed lease do not trip it.
   - **Unattended rule**: with the guard clear, it exits 0 (`state-version.sh` exiting 1, state behind, is the normal case, not an error) and prints the pending migrations in order, one line each in `state-version.sh`'s `<file> required|optional` form, up to the first whose first five lines contain `unattended: no` (the same five-line rule `state-version.sh` applies to `required: yes`). That one is printed as a final `stop <file>` line and nothing after it is printed. A missing `unattended:` line counts as `yes`. Nothing pending prints nothing and exits 0.
   - (respec 5) **Output**: stdout holds only the migration lines and the `stop` line. The `current <n> target <m>` line from `state-version.sh` is not printed; the caller learns the version from `state-version.sh` or `REPO.md` (Scope 1, Commit and What is left).
   - (respec 5) **Exit codes**: 0 plan (including nothing pending), 4 guard tripped, 2 error: wrong argument count, a missing `REPO.md` (`state-version.sh` exit 2), or a `lock.sh status` that fails. A failing `lock.sh status` is an error with a message on stderr, never read as a clear guard, and lists no migration. The header comment names these codes.

9. (respec 6) `scripts/allow.sh`: a `claude -p` drive pass runs only Bash calls its permission rules allow (`commands/upgrade.md`'s Permissions check states a drive pass is denied a call with no rule), and the base rule group lists neither `state-version.sh` nor the new script. The base group adds a rule for each plugin script the auto-upgrade runs: `scripts/upgrade-plan.sh`, `scripts/state-version.sh` (manage.md runs it in Load state and again after the run). No rule covers `.sh` files under `migrations/`: a `.sh` migration the pass is denied stops the auto-upgrade and falls back per Scope 1; (respec 7) the message names the migration file and sends the owner to `/code-factory:upgrade` in a normal shell, since no allow command cures it. The header's "Always allowed" list names them. `commands/init.md` Permissions' description of the base group is checked against the new rules and fixed if it becomes untrue. A repo that has not re-run `allow.sh` is denied these calls; Scope 1 treats a denial as a stop that falls back; (respec 7) a denied script call names plain `allow.sh`, a denied migration names the migration and `/code-factory:upgrade`.

**Out of scope:** changing `scripts/state-version.sh` output format; changing `scripts/lock.sh`, `scripts/migrate-state.sh`, or migration 005; any `scripts/allow.sh` change beyond Scope 9's two base rules; an allow rule for `.sh` files under `migrations/`; adding a check for the new rules to `commands/upgrade.md`'s Permissions check; changing how `commands/upgrade.md` step 1 checks for a live lock; auto-running migrations in `status`, `init`, a New project pass, or interactive sessions beyond what the lock-holding modes already do; auto-pruning stale `.git/worktrees` dirs (GitHub issue #66); retrying a failed migration within a pass.

## Diagrams

Changes the order of operations at the start of a manager pass (read version, lock, act, record):

```mermaid
flowchart TD
  A[read: state-version.sh] -->|exit 0| Z[go on with mode]
  A -->|exit 1| B{upgrade.auto true, PROJECT_DIR exists, mode not status?}
  B -->|no| C[today: required blocks, optional nags]
  B -->|yes| D[act: acquire manager lock under mode name, next under next]
  D -->|HELD| Y[stop: blocked: manager lock held]
  D -->|ACQUIRED| P[read: upgrade-plan.sh]
  P -->|exit 4: same-repo lock of another project| R[read: re-run state-version.sh for what is left]
  P -->|exit 2 or denied| R
  P -->|exit 0: runnable list, maybe stop line| E[act: run next listed migration per upgrade.md step 2]
  E -->|ok| F[record: set stateVersion in REPO.md]
  F -->|more listed| E
  F -->|list done, no stop line| G[record: commit per upgrade.md step 3, push if pushState]
  G --> Z
  F -->|list done, stop line| H[record: commit what applied per step 3]
  E -->|exit 3, other nonzero, denied| H
  H --> R
  R -->|exit 0: nothing left| Z
  R -->|exit 1| C2[fallback: handoff names other holder or stop point]
  C2 -->|required left| L[act: lock.sh release, loop keeps it in a drive-loop pass]
  L --> X[blocked: state upgrade required]
  C2 -->|optional only| Z
```

## Acceptance criteria

- [ ] With `upgrade.auto` true, a pass at a state with only unattended migrations pending (required or optional) applies them in order under the manager lock, leaves `stateVersion` at the plugin's target, commits the state with a message naming the version reached, and continues with its pick in the same pass; (respec 5) the version the message names comes from `state-version.sh` or `REPO.md` after the run; no upgrade handoff is filed and the pass does not end `blocked: state upgrade required`.
- [ ] `stateVersion` is written after each migration, so a failure partway leaves it at the last one applied; a rerun resumes from the next.
- [ ] (respec 5) A migration the plan marks `stop`, a `.sh` exiting 3 with `normal-shell:`, any other nonzero exit, or a denied call stops the auto-upgrade there: later migrations are not run, `stateVersion` stays at the last one applied, what was applied is committed, and the handoff names the remaining migration (and the printed command for exit 3). After any stop, a repo-guard skip, or a plan error, manage.md re-runs `state-version.sh` and decides from its kinds alone: a `required` migration left ends the pass `blocked: state upgrade required`; with only `optional` left the pass goes on and lists the manual step under Needs you. This holds when the stop migration is optional and a required one is pending behind it, and when the stop is a runtime exit with no plan line.
- [ ] A pending migration with no `unattended:` header is run by the auto-upgrade; migrations 001 to 006 are unchanged.
- [ ] With `upgrade.auto` false or missing, the pass behaves as before this change (required blocks, optional nags), and no migration runs in a manager pass.
- [ ] (respec 2) The auto-upgrade runs only after the lock is held, under the pass's own mode name (`next` under `next`); a pass that gets `HELD` runs no migration. `status` and a New project pass run none and behave as today. A `next` that ends at "No active milestone" after an auto-upgrade releases its lock before stopping.
- [ ] (respec 4) `commands/manage.md` decides which migrations run and whether the repo guard trips only by running `scripts/upgrade-plan.sh` and acting on its exit code and lines: it runs exactly the listed files, stops before a `stop` line's file, and on exit 4 runs no migration, falls back to today's required-blocks / optional-nags behavior, and names the holder's project, mode, and phase in the handoff or Needs you item. A reviewer finds no second statement of the five-line header rule or the guard's comparison in manage.md.
- [ ] (respec 3) A pass outside a drive loop that holds the manager lock and ends `blocked: state upgrade required` (after a migration stop, an exit 3, or a repo-guard skip) releases its lock first: right after it ends, `lock.sh status` shows no lock for this project, and `/code-factory:upgrade` step 1 does not refuse on this project's lock. In a drive-loop pass the release leaves the lock to the loop.
- [ ] (respec 2) `commands/manage.md` states how a migration is run and how the upgraded state is staged and committed only by pointing at `commands/upgrade.md` steps 2 and 3; a reviewer reading both files finds one staging rule, and it stages files a migration creates.
- [ ] `cleanup:` lines printed by an auto-applied migration reach a handoff item or Needs you, and one log line per migration applied appears in the run log and pass summary.
- [ ] `/code-factory:upgrade` run by hand after an auto-upgrade reports the state current; its text no longer says a drive never runs migrations, and "Writing a migration" documents the `unattended:` header and what a missing header means.
- [ ] After migration 007 an existing repo's `REPO.md` has `upgrade.auto: true`; an existing `upgrade.auto` value, true or false, is left as the owner set it. `templates/REPO.md` carries `upgrade.auto: true`; its `stateVersion` equals the highest number in `migrations/`. (respec 2) Because 007 is followed by hand and has no test, review checks its text: it adds the block only when missing, says to skip any part already done, and never rewrites a present `upgrade.auto`.
- [ ] (respec 2) A new acceptance case fails at the base and passes after the change: `state-version.sh` on a state one version below 007 lists the 007 migration as `optional`, and 007's first five lines carry `required: no` and `unattended: yes`.
- [ ] (respec 4) `tests/acceptance/test_upgrade_plan.py`, stop rule: with three pending migrations, the first with no `unattended:` line, the second `unattended: no`, the third `unattended: yes`, the script exits 0, lists the first, prints `stop` naming the second, and does not list the third. A test fails if the script lists a migration past an `unattended: no` one, or treats a missing header as unsafe.
- [ ] (respec 4) `tests/acceptance/test_upgrade_plan.py`, five-line rule: a pending migration whose `unattended: no` sits only after its first five lines is listed as runnable. A test fails if the script reads the header beyond the first five lines, the window `state-version.sh` uses for `required:`.
- [ ] (respec 4) `tests/acceptance/test_upgrade_plan.py`, guard trips: a live lock held by another owner for another project whose `repo` equals this project's repo makes the script exit 4, print that holder's project, mode, and phase, and list no migration. A test fails if the guard misses a same-repo manager of another project.
- [ ] (respec 4) `tests/acceptance/test_upgrade_plan.py`, guard ignores the rest: live locks for this same project and for a project on another repo, plus a lapsed-lease lock of another project on the same repo, leave the script at exit 0 with its runnable list. A test fails if the guard counts the caller's own lock, a lock on another repo, or a lapsed lease.
- [ ] (respec 5) `tests/acceptance/test_upgrade_plan.py`, output and exit codes: with migrations pending and the guard clear, stdout holds only migration lines (and a `stop` line when one applies), with no `current`/`target` line, and the exit is 0 although `state-version.sh` exits 1; a wrong argument count and a state with no `REPO.md` each exit 2 with a message and list no migration; a failing `lock.sh status` exits 2 and lists no migration. A test fails if the script passes the `current`/`target` line through, treats `state-version.sh` exit 1 as an error, or reads a failed `lock.sh status` as a clear guard.
- [ ] (respec 6, respec 7) Plain `scripts/allow.sh` (no flags) adds rules for `scripts/upgrade-plan.sh`, `scripts/state-version.sh` (and no rule for `.sh` files under `migrations/`), and its header's "Always allowed" list names them; an acceptance case on the `tests/acceptance/test_checks_evidence.py` allow-rule pattern fails at the base. The new rules allow no gh command.
- [ ] (respec 4) `scripts/upgrade-plan.sh` passes `bash -n` and `shellcheck -S warning` (`commands.lint`), and its pending list and kinds come from `state-version.sh`, whose output is unchanged (its existing tests keep their assertions).
- [ ] (respec 2) No README, `docs/guide.md`, `commands/init.md`, or `commands/manage.md` text still says that a pending migration always needs the owner to run `/code-factory:upgrade` by hand or that a drive never upgrades; each remaining `/code-factory:upgrade` mention in those files names a case the owner still runs by hand (Scope 5's list).
- [ ] Pre-existing tests keep their assertions; `commands.lint`, `commands.unit`, and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: the value migration 007 writes for existing repos, and the meaning of a missing `unattended:` header.
- Changed: 007 writes `upgrade.auto: true` for existing repos too; missing header means safe, 001-006 untouched, shell steps self-stop with exit 3; both questions removed.
- Stands: all other scope and criteria.

## Re-spec 2 - 2026-11-16

- Underspecified: lock mode for `next` and New project, the cross-project repo guard (locks are per project, migrations are repo-wide), the staging rule (ticket said `-u`, upgrade.md step 3 says `-A`), a test that duplicated an existing one and pinned version 6, the doc-spot consistency rule, and the `Plugin paths stay portable` invariant.
- Changed: Scope 1 split into which passes / repo guard / run / commit / stop / fallback, manage.md points at upgrade.md steps 2 and 3; Scope 5 is a rule with base examples; Scope 7 and criteria name the 007 test and the review check for 007's idempotency; diagram adds HELD and the repo guard.
- Stands: no branch work exists; owner decisions from Re-spec 1 (007 writes `auto: true`, missing header means safe) are unchanged.

## Re-spec 3 - 2026-11-16

- Underspecified: the lock on the new `blocked: state upgrade required` stop, which now comes after the lock is taken, while `commands/upgrade.md` step 1 refuses under a live lock on this repo.
- Changed: Scope 1 adds a release-before-stop rule (drive-loop pass leaves it to the loop via `lock.sh`), a lock-status criterion, and the diagram's release edge before the blocked stop.
- Stands: no branch work exists; all other scope and criteria, and owner decisions, are unchanged.

## Re-spec 4 - 2026-11-16

- Underspecified: the unattended stop rule and the same-repo foreign-lock guard were prose-only in manage.md on a `high` path, with no test to catch a misreading (tech-lead untested hotspot).
- Changed: new `scripts/upgrade-plan.sh` (Scope 8) holds both decisions; manage.md's Plan/Run/Stop steps run it and act on its output; `tests/acceptance/test_upgrade_plan.py` covers the stop rule, the five-line header rule, the guard tripping, and the guard ignoring own, other-repo, and lapsed locks; diagram routes through the plan.
- Stands: branch be09722 (rebased on main) except manage.md Auto-upgrade steps 2-3, which become calls to the script; upgrade.md, docs, template, migration 007, its test, and all owner decisions stand; CHANGELOG gains the script.

## Re-spec 5 - 2026-11-16

- Underspecified: how manage.md learns which kinds are left after a stop (the `stop` line has no kind, runtime stops have no plan line), the plan's output lines and version source, its exit codes, and the permission rule a `claude -p` pass needs to run the new script, `state-version.sh`, and `.sh` migrations.
- Changed: Scope 1 re-runs `state-version.sh` after any run or stop and takes the commit's version from it or `REPO.md`; Scope 8 prints only migration and `stop` lines and exits 0 / 2 / 4, with a failing `lock.sh status` an error; new Scope 9 adds the base `allow.sh` rules; criteria and diagram follow.
- Stands: branch be09722 (no `upgrade-plan.sh` or its test yet) for upgrade.md, docs, template, migration 007 and its test; manage.md's Auto-upgrade steps change to Re-spec 4's script calls plus this re-run; the script, its test, and the `allow.sh` rules are new; all owner decisions stand.

## Re-spec 6 - 2026-11-16

- Underspecified: whether the base allow rules cover `.sh` migrations; owner answered Q61 (B): only the two read-only scripts.
- Changed: Scope 9, its criterion, and Out of scope drop the `migrations/` rule and its test; a denied `.sh` migration stops, falls back, and names the allow command.
- Stands: everything else, including branch be09722 and all owner decisions.

## Re-spec 7 - 2026-11-16

- Underspecified: which command a denial names; allow.sh cures a denied script call but not a denied `.sh` migration. A criterion also kept a migrations-rule test clause dropped in Re-spec 6.
- Changed: Scope 1 and Scope 9 say a denied `upgrade-plan.sh` or `state-version.sh` names plain `allow.sh`, a denied `.sh` migration names the file and `/code-factory:upgrade` in a normal shell; the allow-rules criterion drops the "asserts none is added" clause.
- Stands: everything else, including branch be09722 and all owner decisions.
