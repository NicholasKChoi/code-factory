# Tech-lead gate: batch ENG-051-ENG-061

## Decision

**NEEDS HUMAN REVIEW - no PRs opened.** One blocker, in ENG-060. Nothing was pushed for any batch member, and no PR was created or edited. The tips stay local:
- eng-051-auto-upgrade-state-in-manager-pass 7056786
- eng-060-batch-gate-recheck-simplify-rewrite a5c97f5
- eng-061-checks-evidence-qualified-at-test 7286848

No untested hotspots were found. ENG-051 and ENG-061 have no blockers. They are held back only because a blocker stops the whole batch.

## Blockers

- `commands/manage.md:966-971` and `commands/manage.md:990-996` (ENG-060 branch), with `agents/tech-lead.md:109-112`. Category: correctness bug with production impact (a control-loop change that does not achieve its goal and makes the failure worse).
  - **What:** the new re-check treats an update branch that simplify rewrote as "no move" when origin is unchanged, and launches tech-lead. Step 2's own new text says the rewritten upper branch "no longer descends from `origin/<upper>`". Tech-lead pushes with a plain push and never force-pushes (`agents/tech-lead.md:88-89`). So origin rejects that push as non-fast-forward.
  - **Impact in the ticket's own criterion-1 scenario** (a two-task update stack where simplify trimmed the lower branch and rebased the upper one):
    - Before: the batch stops at the re-check with exit 4. Nothing has been pushed and both PRs stay consistent at their old heads.
    - After: tech-lead pushes the lower branch, which is a fast-forward and moves its PR's head. It rewrites the lower PR's body. Then the upper push is rejected. The upper PR stays at a head built on the old lower tip, and the run takes the partial-push human-stop path (manage.md:1020-1030: record the pushed heads, babysit, Rebases).
    - The scenario still needs a human, but later and with the stack half-updated.
  - The ticket's acceptance criteria stop at "tech-lead launches" and never trace the push. The tech-lead.md edit still says a non-fast-forward rejection means origin moved after the sync, which is no longer the only cause.
  - **Why a human must decide:** the only ways to make this case pass change gating rules:
    - (a) Let tech-lead, or the manager before it, push a simplify-rewritten update branch with `--force-with-lease=<branch>:<synced origin head>`. This breaks the rule that only the rebase agent force-pushes. It touches the "Merging stays gated" and "Rules agree across agents" invariants and needs an owner call.
    - (b) Keep the early exit-4 stop, which is safe because nothing is pushed, and fix the original backlog bug some other way. Examples: simplify could skip rebasing an update task's upper branch when the lower change is only a trim, or Batch gate could hand such stacks to the rebase agent.
  - **Direction:** re-spec ENG-060 with the owner choosing (a) or (b). Under (a), add the lease-pinned push to tech-lead.md and manage.md, and add a scenario criterion that traces the push. Under (b), withdraw the current change.

## What each PR would have carried (for the next run)

### ENG-051 (high)

Merge risk would be **high**: a revert does not undo it. Migration 007 uses number 7 and raises `stateVersion` in every repo it touches. It also adds an unattended path where a manager pass rewrites repo-wide state and pushes the state branch.

Review focus:
- `scripts/upgrade-plan.sh:26-68`: a wrong repo guard or stop rule makes a pass migrate while another project's manager on the repo is live, or makes it run an `unattended: no` migration. Pinned by `tests/acceptance/test_upgrade_plan.py`:
  - `test_stops_at_the_first_unattended_no_and_lists_nothing_after_it`
  - `test_same_repo_lock_of_another_project_trips_the_guard`
  - `test_own_lock_other_repo_lock_and_lapsed_lease_leave_the_guard_clear`
  - `test_failed_lock_status_is_an_error_not_a_clear_guard`
- `templates/REPO.md:9-14` with `migrations/007-upgrade-auto.md:1-2`: a wrong header blocks every existing repo, or a version out of step skips a migration. Pinned by `tests/acceptance/test_upgrade_auto_migration.py` (`test_headers_in_first_five_lines`, `test_listed_as_optional_one_version_below`).

The earlier NEEDS_SPEC hotspot (batch-ENG-051-ENG-051-tech-lead-1) is resolved. The mechanical decision now lives in `upgrade-plan.sh` and is pinned by the four cases that report asked for, plus error cases.

### ENG-060 (blocked; would be high)

It changes a core control loop and an agent contract.

### ENG-061 (low)

Test-only: it adds the `assert_pin` helper to `tests/acceptance/test_checks_evidence.py`. A revert fully undoes it, and it touches no public surface.

### Overlap between ENG-051 and ENG-060

Both edit `commands/manage.md`, but in different hunks:
- ENG-051: lines 23-90, 331, 668-730, 827-833.
- ENG-060: lines 911-1055.

`git merge-tree` of the two tips merges cleanly. Whichever merges second needs only a clean rebase.

## Invariants and other checks

- **State upgrades are never skipped:** holds. Migration 007 ships with template `stateVersion: 7`.
- **Merging stays gated:** ENG-051 and ENG-061 add no gh PR calls. ENG-060 adds none either, but option (a) above would touch this invariant.
- **Plugin paths stay portable:** holds in all three.
- **Security:** ENG-051 adds allow rules for two read-only scripts (`state-version.sh`, `upgrade-plan.sh`). No secrets.
- **Open questions:** PROJECT.md has none. ENG-060 follows the owner's Q56 A, but that answer did not cover the push step.

## Reviewed

- Base: `origin/main` ba7f9db (the merge-base of all three branches).
- ENG-051: `ba7f9db..7056786`, 3 commits, 11 files, +417/-23. Hand-written change, excluding tests and CHANGELOG, is about +179/-23. Files: `commands/manage.md`, `commands/upgrade.md`, `docs/guide.md`, `README.md`, `templates/REPO.md`, `migrations/007-upgrade-auto.md`, `scripts/upgrade-plan.sh`, `scripts/allow.sh`, and two acceptance tests.
- ENG-060: `ba7f9db..a5c97f5`, 2 commits, 3 files, +32/-11 (`commands/manage.md`, `agents/tech-lead.md`, `CHANGELOG.md`).
- ENG-061: `ba7f9db..7286848`, 1 commit, `tests/acceptance/test_checks_evidence.py`, +14.
- Also read: `scripts/state-version.sh`, the `scripts/lock.sh` header and status, `scripts/code-repo.sh`, the `scripts/push.sh` header, manage.md Batch gate steps 1-4 at the ENG-060 tip, and the ENG-060 ticket.

## Non-blocking notes

1. ENG-051: lock files that lack a `repo` field (written by an older lock.sh) never trip the repo guard. This is fail-open, but only for stale lock files.
2. ENG-051: a project the guard sends to the fallback with only `optional` migrations left goes on while another project auto-upgrades repo-wide state. This was noted before and is unchanged.
