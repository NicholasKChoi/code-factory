# ENG-210 review 4

Branch `eng-210-state-scratch-files-ignored`, tip `965171787cdd39ec2501027b25bc670f24d643f0`, diff `origin/main...HEAD` (base `3abbd8d`, 3 commits). Full review (first review of this ticket). Type Bug, risk standard.

## Blocking findings

1. `tests/acceptance/test_state_scratch_ignore_migration.py:59-76` - convention - `test_only_absent_rules_are_added`, `test_an_owner_rule_that_only_contains_a_scratch_rule_does_not_count_as_present`, `test_no_trailing_newline_does_not_glue_a_rule_to_the_last_line` and `test_missing_gitignore_is_created_outside_a_git_repo` are four added blocks that differ only in the starting `.gitignore` (or none) and the expected bytes (write, `migrate()`, `assertEqual(read_ignore(), ...)`). common.md Tests requires one table; the Bar makes three or more such blocks blocking. - direction: one table test (for example `test_gitignore_rewrites`) with `self.subTest(case=...)` rows `(name, before bytes or None, expected bytes)`: `("only absent rules", "scratch/\n", b"scratch/\nscratch-*/\n")`, `("owner rule containing a scratch rule", "my-scratch/\nscratch-*/x\n", b"my-scratch/\nscratch-*/x\nscratch/\nscratch-*/\n")`, `("no trailing newline", "worktrees/\nmine.log", b"worktrees/\nmine.log\nscratch/\nscratch-*/\n")`, `("no .gitignore, not a git repo", None, b"scratch/\nscratch-*/\n")`. Each row needs its own fresh state dir (a `tempfile.mkdtemp` per row with `addCleanup`, or `self.state` reset per row), since the rows write the same `.gitignore`. Keep the existing break per row (substring `grep -qF`, newline fix disabled, always append, rules loop reduced to `scratch/`) and re-record them at the new lines.
2. `tests/acceptance/test_state_scratch_ignore_migration.py:86` - test - `test_nested_git_repo_inside_a_parent_repo_is_not_the_state_repo` names a nested git repo, but `sub` is a plain directory of the parent repo (only the parent is `git init`-ed, line 89). The test checks a state dir that is a subdirectory of another repo; a real nested repo (where untracking in its own index is the right outcome) is not exercised. A reader takes the name as coverage of a case the test does not run. - direction: rename it to `test_state_dir_inside_another_repo_untracks_nothing_there` (assertions unchanged).
3. `tests/acceptance/test_state_scratch_ignore_migration.py:57` - test - the Mutation checks row for the byte-identical second-run assertion records break `if true; then` (always append) failing at tm:57. Under that break the second run prints `added 2 rule(s)` and `untracked 0 path(s) now ignored`, so line 56 (`assertIn("nothing to change", ...)`) fails first and line 57 never runs: the row's failing line is another item's. - direction: record a break that line 57 alone catches, for example move `printf '%s\n' "$rule" >> "$ignore"` out of the `if ! grep -qxF` block in `migrations/017-state-scratch-ignore.sh:24-27` so every run appends both rules while `added` still counts only absent ones; the second run then still prints "nothing to change" (line 56 passes) but the file grows from `worktrees/\nmine.log\nscratch/\nscratch-*/\n` to that plus `scratch/\nscratch-*/\n` again, failing line 57.
4. `tests/acceptance/test_state_scratch_ignore_migration.py:54` - test - the Mutation checks row for the owner-lines-and-order assertion names no break whose failing line is 54: its break column says "rule loop reordering not tested", and the "no-newline break" it cites (`-z x`, newline fix disabled) changes nothing for this test's input `worktrees/\nmine.log\n`, which already ends in a newline. The implementer's own honesty note calls the row weakly pinned. - direction: record a break line 54 catches first, for example `printf '%s\n' "$rule" > "$ignore"` (truncate instead of append) at `migrations/017-state-scratch-ignore.sh:25`: line 53 still sees `added 2 rule(s)`, and line 54 gets `["scratch-*/"]` instead of `["worktrees/", "mine.log", "scratch/", "scratch-*/"]`.
5. `references/common.md:71-72` - contract (text) - "Never use a directory under the state dir (`FACTORY_DIR`, `PROJECT_DIR` included) outside `worktreeRoot`: the state commit would track it." says more than the code now does: this same diff makes the state dir's `.gitignore` ignore `scratch/` and `scratch-*/` at any depth, so the state commit does not track a directory with one of those names. Facts to keep: the prohibition, the state dir as `FACTORY_DIR` with `PROJECT_DIR` included, the `worktreeRoot` exception, and the state commit as the reason. - direction: replace the sentence with exactly: "Never use a directory under the state dir (`FACTORY_DIR`, `PROJECT_DIR` included) outside `worktreeRoot`: the state commit tracks every file there that the state dir's `.gitignore` does not ignore."

