# ENG-310 review 10

- Ticket ENG-310, branch `eng-310-migration-021-prune`, tip `192e98b1048ac60f070404e54f0d086921e0db13`, base
  `origin/main` (d7f67fa2, unchanged since review 6; 020 is still main's highest migration, so 021 is free).
- Re-review after Re-spec 2. Review 6 (NEEDS_SPEC) was this gate's report and approved no tip, so this is a
  full review. The production code (`migrations/021-prune-sh-rules.py`, `scripts/allow.py`,
  `templates/REPO.md`) is byte-identical to `342fc48b`, which review 6 traced in full and found to match the
  contract. I re-read all of it against the re-spec'd criteria. The new commits `ddc8f04e` and `192e98b1` touch
  only the two test files, and I read every changed line.
- Scratch: `worktrees/review-eng-310-migration-021-prune`.

## Summary

Each of the five Re-spec 2 fixes is in, and each closes the gap review 6 named:

- **Wrong-type stderr.** It is now an exact `assertEqual` (`test_allow.py:522`) on the settings path, key,
  value text, and kind. This is stronger than the `re.escape` direction.
- **`--print` on an absent file.** Both the repo file (in a fresh git repo) and `--user` are covered
  (`:468-470`). The test asserts the directory is absent before and after the run.
- **Row rename.** The another-plugin row now says "left byte-identical" (`test_prune_sh_rules_migration.py:123`).
- **Dead code.** The dead `World(real=...)`, `_printed`, and `done` are gone.
- **Failed-write case.** It now makes only the repo file's `.tmp` a directory and asserts that the pending
  user file is untouched (`:192`). The criterion 7 "each later pending file" line therefore comes only from
  the later-file rule. The case needs no root skip.
- **Root skips.** The three permission-bit tests carry `skipIf(IS_ROOT, "root ignores permission bits")`.

There are no blocking findings.

## Blocking findings

None.

## Acceptance criteria

1. pass: `test_allow.py:427`, `:442`, `:451`. Stale, live, foreign, subdir, py, Read, non-string,
   `Bash(true)`, bare, and pinned rules are all handled. The symlinked root removes the link-path rule and
   keeps the realpath one (`STALE_RULE` is built on the logical `SCRIPTS`).
2. pass: `:460`. The `--print` output is exact. The bytes stay identical. The settings dir is absent before and
   after an absent-file `--print`, for the repo file and with `--user`, which closes review 6's gap. Rerun
   is `pruned 0`, the bytes and inode are unchanged, and no `.tmp` is left (`:489`). `--user` acts only on the
   home settings (`:482`).
3. pass: absent and empty files (`:501`); exact wrong-type line for all 4 rows × 2 flag sets, with the file
   byte-identical (`:512`); invalid JSON and a non-git dir (`:527`); each adding flag exits 2 and names
   itself (`:541`). In the code, `require` runs before any write, and the conflict check runs before `chdir`.
4. pass: `test_prune_sh_rules_migration.py:118`. The both, user-only, and neither rows check contents and that
   no file is created. The another-plugin row checks that the file is byte-identical.
5. pass: `:104`. Only the stale rule goes, nothing is printed, and the exit is 0. The rerun leaves bytes
   identical and no `.tmp`. Both mutations are recorded as failing: `--prune`-less `allow` at `:110`, and the
   two-part any-plugin selection plus any-dir prune at `:143`.
6. pass: `:148`, `:159`, `:174`, each skipped under root with the condition stated:
   - exit 3 with nothing written to either file, and one `normal-shell:` line per blocked file, with
     `--user` only on the user line (`:155-156`, `:166`);
   - the owner's printed command runs, then a read-only rerun exits 0;
   - the writability-before-staleness mutation is recorded as failing through `self.ok` at `:171`.
7. pass: `:182`, which is root-safe (a `.tmp` directory). It checks:
   - exit 3 (`:190`);
   - `allow`'s `cannot write:` line for the repo file on stderr (`:191`);
   - the later user file unchanged (`:192`);
   - quoted lines for the failing file and the later file, with spaced paths and `--user` only on the second
     (`:195`).

   A traceback (narrowed `except`) fails `:191`, and exit 1 fails `:190`.
8. pass: `:216` (unresolvable code repo, missing scripts, no settings file created) and `:200` (invalid JSON
   and an `allow` that is a string, each selected beside a ruled repo file, nothing written to either); `:238`
   (wrong argument count exits 2).
9. pass: `:249`. `state-version` lists 021 as `optional` and `upgrade-plan` as runnable, and the template
   `stateVersion` is `>=` 21.
10. pass (review reads the docstring): the usage line, the `--prune` flag paragraph, the amended
    "Existing settings are kept" sentence, the `--print (without --prune)` sentence, `pruned` output, and the
    wrong-type exit are all present and match the code. My `commands.lint` run passed `test_load_budget.py`
    (8 OK) and `test_allow_coverage.py` (20 OK).
11. partly unverified: `commands.lint` passes at the tip (exit 0, shellcheck present, `migration-check.py`
    clean). The full acceptance suite was not run here (review runs none; acceptance-test owns it). The
    implementer ran both touched modules at the tip (33 OK and 10 OK). No existing test changes an
    assertion: `test_allow.py`'s edits are all inside the `AllowPruneTest` class this branch adds, and the
    pre-base tests are untouched.
12. pass: see Invariants.

## Invariants touched

- **State upgrades are never skipped:** holds. 021 and `stateVersion: 21` land together, and
  `migration-check.py` passes.
- **Merging stays gated:** holds. There is no `gh` call, and `--prune` only removes rules.
- **Rules agree across agents / Plugin paths stay portable:** holds. No prompt file changed. `upgrade.md`
  step 2 already runs `.py` migrations and handles exit 3 with `normal-shell:` lines.

## Mutation record

- `mutation-items.py check <task checkout> origin/main ENG-310-implementer-5.md ENG-310-implementer-9.md`
  exits 0, so every item has a row and the newest hash is current. There is no acceptance-test report for
  this ticket, so neither `--skip-hash` nor `--skip-item` was used. The script printed only "skipped
  <dotfile>: unreadable" lines for the sandbox's placeholder mounts, which are not repo items.
- I read the rows for every changed item:
  - `:468`, `:469`, `:470`, and the `:460` "no directory" claim fail on their own assertions.
  - `:522` fails under the basename, `str(value)`, and constant-kind breaks.
  - The `:182` claims each fail on the assertion that checks them.
  - The `:123` row's claim ("left byte-identical") fails at `:143` under the two-part break.
- No break was run against code that changed after it was recorded: the production code is unchanged
  since `342fc48b`, and the breaks ran at `ddc8f04e`, whose items match the tip.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this step was skipped.

## Non-blocking notes

These are carried from review 6 and are still true:

- `scripts/allow.py:32`: the `--print (without --prune) ...` line is 118 characters long. The rest of the
  docstring wraps at about 100.
- `scripts/allow.py:2`, `:7-8`: the opening sentence ("Merges ... allow rules") and the base-group
  "`--print` lists it" sentence are not qualified for `--prune`. The ticket did not name them, and the `--prune`
  paragraph does say "adds nothing".
- `migrations/021-prune-sh-rules.py:103`: `read_rules`/`ours` selection changes no observable outcome (now
  stated in Scope item 4). It is kept because the design prescribes it.

## Coverage

- Reviewed: all five changed files. I read the full diff against `origin/main`, plus `342fc48b..HEAD` line by
  line.
- Applied, and all hold:
  - LESSONS (destructive-step fail-closed; git-version independence, where the new `git init -q fresh` relies
    on nothing version-specific; stateVersion `>=`);
  - spec-checklist items for `templates/**`, `migrations/**`, and `scripts/**`;
  - REPO.md Review checklist "Every diff" and "Scripts".
- Lint: `commands.lint` in the scratch, exit 0.
- UI inspection: not run, because `commands.preview` is empty and the diff has no UI.
- Not run: the acceptance suite (review runs none).

## Verdict

verdict: APPROVE
tip: 192e98b1048ac60f070404e54f0d086921e0db13
