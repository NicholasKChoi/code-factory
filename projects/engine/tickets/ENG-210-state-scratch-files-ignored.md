# ENG-210: Keep agent scratch files out of the state branch

- **Type**: Bug
- **Component**: templates
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: State upgrades are never skipped; Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: `git rm -r --cached` on a path that matches a `.gitignore` rule untracks it and leaves the file on disk
- **LOC estimate**: 60 (a new migration of about 40 lines, `scripts/init-state.sh` ignore content, one `references/common.md` bullet)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #291

## Context

Agents that find no scratchpad directory fall back to "a dir in your checkout" (`references/common.md` Shell commands). An agent working from the state dir then writes scratch files there, and the state commit picks them up: the state branch tracks files such as `projects/<slug>/scratch/...` and `scratch-implementer-<id>/...` (this repo's own state branch tracks `projects/engine/scratch-implementer-ENG-203/mut.py`). The cause is that `scripts/init-state.sh` writes a `.gitignore` of only `worktrees/` for a new state dir, so nothing ignores scratch, and no migration ever added a rule to existing state dirs.

Docs: none, `Document the state dir's .gitignore and what the state branch tracks`

## Scope

- `scripts/init-state.sh`: a new state dir's `.gitignore` also ignores agent scratch directories at any depth: a directory named `scratch` and directories whose name starts with `scratch-`. Directory-only rules, so a ticket or report file whose name contains "scratch" (for example `tickets/ENG-004-checkout-sh-scratch-and-clean.md`) stays tracked.
- New `migrations/017-state-scratch-ignore.sh` (`required: no`, `unattended: yes`; header per `commands/upgrade.md` Writing a migration) taking the state dir:
  - adds the same rules to the state dir's `.gitignore`, creating it when absent; keeps every existing line (owner lines included), adds only rules not already present, and is idempotent (a second run changes nothing and prints that);
  - handles a `.gitignore` whose last line has no newline;
  - untracks, in the index only, every tracked path the ignore rules now match (`git rm -r --cached`, files stay on disk), and prints how many; does not commit (the upgrade flow commits state). A state dir that is not a git repo, or has nothing tracked that matches, still gets the `.gitignore` update and exits 0.
- Bump `stateVersion` in `templates/REPO.md` to 17.
- `references/common.md` Shell commands, the scratch-files bullet: the fallback when the environment has no scratchpad directory must never be a directory under the state dir (`FACTORY_DIR`, which includes `PROJECT_DIR`) outside `worktreeRoot`. State where an agent without a checkout puts scratch files instead, consistent with `agents/suite.md` (a dir created under `$TMPDIR`, or `/tmp` when unset). Only this bullet states the fallback (`git grep "dir in your checkout"` over `agents/`, `commands/`, `pipelines/`, `references/` finds no other); `pipelines/retro.md` and `agents/research.md` already use the scratchpad directory and need no change.
- Tests: `tests/acceptance/test_init_state.py` `test_new_state_dir` pins `.gitignore` to exactly `worktrees/\n`; it gets the new expected content (any other test keeps its assertions). Add `tests/acceptance/test_state_scratch_ignore_migration.py` for the migration, on the style of `tests/acceptance/test_hub_files_migration.py`.

**Out of scope:** changing `scripts/checkout.sh`, rewriting history of the state branch to drop already-committed scratch files, any `docs/` page (the missing doc is proposed above, not written here), and changing what an agent without a scratchpad does beyond the one bullet.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A state dir made by `init-state.sh` ignores a `scratch/` directory and a `scratch-<anything>/` directory at the state root and under `projects/<slug>/`, and does not ignore a tracked-style file such as `tickets/X-1-scratch-and-clean.md`; a test checks each with `git check-ignore` (fails at the base, where only `worktrees/` is ignored).
- [ ] Running the migration on a state dir whose `.gitignore` is `worktrees/` plus an owner line leaves both lines in place and adds the rules, and a second run leaves the file byte-identical.
- [ ] The migration handles a `.gitignore` with no trailing newline (no rule glued to the last line) and a state dir with no `.gitignore`.
- [ ] Given a state repo that tracks `projects/p/scratch/a.txt` and `scratch-implementer-5/b.txt` alongside a tracked ticket file whose name contains "scratch", after the migration the two scratch files are no longer in `git ls-files`, still exist on disk, and the ticket file is still tracked; a test fails if the migration removed them from disk or untracked the ticket file.
- [ ] A state dir that is not a git repo still gets the `.gitignore` update and exits 0.
- [ ] `templates/REPO.md` `stateVersion` equals the highest migration number (`scripts/migration-check.sh` passes).
- [ ] `references/common.md` no longer allows a scratch directory under the state dir as the fallback, and names where an agent with no scratchpad and no checkout writes instead (review-checked prose).
- [ ] Pre-existing tests keep their assertions, except the `.gitignore` content assertion named in Scope.
- [ ] Regression test (fails at the base): the migration test above, run against the unmigrated state, shows the scratch files tracked, and the `init-state.sh` test fails at the base.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-01 (review)

Source: reports/ENG-210-review-4.md; bounced tip: 965171787cdd39ec2501027b25bc670f24d643f0

### Findings

- tests/acceptance/test_state_scratch_ignore_migration.py:59-76: four tests differ only in input and expected bytes.
- test_state_scratch_ignore_migration.py:86: test name says nested git repo; it is a plain dir in a parent repo.
- Mutation record: line 57 and line 54 breaks fail at an earlier line.
- references/common.md:71: "the state commit would track it" overclaims now scratch is ignored.

### Required fixes

- [ ] tests/acceptance/test_state_scratch_ignore_migration.py:59 - Fold the four `.gitignore` rewrite tests (lines 59-76) into one table test with `self.subTest` rows `(name, before or None, expected bytes)`, a fresh state dir per row; re-record each row's existing break at the new lines.
- [ ] tests/acceptance/test_state_scratch_ignore_migration.py:86 - Rename `test_nested_git_repo_inside_a_parent_repo_is_not_the_state_repo` to `test_state_dir_inside_another_repo_untracks_nothing_there`; assertions unchanged.
- [ ] tests/acceptance/test_state_scratch_ignore_migration.py:57 - Record a break that fails line 57 itself: move the rule `printf` in `migrations/017-state-scratch-ignore.sh:24-27` out of the `if ! grep -qxF` block (appends every run, `added` still counts only absent rules); line 56 passes, line 57 fails on the duplicated rules.
- [ ] tests/acceptance/test_state_scratch_ignore_migration.py:54 - Record a break that fails line 54 first: `printf '%s\n' "$rule" > "$ignore"` at `migrations/017-state-scratch-ignore.sh:25` (line 53 passes; line 54 gets `["scratch-*/"]`).
- [ ] references/common.md:71 - (text) Replace "Never use a directory under the state dir (`FACTORY_DIR`, `PROJECT_DIR` included) outside `worktreeRoot`: the state commit would track it." with exactly "Never use a directory under the state dir (`FACTORY_DIR`, `PROJECT_DIR` included) outside `worktreeRoot`: the state commit tracks every file there that the state dir's `.gitignore` does not ignore."

## Rework 2 - 2026-12-01 (review)

Source: reports/ENG-210-review-6.md; passed tips: none; bounced tip: a0d9f63adbd45031a646af400627855ed04ea7fd

### Required fixes

- [ ] In the next implementer report's Mutation checks, quote verbatim the `at <sha> <hash>` line that `mutation-items.sh <task checkout> origin/main` prints at the final tip (currently `at a0d9f63adbd45031a646af400627855ed04ea7fd 7f84e075d8bfa054`, not the tree-record hash). Give every item it prints a row whose break fails that item's own line at this content, either new or carried over from implementer-3 with the line confirmed. No code or test change is needed.
- [ ] (optional, from review notes) In `references/common.md:72`, reword "Inside it" to "Inside your scratch dir" and rewrap the ~150-char line.
