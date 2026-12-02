# ENG-210 review 6

Branch `eng-210-state-scratch-files-ignored`, tip `a0d9f63adbd45031a646af400627855ed04ea7fd`, diff `origin/main...HEAD` (base `3abbd8d`, 4 commits). Full review of the Rework 1 result. Type Bug, risk standard.

## Blocking findings

1. `reports/ENG-210-implementer-5.md` Mutation checks - test - stale record. `mutation-items.sh <review scratch> origin/main` over the ticket's full range prints `at a0d9f63adbd45031a646af400627855ed04ea7fd 7f84e075d8bfa054`. The newest implementer report quotes no `at` hash. It says "The run lists no `at <sha> <hash>` line for me to quote", but the script prints one as its first line. It quotes the `tree-record.sh` hash `6d9b3f285ef4...` instead, which is a different check. The only `at` hash on record is in `ENG-210-implementer-3.md`, `965171787... 2c9d447ed48c47d1`, which covers the bounced tip. No acceptance-test report of this ticket exists, so the comparison is not skipped. The hashes differ, so the record is stale and the rows are not checked line by line. Why it matters: without a hash over the reviewed range, nothing ties the rows to the tests at this tip. The rework rewrote lines 59-76 and renamed the test at 86. - direction: run `mutation-items.sh <task checkout> origin/main` at the final tip, and quote its `at <sha> <hash>` line verbatim in the new report's Mutation checks. Every item it prints needs a row there, either new or carried over from implementer-3 with its line confirmed against the tip. A row carried over must still fail on its own line at that content. Do not cite the tree-record hash as the `at` hash.

Informational only, since the rows were not checked line by line. Lines 78-109 of the migration test are byte-identical to the bounced tip, apart from the rename at 86. On a read, the implementer-5 rows for 54, 57, 94 and the four `:69` table rows each name a break that fails their own line (76 for the table rows). So the fix should be bookkeeping only, unless a re-run shows otherwise.

## Rework 1 Required fixes (from review 4)

- `:59` fold into one table test: landed. `test_gitignore_rewrite` has `self.subTest` rows `(name, before or None, expected bytes)` and a fresh `mkdtemp` state dir per row with `addCleanup`. The four rows match review 4's input and expected bytes.
- `:86` rename: landed. It is now `test_state_dir_inside_another_repo_untracks_nothing_there`, with the assertions unchanged.
- `:57` break: recorded. The `printf` moved out of the `if` block, line 56 passes, and line 57 fails.
- `:54` break: recorded. `>` instead of `>>`, line 54 fails.
- `references/common.md:71` (text): landed verbatim. "the state commit tracks every file there that the state dir's `.gitignore` does not ignore." All four facts survive: the prohibition, `FACTORY_DIR` with `PROJECT_DIR` included, the `worktreeRoot` exception, and the state commit as the reason. Against the code: `init-state.sh:47` and `017` ignore only `worktrees/`, `scratch/`, `scratch-*/` and owner lines, so the sentence holds.

## Acceptance criteria

1. Pass. `test_init_state.py:24-33` runs `git check-ignore` over four scratch paths (state root and `projects/p/`, ignored) and three scratch-named non-dirs (kept). `init-state.sh:47` writes `worktrees/\nscratch/\nscratch-*/\n`. The base failures at ti:21 and ti:33 are recorded in implementer-3.
2. Pass. tm:51-57: `worktrees/` and `mine.log` stay, the rules are appended, and the second run is byte-identical (the `grep -qxF` whole-line check at `017:24`).
3. Pass. Table rows "no trailing newline" (`017:20-22` supplies `\n`) and "missing gitignore" (created by `>>`).
4. Pass. tm:78-84: `untracked 2 path(s)`, `ls-files` holds only the ticket and `.gitignore`, all three files stay on disk, and the second run says nothing to change.
5. Pass. Table row "missing gitignore is created outside a git repo": a fresh `mkdtemp` dir, exit 0 asserted at tm:35. `017:31` `|| true` keeps `set -e` from exiting.
6. Pass. `templates/REPO.md` has `stateVersion: 17`, and `scripts/migration-check.sh` exits 0 in the review scratch.
7. Pass. The bullet forbids a dir under the state dir outside `worktreeRoot`. It names a dir under `$TMPDIR` (`/tmp` when unset) for an agent with no scratchpad and no checkout, which agrees with `agents/suite.md:29`.
8. Pass. Only `test_init_state.py:21`, the `.gitignore` content named in Scope, changes a pre-existing assertion.
9. Pass on the implementer-3 base record: ti:21 and ti:33 fail at `3abbd8d`. The migration test fails at the base because the script is absent, and tm:80-81 show the two scratch files were tracked before the migration.
10. Pass. See Invariants.

