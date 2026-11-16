# ENG-051 review 1

- Ticket: ENG-051 (Chore, risk high), branch `eng-051-auto-upgrade-state-in-manager-pass`, tip 1034472337fe5f8bc080be0c540fdce905e4fde6
- Base: origin/main (b1028c1). Full review (first review, not delta).
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None blocking. See note 1 on the ticket Type.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Unattended migrations applied in order under the lock, stateVersion at target, commit names version, pass continues, no handoff, no block | pass | manage.md:30-46 (steps 1, 3, 4, 5). Step 3 defers to upgrade.md step 2. The commit is upgrade.md step 3's `upgrade state to v<n>`. Step 5 goes on in the same pass. The fallback is only reached when something stays pending. |
| 2 | stateVersion written after each migration; rerun resumes | pass | upgrade.md step 2 ("After each one succeeds, set `stateVersion`"), which manage.md step 3 follows "exactly". |
| 3 | `unattended: no` / exit 3 / nonzero stops; later not run; applied committed; handoff names the remaining migration and the exit-3 command; required blocks, optional goes on under Needs you | pass | manage.md:38-41 (stops), :42 (commit when at least one applied), :48-55 (fallback, "names the migration it stopped at and, for an exit 3, the printed `normal-shell:` command"). |
| 4 | No `unattended:` header is run; 001-006 unchanged | pass | manage.md:40 "no `unattended:` line counts as `yes`". The diff does not touch migrations/001-006. |
| 5 | `upgrade.auto` false or missing: behaves as before | pass | manage.md:26-28 gates the auto-upgrade on `upgrade.auto` true. The fallback text for that case matches the base paragraph word for word, except the added release sentence, which is conditioned on holding the lock (that pass holds none at Load state). |
| 6 | Lock taken first under the mode's own name (`next` under `next`); HELD runs none; status/New project none; `next` "No active milestone" releases | pass | manage.md:32-34, :26-28 (`status` only reports; `$PROJECT_DIR` must exist), :684-685, :696-697. |
| 7 | Repo guard: another project's live lock on the same repo means no migration, fallback, holder named | pass | manage.md:35-37. lock.sh status prints JSON with `repo`/`project`/`mode`/`phase` (scripts/lock.sh header). |
| 8 | A required stop releases the lock first; drive-loop pass leaves it to the loop | pass | manage.md:51-53. Matches lock.sh's `CODE_FACTORY_DRIVE_PASS` release behavior (lock.sh:22-23). |
| 9 | manage.md states run/stage/commit only by pointing at upgrade.md steps 2 and 3; one staging rule that stages created files | pass | manage.md:38, :42 point at the steps. No staging command is restated. upgrade.md step 3 keeps `add -A`. |
| 10 | `cleanup:` lines reach handoff/Needs you; one log line per migration in run log and summary | pass | manage.md:43-46. See note 2 on the zero-applied case. |
| 11 | `/code-factory:upgrade` after auto-upgrade reports current; text no longer says a drive never runs it; Writing a migration documents `unattended:` and the missing header | pass | upgrade.md:10-15, :73-78. Step 1's exit 0 path is unchanged. |
| 12 | 007 gives `upgrade.auto: true` and leaves an existing value; template carries it; template stateVersion = highest migration; 007 text adds only when missing, says skip done parts, never rewrites `auto` | pass | migrations/007-upgrade-auto.md:4-16 ("if missing", "Skip any part already done", "leave it and its `auto` value as they are, `true` or `false`; add only an `auto: true` line when the block lacks `auto`"). templates/REPO.md:9,12-14. The existing `test_template_version_is_the_highest_migration_and_state_version_agrees` covers the version. |
| 13 | New acceptance case fails at base, passes after | pass | tests/acceptance/test_upgrade_auto_migration.py. Implementer records the base failure (no 007 file) and two mutation checks (`required: yes` and `unattended: no` each fail the matching test). I read the test: the version "one below" comes from 007's number, the assertion is on `state-version.sh`'s real output line, and it does not repeat the template check. |
| 14 | No README/guide/init/manage text says a pending migration always needs a manual upgrade or that a drive never upgrades; remaining mentions name a manual case | pass | README.md:76-79. guide.md:57-63, :110, :123, :146-148. guide.md:136 (state-dir worktree conversion: migration 001, exit 3 in a sandbox, a manual case). init.md:24, :29 (interactive init). manage.md:50-55 (fallback), :301 (sandbox conversion), :549-554 (legacy handoff), :799. |
| 15 | Pre-existing tests keep assertions; lint, unit, acceptance pass | pass (acceptance by record) | The diff edits no pre-existing test. I ran lint (OK, shellcheck present) and unit (71 tests OK, 18 skipped). I did not run acceptance (review rule); the implementer records 296 OK. |
| 16 | No INVARIANTS.md regressions | pass | See below. |

## Invariants touched

