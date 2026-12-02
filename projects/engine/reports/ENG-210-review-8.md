# ENG-210 review 8

Branch `eng-210-state-scratch-files-ignored`, tip `241dbd6fbf8a917e719af1ba90bd706c89444343`, diff `origin/main...HEAD` (base `3abbd8d`, 5 commits). This is a full review after Rework 2. Type Bug, risk standard, Milestone none.

## Blocking findings

None.

## Rework 2 Required fixes (from review 6)

- Stale record: fixed. `ENG-210-implementer-7.md` Mutation checks quotes `at 241dbd6fbf8a917e719af1ba90bd706c89444343 7f84e075d8bfa054`. That matches what `mutation-items.sh <review scratch> origin/main` prints at this tip. No acceptance-test report of this ticket exists, so the hash comparison applies, and it passes.
- Optional `references/common.md:72` reword: done. The text now says "Inside your scratch dir". The rewrap was only partial (see the notes).

## Mutation record check

Every item the script prints has a row in implementer-7. I checked the rows one by one against the tip's code (`migrations/017-state-scratch-ignore.sh` line numbers match the record):

- ti:21 and the seven ti:33 rows: each row's rule break fails only its own path at ti:33. This includes the two rejected alternatives: matching by name with `tickets/*-scratch-*.md`, and a suffix match with `*scratch/`.
- tm:35, 53, 56, 84, 98, 99, 104, 105: each break fails its own line.
- tm:54: with `>` instead of `>>` at `017:25`, the run still prints `added 2`, so 53 passes. The file is left as `scratch-*/` only, so 54 fails.
- tm:57: moving the `printf` out of the `if` keeps the second run printing "nothing to change", so 56 passes. The file then grows, so 57 fails.
- tm:69/76 rows: each break fails its own subtest at tm:76.
  - The `grep -qF` substring break (the rejected alternative to `-x`) fails only the owner-rule row.
  - Turning the newline fix off fails only the no-trailing-newline row.
  - Writing `x` into an absent file fails only the missing-file row.
  - "Skip when any scratch text is present" fails the "only absent rules" row.
- tm:80: listing with `--cached` only untracks 4 paths, so 80 fails.
- tm:81: replacing the untrack with `true` lets 80 pass, and 81 fails.
- tm:83: `rm` without `--cached` lets 80 and 81 pass, and 83 fails.
- tm:94: reducing the guard to `[[ -n $top ]]` untracks `sub/scratch/a.txt` in the parent, so 94 fails.
- Test items ti:24, tm:51, 59, 78, 86, 96, 101 are covered by their assertion rows.

The Bug regression record is in implementer-3, run at base `3abbd8d`. At the base, ti:21 fails on the content `worktrees/\n`, and ti:33 fails on each ignored row with `check-ignore` returning 1. The migration test fails at the base because the script is missing. tm:80-81 show that the scratch files were tracked before the migration.

Pre-existing test edits: only `test_init_state.py:21`, which the ticket Scope allows.

## Acceptance criteria

1. Pass. `test_init_state.py:24-33` runs `git check-ignore` on `scratch/`, `scratch-*/` at the state root and under `projects/p/`, and on three files with "scratch" in the name. `init-state.sh:47` writes `worktrees/\nscratch/\nscratch-*/\n`.
2. Pass. tm:51-57 checks that the owner line and `worktrees/` are kept and the rules are appended. The second run leaves the file byte-identical because `017:24` uses `grep -qxF`.
3. Pass. The table rows "no trailing newline" (handled at `017:20-22`) and "missing gitignore" cover this.
4. Pass. tm:78-84: `untracked 2 path(s)`, the ticket is still tracked, and all files are still on disk.
5. Pass. The "missing gitignore is created outside a git repo" row runs in a plain `mkdtemp` dir, and tm:35 checks exit 0. The `|| true` at `017:31` keeps `set -e` from exiting.
6. Pass. `templates/REPO.md` has `stateVersion: 17`, and `scripts/migration-check.sh` exits 0 in the review scratch.
7. Pass (prose).
   - `references/common.md:69-75` forbids a dir under the state dir outside `worktreeRoot`. It names a dir under `$TMPDIR` (`/tmp` when unset) for an agent with no scratchpad and no checkout.
   - This agrees with `agents/suite.md:29`.
   - "the state commit tracks every file there that the state dir's `.gitignore` does not ignore" holds against `commands/upgrade.md:100` (`add -A`).
8. Pass. See the pre-existing test edits above.
9. Pass. See the implementer-3 base record above.
10. Pass. See Invariants.

## Invariants

- State upgrades are never skipped (`templates/**`, `migrations/**`, `scripts/init-state.sh`): holds. The change ships migration 017 (`required: no`, `unattended: yes`) and `stateVersion: 17`.
- Rules agree across agents (`references/**`): holds.
  - I grepped `agents/`, `commands/`, `pipelines/` and `references/` for "dir in your checkout", "scratchpad" and "scratch dir".
  - Only `references/common.md:69` states the general fallback.
  - `agents/suite.md:26-29` agrees with it.
  - `agents/research.md:23` and `pipelines/retro.md:22` use the scratchpad only.
  - `agents/review.md:54,62` uses "scratch dir" to mean the same thing.
- Merging stays gated: holds. The diff adds no gh call.
- Plugin paths stay portable: holds. No plugin path was added.
- No owner answer is lost: not touched.

## Lint

`commands.lint` run through `run.sh` in the review scratch exits 0 with no output. shellcheck was present and ran.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- `references/common.md:74` is 160 characters. Rework 2 rewrapped the earlier lines but pushed the overflow onto this line. Implementer-7 says "the line is rewrapped", which is only partly true. The file has other long lines (31, 32, 226), so this is cosmetic.
- These notes from reviews 4 and 6 still apply:
  - `017:36` `--exclude-standard` also reads `.git/info/exclude` and the global excludes file.
  - `017:39` passes the paths as pathspecs, not literal paths.
  - `migrate()` in the test runs with the host git config.

## Coverage

Reviewed the full diff:

- `migrations/017-state-scratch-ignore.sh`
- `scripts/init-state.sh`
- `templates/REPO.md`
- `references/common.md`
- `tests/acceptance/test_init_state.py`
- `tests/acceptance/test_state_scratch_ignore_migration.py`

I compared the migration header with its siblings `migrations/013-hub-files.sh` and `016-board-retro.sh`.

From the REPO.md Review checklist I applied:

- Every diff.
- Engine prompts.
- Scripts: the destructive untrack runs only after `ls-files` succeeds under `set -e`. A failed `rev-parse` or `cd` skips the untrack, which fails safe.
- Shared code.

The Bot and Hook sections were not touched. There is no REVIEW.md, and no design doc applies (Milestone none). I ran no acceptance tests. I judged the tests by reading them and the implementer records.

## Verdict
verdict: APPROVE
tip: 241dbd6fbf8a917e719af1ba90bd706c89444343