## Acceptance criteria

1. Pass. `test_init_state.py:24-33` checks `git check-ignore` for `scratch/a`, `scratch-implementer-X-1/a`, `projects/p/scratch/a`, `projects/p/scratch-implementer-X-1/a` (ignored) and `tickets/X-1-scratch-and-clean.md`, `scratch.md`, `my-scratch/a` (kept); `init-state.sh:47` writes `worktrees/\nscratch/\nscratch-*/\n`. The implementer's base run records failures at ti:21 and ti:33.
2. Pass. tm:51-57: owner line `mine.log` and `worktrees/` kept, rules appended, second run byte-identical (`grep -qxF` whole-line check at `017:24`). The record rows for lines 54 and 57 are findings 3 and 4.
3. Pass. tm:69-72 (no trailing newline: `017:20-22` appends `\n` when the last byte is not one) and tm:74-76 (no `.gitignore`).
4. Pass. tm:78-84: `untracked 2 path(s)`, `ls-files` holds only the ticket and `.gitignore`, all three files on disk, second run says nothing to change. `git rm -r --cached` (`017:40`) keeps files on disk, exercised for real.
5. Pass. tm:74-76 runs in a fresh `mkdtemp` dir, not a repo; `top=$(... || true)` at `017:31` keeps `set -e` from exiting; `migrate()` asserts exit 0.
6. Pass. `templates/REPO.md` `stateVersion: 17`; `scripts/migration-check.sh` exit 0 in the review scratch.
7. Pass with finding 5. The bullet forbids the state dir outside `worktreeRoot` and names a dir created under `$TMPDIR` (`/tmp` when unset) for an agent with no scratchpad and no checkout, matching `agents/suite.md:29`.
8. Pass. Only `test_init_state.py:21` (the `.gitignore` content named in Scope) changes a pre-existing assertion.
9. Pass. Base record: ti:21 and ti:33 fail at `3abbd8d` on the ignore content and each `check-ignore` row; the migration test fails at the base because the script does not exist, and tm:80-81 (`untracked 2 path(s)`, then gone from `ls-files`) show the two scratch files were tracked before the migration.
10. Pass. See invariants.

## Invariants

- State upgrades are never skipped (touched: `templates/**`, `migrations/**`, `scripts/init-state.sh`): holds. The state dir layout change ships with `migrations/017-state-scratch-ignore.sh` and `stateVersion: 17`; a new state dir gets the rules from `init-state.sh` and starts at 17.
- Rules agree across agents (touched: `references/**`): holds. Grep of `agents/`, `commands/`, `pipelines/`, `references/` for scratchpad, `TMPDIR`, and "dir in your checkout": only `references/common.md:69-72` states the general fallback; `agents/suite.md:26-29` (TMPDIR, `/tmp` when unset) agrees; `agents/research.md:23` and `pipelines/retro.md:22` use the scratchpad directory only.
- Merging stays gated: holds; no gh call added.
- Plugin paths stay portable: holds; no plugin path added to commands or agents.
- No owner answer is lost: not touched.

## Mutation record check

`mutation-items.sh <review scratch> origin/main` prints `at 965171787cdd39ec2501027b25bc670f24d643f0 2c9d447ed48c47d1`, equal to the hash in `ENG-210-implementer-3.md` Mutation checks. No acceptance-test report of this ticket exists. Every item the script prints has a row; rows checked line by line. Rows for ti:21, the seven ti:30/33 rows, tm:35, 53, 56/84, 62, 67, 72, 76, 80, 81, 83, 94, 98, 99, 104, 105 name a break whose own line fails. Rows for tm:54 and tm:57 do not (findings 3 and 4). The test items (ti:24, tm:51, 59, 64, 69, 74, 78, 86, 96, 101) are covered by their assertion rows.

## Bot reconciliation

`REPO.md` has no `reviewBot` block; section skipped.

## Lint