- **State upgrades are never skipped**: holds. The new `upgrade.auto` field ships with migration 007, and `templates/REPO.md` `stateVersion` goes to 7 (= the highest migration). The `unattended:` header describes a plugin migration file, not a state format, so it needs no migration.
- **Rules agree across agents**: holds. I grepped agents/, commands/, pipelines/, references/, scripts/, bot/, and hooks/ for `upgrade`, `stateVersion`, `state upgrade`, and `auto:`. No other reader handles `blocked: state upgrade required` or the header. No script parses an `auto:` key, so the second nested `auto:` (next to `triage.auto`) breaks no parser. manage.md's Manager lock, `next` step 3, the Handoffs list, and upgrade.md's header agree on lock timing, release, and who runs upgrades. The commit body is consistent with the CHANGELOG.
- **Merging stays gated**: unaffected. No gh pr calls are added.
- **Plugin paths stay portable**: holds. The new text uses `${CLAUDE_PLUGIN_ROOT}/commands/upgrade.md` and `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`; the other references are bare doc names (`upgrade.md` step 3), as elsewhere in manage.md.
- **No owner answer is lost**: the diff does not touch bot/.

## Spec checklist

- Key surfaces: the `REPO.md` frontmatter gains `upgrade.auto`, and `stateVersion` is bumped. The verdict word `blocked: state upgrade required` is unchanged.
- Scope: nothing out of scope is changed. state-version.sh, lock.sh, migrate-state.sh, and 005 are untouched. No auto-run in status, init, or New project.
- No invented constants: the open questions were resolved by the owner in Re-spec 1.
- Naming: `upgrade.auto` and `unattended:` state intent.
- REPO.md Review checklist, Every diff: readers grepped (above); migration and bump present; `${CLAUDE_PLUGIN_ROOT}` used; CHANGELOG Unreleased entry present.
- Engine prompts: I traced each new step to the manager. `$L status` and `$L release` come from lock.sh. The steps read REPO.md (`upgrade.auto`, `pushState`), the migration headers, and upgrade.md steps 2 and 3, all present in the state clone or plugin. The upgrade asks no question, so it works headless (the 007 `.md` asks nothing).
- Scripts: no script changes.

## Bot reconciliation

No `reviewBot` block in REPO.md; section skipped.

## Lint

`commands.lint` passed (bash -n, py_compile including the new test, shellcheck -S warning). No findings.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Conventions

- The new test follows the sibling `tests/acceptance/test_task_clones_migration.py:633-660` (`MigrationFiles`: header in the first five lines, `state-version.sh` on a temp REPO.md made from the template with `stateVersion` rewritten). The new test also passes `timeout=TIMEOUT` from fixture.
- Migration 007 follows the exemplar `migrations/003-discovery.md` and the sibling 002: header, "if missing, right after ... (its comment lines included), copied from `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`", a yaml block, and a skip/keep rule.
- The CHANGELOG entry style matches the neighboring entries.

## Non-blocking notes

1. **Type**: the change alters what a manager pass does to state, which the owner sees. The review rule for a Chore treats that as not a Chore. The ticket's Context decides this explicitly: the template forbids a Feature with Milestone `none`, and spec-gate passed the ticket four times knowing it. So I treat the type as decided at spec level, not as a gap. acceptance-test does not run on a Chore, so the new acceptance case was checked here by reading it, and CI runs it.
2. manage.md:42-46, step 4: the sentence on `cleanup:` lines follows "When at least one migration applied, commit ...". Migration 005 can print a `cleanup:` line and then exit 3 (migrations/005-task-clones.sh:36-42). When 005 is the first pending migration, nothing has applied. Grammatically the cleanup sentence stands alone, but a reader could skip the whole step. Optional clarification: move "every `cleanup:` line a migration printed, including one that then stopped, goes under Needs you ..." into step 3 or the fallback.
3. docs/guide.md:123: the "Needs a terminal" cell lists "upgrade when a migration cannot run unattended or `upgrade.auto` is false". It omits "missing" and the repo-guard case, which the guide's paragraph at :57-63 does state. It is a summary, not a contradiction.
4. Existing repos have no `upgrade.auto` until 007 applies, and a missing value means no auto-upgrade. So each existing repo needs one manual `/code-factory:upgrade` (or a hand edit) before auto-upgrade takes effect. This follows the ticket ("false or missing: nothing changes"), and README.md:79 says it ("not yet in `REPO.md`"). Scope 4's "so a drive upgrades state unattended right away" holds only after that first manual run. The implementer flagged this too; the owner may want to know.
5. The repo guard runs once before the migrations. Another project's manager on the same repo could take its lock mid-upgrade. That manager's own repo guard then sees this lock and falls back, so no state write is lost. upgrade.md step 1 has the same check-then-act window.

## Coverage

Files reviewed: CHANGELOG.md, README.md, commands/manage.md (Load state, Manager lock, Run log, Final summary, Commits, Legacy handoff, Mode next, Mode drive Handoffs, drive-loop paragraph, mode sections), commands/upgrade.md (whole), docs/guide.md (:50-150), migrations/007-upgrade-auto.md, templates/REPO.md, tests/acceptance/test_upgrade_auto_migration.py. Also read for context: scripts/state-version.sh, scripts/lock.sh header, migrations/001, 002-006 headers, 005 body, commands/init.md:15-40, pipelines/discovery.md mode section, and test_task_clones_migration.py MigrationFiles. I did not run acceptance tests (review rule). LSP not used (prose diff).
