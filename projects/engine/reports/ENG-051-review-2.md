# ENG-051 review 2

- Ticket: ENG-051 (Chore, risk high), branch `eng-051-auto-upgrade-state-in-manager-pass`, tip 7056786
- Base: origin/main ba7f9db (merge-base confirmed). Full review of `origin/main...HEAD` (3 commits, 11 files).
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None. On the implementer's added rule, see the next section.

## Implementer's added rule (manage.md step 5: a denied re-run of state-version.sh counts as a `required` migration left)

Accepted. The ticket says a denial falls back (Scope 1) but never says which kind a denied re-run
counts as, so some default had to be picked. This one fails closed: the pass ends `blocked: state
upgrade required`, releases its lock, and its item names plain `allow.sh`, which is the cure Re-spec 7
gives for a denied `state-version.sh`. It invents no constant, contradicts no ticket clause (kinds
still never come from the plan's lines or from headers), and matches the LESSONS.md fail-closed rule.
The Fallback says it decides "for what `state-version.sh` last reported pending". Step 5's sentence is
the specific override for the one case where no re-run report exists, so a reader is not left to use
the stale pre-run output. In practice the denial is rare: the re-run uses the same allow rule as the
Load state call that ran before it.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Only unattended migrations pending: applied in order under the lock, stateVersion at target, commit names the version read after the run, pass continues, no handoff, no block | pass | manage.md:32-56 steps 1, 3, 4, 5. Step 4 takes the version from `state-version.sh` `current` or `REPO.md` `stateVersion`, "never one taken from the plan". Step 5 exit 0 goes on in the same pass. |
| 2 | stateVersion written after each migration; rerun resumes | pass | Step 3 runs each migration "as upgrade.md step 2 says". Step 2 sets `stateVersion` after each success (upgrade.md:56-57). |
| 3 | stop / exit 3 / nonzero / denied: stop there, applied committed, handoff names what is left; re-run state-version decides from kinds; required blocks, optional goes on | pass | manage.md step 3 (stops), step 4 (commit when at least one applied), step 5 (re-run "after a full run and after any stop, guard skip, or plan error"; kinds "never from the plan's lines"), Fallback :59-74. A plan stop line on an optional migration with a required one behind it is caught because the re-run lists both. |
| 4 | No `unattended:` header runs; 001-006 unchanged | pass | upgrade-plan.sh:63 only stops on `unattended: no`. test_upgrade_plan.py stop-rule test (001 has no header and is listed). The diff does not touch migrations/001-006. |
| 5 | `upgrade.auto` false or missing: behaves as before | pass | manage.md:26-28 gates the auto-upgrade. The Fallback's required/optional text is the base paragraph. The added release sentence applies only to a pass that holds the lock, and no lock is held at Load state on this path. |
| 6 | Lock first under the mode's name (`next` under `next`); HELD runs none; status and New project none; `next` "No active milestone" releases | pass | manage.md:32-34, :26-28, :717-718, :729-731. |
| 7 | manage.md decides only through upgrade-plan.sh; runs exactly the listed files, stops before `stop`; exit 4 means no migration, fallback, holder named; no second statement of the five-line or guard rule | pass | manage.md:35-47. Neither rule is restated (manage.md says "its header gives the rules"). |
| 8 | Required stop releases the lock; a drive-loop pass leaves it to the loop | pass | manage.md:62-64. lock.sh:22-23 (`CODE_FACTORY_DRIVE_PASS`). |
| 9 | Running and staging stated only by pointing at upgrade.md steps 2 and 3; one staging rule that stages files a migration creates | pass | manage.md steps 3 and 4 point at the steps. upgrade.md:63 `add -A` is unchanged. |
| 10 | `cleanup:` lines reach a handoff or Needs you; one log line per applied migration in the run log and summary | pass | manage.md step 4. See note 2. |
| 11 | Manual upgrade after an auto-upgrade reports current; no "a drive never runs it"; Writing a migration documents `unattended:` and the missing header | pass | upgrade.md:10-15, :73-79. |
| 12 | 007 gives `auto: true`, keeps an existing value; template carries it with stateVersion = highest migration; 007 adds the block only when missing, says skip, never rewrites `auto` | pass | migrations/007-upgrade-auto.md:4-15. templates/REPO.md:9, :12-14. The highest file in migrations/ is 007. |
| 13 | New 007 case fails at base, passes after | pass | test_upgrade_auto_migration.py. setUp's `assertEqual(len(found), 1)` fails at base (no file). The assertions are on `state-version.sh`'s real output and on the first five lines of the file. It does not repeat the template-version check. |
| 14 | Stop rule test | pass | `test_stops_at_the_first_unattended_no_and_lists_nothing_after_it`: an exact list equality catches a listing past the stop and a missing header read as unsafe. The implementer's mutations (drop `break`, `grep -qv 'unattended: yes'`) each failed it. |
| 15 | Five-line rule test | pass | `test_unattended_no_after_the_first_five_lines_is_runnable`: the `unattended: no` is on line 6. Changing `head -5` to `cat` failed it. |
| 16 | Guard trips test | pass | `test_same_repo_lock_of_another_project_trips_the_guard`: exit 4, the exact `held ... mode milestone M1 phase building` line, and the pending file not listed. |
| 17 | Guard ignores own, other-repo, and lapsed locks | pass | `test_own_lock_other_repo_lock_and_lapsed_lease_leave_the_guard_clear` first asserts which locks are live, then checks exit 0 and the list. Dropping the `repo ==` or the `project !=` condition fails it. |
| 18 | Output and exit codes | pass | The output test asserts the precondition that state-version exits 1 and prints a current/target line, then checks for exact migration lines. The error test is a table of 1 arg, 3 args, and no REPO.md: exit 2, stderr, no migration. The failed lock-status test stubs `lock.sh` in the copy, after a precondition run exits 0. |
| 19 | Plain allow.sh adds both rules (none for migrations), the header names them, a case fails at base, no gh rule | pass | allow.sh:7-8, :47-48. `UpgradePlanAllowTest` follows test_checks_evidence.py:152-162 and fails at base because the rules are absent. The new rules are `bash <scripts>/...` only. |
| 20 | upgrade-plan.sh passes bash -n and shellcheck; pending list from state-version.sh, whose output is unchanged | pass | I ran `commands.lint` and it is clean (shellcheck present). upgrade-plan.sh:27 calls state-version.sh and echoes its lines unchanged. state-version.sh is not in the diff. |
| 21 | No README/guide/init/manage text says a pending migration always needs a manual upgrade or that a drive never upgrades; remaining mentions name a manual case | pass | README.md:76-79. guide.md:57-63, :110, :123, :136 (sandbox conversion), :147. init.md:24 and :29 (interactive init). manage.md:61-74 (fallback), :334 (sandbox conversion), :584 (legacy handoff), :832. common.md:89 stays per Scope 5. |
| 22 | Pre-existing tests keep assertions; lint, unit, acceptance pass | pass (acceptance by record) | The diff adds two test files and edits no existing test. I ran lint (OK) and unit (71 OK, 18 skipped). I did not run acceptance (review rule); the implementer records 306 OK. |
| 23 | No INVARIANTS.md regressions | pass | See below. |

## Invariants touched

- **State upgrades are never skipped**: holds. The new `upgrade` block ships with migration 007, and the template `stateVersion` goes to 7. The `unattended:` header belongs to the plugin's migration files, not to state, so it needs no migration.
- **Rules agree across agents**: holds. I grepped agents/, commands/, pipelines/, references/, scripts/, docs/, README, bot/, and hooks/ for `code-factory:upgrade`, `state upgrade`, `state-version`, `stateVersion`, and `unattended`. manage.md Load state, the Manager lock, `next` steps 2 and 3, the Handoffs list, the upgrade.md header and Writing a migration, and the upgrade-plan.sh header all agree on lock timing, the release, the stop rule, and the guard. init.md:167 ("base, always: the read-only and bookkeeping scripts") stays true for the two read-only scripts.
- **Merging stays gated**: holds. upgrade-plan.sh makes no gh call. The new allow rules cover only the two scripts.
- **Plugin paths stay portable**: holds. The new script and allow.sh paths in manage.md and upgrade.md use `${CLAUDE_PLUGIN_ROOT}/...`. `upgrade.md step 3` is a bare doc-name pointer, as elsewhere in manage.md.
- **No owner answer is lost**: not touched.

## Spec checklist

- Key surfaces: `REPO.md` gains `upgrade.auto` and a `stateVersion` bump. The lock file format is unchanged. The verdict `blocked: state upgrade required` is unchanged.
- Scope: state-version.sh, lock.sh, migrate-state.sh, and 005 are untouched. There is no rule for `migrations/*.sh`. upgrade.md's Permissions check and step 1 are unchanged. Nothing runs in status, init, or New project.
- No invented constants. Step 5's denial default is a fail-closed choice, not a constant (see above).
- Naming: `upgrade.auto`, `unattended:`, and `upgrade-plan.sh` state intent.

## REPO.md Review checklist

- Every diff: the readers of `upgrade.auto` are only manage.md and the upgrade.md header; migration and bump are present; `${CLAUDE_PLUGIN_ROOT}` is used; rules agree (above); CHANGELOG Unreleased has an entry that names the script.
- Engine prompts: every step traces to the manager. Inputs: `$PROJECT_DIR` (required by :27), `$L` (Manager lock), REPO.md `upgrade.auto` and `pushState`, the script output. The work is headless-safe: no question dialog, writes stay in the state dir, and nothing needs `.git/worktrees`. In `claude -p`, `.sh` migrations are denied by design (Re-spec 6) and fall back with the file named.
- Scripts: the usage header matches the parsing (`$# -ne 2`) and the exit codes 0/2/4. There is no git command apart from code-repo.sh, which reads only config and the git dir. Nothing runs under systemd or the bot. Nothing is staged. The step the script gates (running migrations) fails closed: a failed state-version.sh, code-repo.sh, or `lock.sh status`, or an unreadable status line, each exits 2 with nothing listed. There is no `|| true`, and no empty output stands in for an exit status.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Lint

`commands.lint` passed: bash -n, py_compile including both new tests, and shellcheck -S warning including upgrade-plan.sh. No findings.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Conventions

- upgrade-plan.sh follows the exemplar scripts/discovery.sh (usage header, `set -euo pipefail`, python heredoc) and the sibling state-version.sh (sibling path via `dirname "${BASH_SOURCE[0]}"`, the `head -5 | grep -q` header read).
- test_upgrade_plan.py follows the exemplar test_lock.py (ScratchCase, locks under the fixture's `XDG_STATE_HOME`, a subTest table for the exit-2 cases). The allow tests mirror test_checks_evidence.py:152-162.
- migrations/007 follows migrations/003-discovery.md: "if missing ... copied from template", a yaml block, and a skip/keep rule.

## Non-blocking notes

1. **Type**: as in review 1, the change alters what a pass does to state, which the owner sees. The ticket's Context decides to keep Chore (the template forbids a Feature with Milestone `none`), and spec-gate passed it with that stated, so I treat the type as settled at spec. acceptance-test does not run on a Chore. I judged the new tests by reading them, and CI runs them.
2. manage.md:51-53: the `cleanup:` sentence sits in step 4, which opens "When at least one migration applied". Migration 005 can print `cleanup:` and then exit 3 (migrations/005-task-clones.sh), and when 005 is first, nothing has applied. The Legacy handoff (manage.md:582-588) catches 005's case separately, so this is not a gap for 005. Optional fix: say "every `cleanup:` line a migration printed, including one that then stopped" in step 3 or in the Fallback.
3. docs/guide.md:61 and :123 list the by-hand cases as "it asks you, or needs a normal shell" and "cannot run unattended". In a headless drive pass, a `.sh` migration with no header (so "safe to run unattended") is still denied, because no allow rule covers `migrations/` (Re-spec 6). The Fallback names it, so the owner is told. A reader of the guide could still expect such a migration to run headless. Optional wording for :61: "when a migration cannot run unattended (it asks you, or needs a normal shell; in a headless drive, any `.sh` migration)".
4. test_upgrade_plan.py: the stop-rule and five-line tests differ only in the migrations they write and the list they expect. That is two blocks, under the three-block threshold, and the output test adds its own precondition. If a fourth such case is added, make these rows of one table.
5. Existing repos have no `upgrade.auto` until 007 applies, and a missing value means no auto-upgrade. So each existing repo needs one manual `/code-factory:upgrade` (or a hand edit) first. README.md:79 says so ("not yet in `REPO.md`"). This follows the ticket.
6. upgrade-plan.sh:63 uses `head -5 | grep -q` under `pipefail`. That shape fails open if `head` takes a SIGPIPE: the `if` would read false and an `unattended: no` migration would be listed. GNU head writes five short lines in one write before grep can exit, so this does not happen in practice, and state-version.sh:20 uses the same shape. It needs no change. A `head -5 "$file" | grep -c` or an awk read would remove the question.
7. Out of scope, from the implementer: the first `state-version.sh` call in Load state, before any lock, has no rule for a denial. That was true at the base too.

## Coverage

Files reviewed in full: scripts/upgrade-plan.sh, scripts/allow.sh (diff and header), tests/acceptance/test_upgrade_plan.py, tests/acceptance/test_upgrade_auto_migration.py, migrations/007-upgrade-auto.md, templates/REPO.md (diff), commands/upgrade.md (1-80), CHANGELOG.md (entry), README.md (diff).

Read in part: commands/manage.md (Load state, New project, Manager lock, Commits, Legacy handoff, Mode `next`, Handoffs, Fresh-session loop) and docs/guide.md (diff, :133-138).

Read for context: scripts/state-version.sh, scripts/code-repo.sh, the scripts/lock.sh header, scripts/drive-loop.sh:185, commands/init.md:20-30 and :167, test_checks_evidence.py:152-162, and the implementer reports 1-2 and review 1.

I did not run the acceptance tests (review rule). I did not use LSP (bash and prose diff). The scratch checkout was recreated after the manager removed it during a rate-limit stop, at the same tip 7056786.