## Invariants

- State upgrades are never skipped (`templates/**`, `migrations/**`, `scripts/init-state.sh`): holds. The layout change ships with `migrations/017-state-scratch-ignore.sh` (`required: no`, `unattended: yes`) and `stateVersion: 17`.
- Rules agree across agents (`references/**`): holds. I grepped `agents/`, `commands/`, `pipelines/` and `references/` for "dir in your checkout" and "scratchpad". Only `references/common.md:69-75` states the general fallback. `agents/suite.md:26-29` agrees, and `agents/research.md:23` and `pipelines/retro.md:22` use the scratchpad only.
- Merging stays gated: holds; the diff adds no gh call.
- Plugin paths stay portable: holds; no plugin path was added to commands or agents.
- No owner answer is lost: not touched.

## Lint

`commands.lint` through `run.sh` in the review scratch exits 0 with no output (bash -n, py_compile, and shellcheck -S warning all ran clean).

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- `references/common.md:72`: the replaced line is about 150 characters and was not rewrapped. The rest of the file wraps near 100 columns (lines 69-71, 73-75). Rewrap it with the next edit.
- `references/common.md:72`: "Inside it, make a subdirectory..." now follows a sentence about a directory under the state dir, so the nearest antecedent of "it" is that forbidden dir. "Inside your scratch dir, make a subdirectory..." would remove the misreading. This was already present at the bounced tip.
- Implementer-5 reports that it started the whole acceptance suite by mistake (acceptance-test's job, common.md Processes). It says it killed its own recorded PIDs, and no run result was used.
- Carried over from review 4 and still applicable: `017:37` `--exclude-standard` also matches `.git/info/exclude` and the global `core.excludesFile`, so a force-added state file under some other rule would also be untracked. `017:40` passes paths as pathspecs (`--literal-pathspecs` would make them exact). `migrate()` runs with the host git config.

## Coverage

Reviewed: `migrations/017-state-scratch-ignore.sh`, `scripts/init-state.sh`, `templates/REPO.md`, `references/common.md`, `tests/acceptance/test_init_state.py`, `tests/acceptance/test_state_scratch_ignore_migration.py`, and the rework delta `9651717..a0d9f63`. Compared against `migrations/013-hub-files.sh`, `tests/acceptance/test_hub_files_migration.py` and `tests/acceptance/test_lock.py` (table style). REPO.md Review checklist: Every diff, Engine prompts, Scripts (destructive step: `ls-files` failure exits under `set -e`, and a failed `rev-parse` skips the untrack, which fails safe), and Shared code. The Bot and Hook sections were not touched. There is no REVIEW.md, and no design doc applies (Milestone none). I ran no acceptance tests and judged them by reading. Mutation rows were not checked line by line because of the stale record (finding 1).

## Required fixes

- [ ] reports/ENG-210-implementer-5.md:1 - In the next implementer report's Mutation checks, quote verbatim the `at <sha> <hash>` line that `mutation-items.sh <task checkout> origin/main` prints at the final tip (currently `at a0d9f63adbd45031a646af400627855ed04ea7fd 7f84e075d8bfa054`, not the tree-record hash). Give every item it prints a row whose break fails that item's own line at this content, either new or carried over from implementer-3 with the line confirmed. No code or test change is needed.

## Verdict
verdict: REQUEST_CHANGES
tip: a0d9f63adbd45031a646af400627855ed04ea7fd
text-only: no