`commands.lint` through `run.sh` in the review scratch: exit 0, no output (bash -n, py_compile, shellcheck -S warning all clean).

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- `migrations/017-state-scratch-ignore.sh:37` lists tracked paths with `--exclude-standard`, which also reads `.git/info/exclude` and the user's global `core.excludesFile`, and every state-dir ignore rule, not only the two scratch rules. A state file an owner force-added despite a rule, or one matching a personal global exclude, would be untracked and then deleted from the state branch by the upgrade's `add -A` commit (and from teammates' disks on pull). The ticket's "every tracked path the ignore rules now match" allows this reading; listing with `git ls-files -z -ci --exclude='scratch/' --exclude='scratch-*/'` (no `--exclude-standard`) would limit the untrack to what this migration adds. The owner's own state dir lists nothing for `ls-files -ci --exclude-standard` today, so no current harm.
- `017:40` passes paths to `git rm` as pathspecs, so a tracked path holding glob characters is matched as a glob. `GIT_LITERAL_PATHSPECS=1` (or `--literal-pathspecs`) would make it exact. Contrived for state files.
- The migration's `migrate()` runs the script with the host git config (only the `git()` helper sets `GIT_CONFIG_GLOBAL=/dev/null`), so a developer's global excludes reach `ls-files --exclude-standard` in the tests. No current test is affected.
- The deleted pre-migration `ls-files` assertion was a data-condition check (common.md Tests); tm:80's count covers the same condition, so nothing is lost.
- Pre-existing, not introduced: common.md's general "a dir in your checkout" fallback and `agents/suite.md:29` ("never inside the scratch checkout") differ for suite; suite's rule is the more specific one.

## Coverage

Reviewed: `migrations/017-state-scratch-ignore.sh`, `scripts/init-state.sh`, `templates/REPO.md`, `references/common.md`, `tests/acceptance/test_init_state.py`, `tests/acceptance/test_state_scratch_ignore_migration.py`. Compared against `migrations/013-hub-files.sh`, `migrations/016-board-retro.sh` (header, usage, exit 2), `tests/acceptance/test_hub_files_migration.py` (layout), `commands/upgrade.md` Migrate and Commit (`add -A` keeps untracked-and-ignored files out), `scripts/migrate-state.sh`. REPO.md Review checklist: Every diff, Scripts (destructive step: `ls-files` failure exits under `set -e`; a failed `rev-parse` or `cd` skips the untrack, fail-safe; `xargs` failure exits 1), Engine prompts (common.md bullet), Shared code (templates). No REVIEW.md at the repo root; no design doc (Milestone none). Acceptance tests not run (common.md Processes); judged by reading and the implementer's record.

## Required fixes

- [ ] tests/acceptance/test_state_scratch_ignore_migration.py:59 - Fold the four `.gitignore` rewrite tests (lines 59-76) into one table test with `self.subTest` rows `(name, before or None, expected bytes)`, a fresh state dir per row; re-record each row's existing break at the new lines.
- [ ] tests/acceptance/test_state_scratch_ignore_migration.py:86 - Rename `test_nested_git_repo_inside_a_parent_repo_is_not_the_state_repo` to `test_state_dir_inside_another_repo_untracks_nothing_there`; assertions unchanged.
- [ ] tests/acceptance/test_state_scratch_ignore_migration.py:57 - Record a break that fails line 57 itself: move the rule `printf` in `migrations/017-state-scratch-ignore.sh:24-27` out of the `if ! grep -qxF` block (appends every run, `added` still counts only absent rules); line 56 passes, line 57 fails on the duplicated rules.
- [ ] tests/acceptance/test_state_scratch_ignore_migration.py:54 - Record a break that fails line 54 first: `printf '%s\n' "$rule" > "$ignore"` at `migrations/017-state-scratch-ignore.sh:25` (line 53 passes; line 54 gets `["scratch-*/"]`).
- [ ] references/common.md:71 - (text) Replace "Never use a directory under the state dir (`FACTORY_DIR`, `PROJECT_DIR` included) outside `worktreeRoot`: the state commit would track it." with exactly "Never use a directory under the state dir (`FACTORY_DIR`, `PROJECT_DIR` included) outside `worktreeRoot`: the state commit tracks every file there that the state dir's `.gitignore` does not ignore."

## Verdict
verdict: REQUEST_CHANGES
tip: 965171787cdd39ec2501027b25bc670f24d643f0
text-only: no
