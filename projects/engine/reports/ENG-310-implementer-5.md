# ENG-310 implementer report 5

- Ticket ENG-310, branch `eng-310-migration-021-prune`, base `origin/main` (d7f67fa2).
- Tip: `342fc48b1c3f8f6bcb2db64d1fdfcdf12d194461`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-310-migration-021-prune`.
- Four commits on the branch. The checkout was created fresh, so the own-commit check was skipped.

## Files touched

- `scripts/allow.py`: `--prune` flag (`prune`, `require`, `stale_sh_rule`, `settings_path`, `write_settings` extracted from `merge`), conflict exit 2, docstring amended.
- `migrations/021-prune-sh-rules.py`: new, `# required: no`, `# unattended: yes`, header contract, per-file `--prune --print` plan, writability check, `normal-shell:`/exit 3.
- `templates/REPO.md`: `stateVersion` 20 to 21 (021 was the next free number).
- `tests/acceptance/test_allow.py`: new `AllowPruneTest` (10 tests).
- `tests/acceptance/test_prune_sh_rules_migration.py`: new (10 tests, in the style of the 020 test).

## Tests run

- `test_allow.py`: 33 pass (10 new). Invariants: only `bash <scripts>/<x>.sh` rules whose file is missing go; every other entry and key is kept in order; `--print` writes nothing; a rerun rewrites nothing and leaves no `.tmp`; an absent or empty file is neither created nor rewritten; wrong types and invalid JSON exit non-zero and leave the file byte-identical; each adding flag with `--prune` exits 2.
- `test_prune_sh_rules_migration.py`: 10 pass. Invariants: file selection by this scripts dir's rules; the result and idempotence; a file with no stale rule needs no write access; exit 3 with quoted `normal-shell:` lines before any write; failures write nothing; `state-version` lists it `optional` and `upgrade-plan` lists it runnable.
- Full acceptance suite (`scripts/test-parallel.py`) ran once at an earlier commit: 158/158 modules passed. After it I changed the migration's `not_writable` and the two test files. I re-ran `test_allow.py`, `test_prune_sh_rules_migration.py`, `test_allow_coverage.py` and `test_load_budget.py`, and all pass. `python3 -m unittest discover -s bot/tests` is OK (66 skipped, no discord.py).
- No acceptance spec file is a separate harness spec; the two test files above are the ticket's named tests, run as whole files.

## Pre-existing tests edited

None.

## Doc claims

- `scripts/allow.py` docstring: "--prune adds nothing and removes every `Bash(bash <scripts>/<x>.sh ...)` rule from permissions.allow whose <x>.sh is not a file in <scripts> when the run starts". True at `stale_sh_rule` (`STALE_RULE` plus `os.path.isfile(os.path.join(SCRIPTS, name))`) and `prune`.
- "(<x> has no `/`; the rule continues after `.sh` with a space or `)`)". `STALE_RULE` is `([^/ ]+\.sh)(?=[ )])`.
- "An absent or empty settings file is neither created nor rewritten, and a run that removes no rule does not rewrite the file". `prune` calls `write_settings` only `if removed`; tests at `test_allow.py:494` and `:482`.
- "It cannot be combined with --with-run, --with-prs, --with-merge, or --with-network (exit 2, stderr names the conflict, nothing written)". `main` checks `ADDING` before `chdir`.
- "A top level that is not an object, a `permissions` that is not an object, or a `permissions.allow` that is not an array exits 1 with no stdout, stderr `allow.py: <settings>: <key path> is <value, cut to 40 chars>, not a JSON object|array; nothing written` (the key path `top level`, `permissions`, or `permissions.allow`)". `require`.
- "With --print it prints the rules it would remove, one per line and nothing else, and writes no file or directory." `prune` print branch.
- "Without --prune, existing settings are kept and rules already present are not duplicated; with it, only the stale .sh rules above go and every other entry is kept." Checked by `test_allow.py:427` and `merge`.
- "(a --prune run prints its `pruned` lines instead)". `prune`.
- "--print (without --prune) prints every rule the run would grant". Unchanged `main` path.
- The usage line `allow.py --prune [--user] [--print] [repo-dir]`. `parse` and `main`.
- `021-prune-sh-rules.py` header: the steps, stdout, and exit codes match `main`, `call`, `passed`, and `__main__`. Step 3: "the file and its directory pass os.access W_OK" is `not_writable`.

## Pinned outputs

None pinned from an engine. The `allow.py` wrong-type stderr text is pinned as the ticket asked: `allow.py: <settings>: top level is [1, 2], not a JSON object; nothing written` (regex in `test_allow.py:515`, inputs `[1, 2]`, `{"permissions": "x"}`, `{"permissions": {"allow": {"a": 1}}}`, `{"permissions": {"allow": null}}`).

## Mutation checks

at 342fc48b1c3f8f6bcb2db64d1fdfcdf12d194461 26bdcc8c83130926

The checks ran in the `mutate-ENG-310` scratch, recreated after each test-file change and removed after the last. No provisioning was needed: stdlib only, no codegen. `tree-record.py` of the task checkout before and after: empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, identical both times.

Breaks are named in the table. Each ran the whole module of the item (`test_allow.AllowPruneTest` or `test_prune_sh_rules_migration`). The failing cell is the test-file line that raised.

Two assertions were deleted as unfailable: `assertEqual(self.allow_of(), [rule])` after the pruned-0 run in `test_a_rule_is_pruned_only_while_its_sh_is_missing`, and `assertEqual(done.returncode, 0, ...)` in the symlink test. One was moved into the loop (invalid-JSON byte check). One migration test was removed (a regular file in the path: unreachable for a selected file). `not_writable`'s non-directory branch was deleted for the same reason.

| Item | Claim | Break | Failing line |
|---|---|---|---|
| tests/acceptance/test_allow.py:427 |  | allow.py `stale_sh_rule`: `return bool(m)` (remove every matching rule) | tests/acceptance/test_allow.py:436 |
| claim tests/acceptance/test_allow.py:427 | removes only rules whose sh is gone | allow.py `stale_sh_rule`: drop the isfile test (remove all) | tests/acceptance/test_allow.py:436 |
| claim tests/acceptance/test_allow.py:427 | keeps the rest in order | allow.py `prune`: write `reversed(allow)` | tests/acceptance/test_allow.py:439 |
| tests/acceptance/test_allow.py:435 |  | allow.py `prune`: no `isinstance(r, str)` before matching (non-string crashes) | tests/acceptance/test_allow.py:435 |
| tests/acceptance/test_allow.py:436 |  | allow.py `stale_sh_rule`: `return bool(m)` | tests/acceptance/test_allow.py:436 |
| tests/acceptance/test_allow.py:439 |  | allow.py `prune`: kept list reversed | tests/acceptance/test_allow.py:439 |
| tests/acceptance/test_allow.py:440 |  | allow.py `prune`: `write_settings(path, {"permissions": perms})` | tests/acceptance/test_allow.py:440 |
| tests/acceptance/test_allow.py:442 |  | allow.py `stale_sh_rule`: `return bool(m)` | tests/acceptance/test_allow.py:446 |
| claim tests/acceptance/test_allow.py:442 | only while its sh is missing | allow.py `stale_sh_rule`: drop the isfile test (live rule removed) | tests/acceptance/test_allow.py:446 |
| tests/acceptance/test_allow.py:446 |  | allow.py `stale_sh_rule`: `return bool(m)` | tests/acceptance/test_allow.py:446 |
| tests/acceptance/test_allow.py:448 |  | allow.py `prune`: rule lines printed without the two-space indent | tests/acceptance/test_allow.py:448 |
| tests/acceptance/test_allow.py:449 |  | allow.py `prune`: `if removed:` to `if False:` (no write) | tests/acceptance/test_allow.py:449 |
| tests/acceptance/test_allow.py:451 |  | allow.py `STALE_RULE`: `re.escape(os.path.realpath(SCRIPTS))` | tests/acceptance/test_allow.py:458 |
| claim tests/acceptance/test_allow.py:451 | rules naming a symlinked scripts dir | same realpath break (the rejected alternative: resolve the dir) | tests/acceptance/test_allow.py:458 |
| tests/acceptance/test_allow.py:458 |  | same realpath break | tests/acceptance/test_allow.py:458 |
| tests/acceptance/test_allow.py:460 |  | allow.py `STALE_RULE`: continue only on a space `(?= )` | tests/acceptance/test_allow.py:468 |
| claim tests/acceptance/test_allow.py:460 | lists exactly the removed rules | allow.py `STALE_RULE`: continue only on a space `(?= )` (bare rule not listed) | tests/acceptance/test_allow.py:468 |
| claim tests/acceptance/test_allow.py:460 | writes nothing | allow.py `prune` print branch also calls `write_settings(path, data)` | tests/acceptance/test_allow.py:470 |
| tests/acceptance/test_allow.py:463 |  | allow.py `STALE_RULE`: `(?= )` | tests/acceptance/test_allow.py:468 |
| claim tests/acceptance/test_allow.py:463 | row `()` | allow.py `STALE_RULE`: `(?= )` | tests/acceptance/test_allow.py:468 |
| claim tests/acceptance/test_allow.py:463 | row `--user` | allow.py `settings_path`: ignore `--user` | tests/acceptance/test_allow.py:468 |
| tests/acceptance/test_allow.py:468 |  | `STALE_RULE` `(?= )` | tests/acceptance/test_allow.py:468 |
| tests/acceptance/test_allow.py:470 |  | `--print` branch also writes | tests/acceptance/test_allow.py:470 |
| tests/acceptance/test_allow.py:472 |  | allow.py `prune`: count printed as `len(allow)` | tests/acceptance/test_allow.py:472 |
| tests/acceptance/test_allow.py:473 |  | allow.py `prune`: `if False:` (no write) | tests/acceptance/test_allow.py:473 |
| tests/acceptance/test_allow.py:475 |  | allow.py `settings_path`: ignore `--user` | tests/acceptance/test_allow.py:479 |
| claim tests/acceptance/test_allow.py:475 | acts on the home settings | same | tests/acceptance/test_allow.py:479 |
| claim tests/acceptance/test_allow.py:475 | only | allow.py `main`: `--user` also prunes the repo file | tests/acceptance/test_allow.py:480 |
| tests/acceptance/test_allow.py:479 |  | `settings_path` ignores `--user` | tests/acceptance/test_allow.py:479 |
| tests/acceptance/test_allow.py:480 |  | `--user` also prunes the repo file | tests/acceptance/test_allow.py:480 |
| tests/acceptance/test_allow.py:482 |  | allow.py `prune`: `if removed:` to `if True:` | tests/acceptance/test_allow.py:491 |
| claim tests/acceptance/test_allow.py:482 | removes nothing | allow.py `prune`: `if False:` (writes nothing so the first run leaves the rule; second run's count) | tests/acceptance/test_allow.py:489 |
| claim tests/acceptance/test_allow.py:482 | rewrites nothing | allow.py `prune`: `if True:` (rewrite always) | tests/acceptance/test_allow.py:491 |
| claim tests/acceptance/test_allow.py:482 | leaves no .tmp | allow.py `write_settings`: re-create `.tmp` after `os.replace` | tests/acceptance/test_allow.py:492 |
| tests/acceptance/test_allow.py:489 |  | `if False:` in `prune` (first run does not write, count differs) | tests/acceptance/test_allow.py:489 |
| tests/acceptance/test_allow.py:491 |  | `if True:` in `prune` | tests/acceptance/test_allow.py:491 |
| tests/acceptance/test_allow.py:492 |  | `.tmp` re-created after replace | tests/acceptance/test_allow.py:492 |
| tests/acceptance/test_allow.py:494 |  | allow.py `prune`: `if removed:` to `if True:` | tests/acceptance/test_allow.py:497 |
| claim tests/acceptance/test_allow.py:494 | not created | `if True:` in `prune` | tests/acceptance/test_allow.py:497 |
| claim tests/acceptance/test_allow.py:494 | directory not created | allow.py `prune`: `os.makedirs` before reading | tests/acceptance/test_allow.py:498 |
| claim tests/acceptance/test_allow.py:494 | not rewritten | allow.py `prune`: also rewrite an existing empty file | tests/acceptance/test_allow.py:503 |
| tests/acceptance/test_allow.py:497 |  | `if True:` in `prune` | tests/acceptance/test_allow.py:497 |
| tests/acceptance/test_allow.py:498 |  | `os.makedirs` before reading | tests/acceptance/test_allow.py:498 |
| tests/acceptance/test_allow.py:501 |  | allow.py `read_settings`: drop the `getsize` guard (empty file is invalid JSON) | tests/acceptance/test_allow.py:501 |
| tests/acceptance/test_allow.py:503 |  | rewrite an existing empty file | tests/acceptance/test_allow.py:503 |
| tests/acceptance/test_allow.py:505 |  | allow.py `prune`: drop the `permissions.allow` `require` | tests/acceptance/test_allow.py:514 |
| claim tests/acceptance/test_allow.py:505 | exit 1 with one stderr line | allow.py `prune`: drop the `permissions.allow` type check | tests/acceptance/test_allow.py:514 |
| claim tests/acceptance/test_allow.py:505 | leave the file | allow.py `require`: write `{}` to the file before raising | tests/acceptance/test_allow.py:518 |
| tests/acceptance/test_allow.py:511 |  | allow.py `prune`: no top-level `require` | tests/acceptance/test_allow.py:515 |
| claim tests/acceptance/test_allow.py:511 | row top level | allow.py `prune`: no top-level `require` | tests/acceptance/test_allow.py:515 |
| claim tests/acceptance/test_allow.py:511 | row permissions | allow.py `prune`: no `permissions` `require` | tests/acceptance/test_allow.py:515 |
| claim tests/acceptance/test_allow.py:511 | row allow object | allow.py `prune`: no `permissions.allow` `require` | tests/acceptance/test_allow.py:514 |
| claim tests/acceptance/test_allow.py:511 | row allow null | same | tests/acceptance/test_allow.py:514 |
| claim tests/acceptance/test_allow.py:511 | rows with `--print` | allow.py `main`: `--print` swallows the wrong-type `Exit` | tests/acceptance/test_allow.py:514 |
| tests/acceptance/test_allow.py:514 |  | no `permissions.allow` `require` | tests/acceptance/test_allow.py:514 |
| tests/acceptance/test_allow.py:515 |  | no top-level `require` | tests/acceptance/test_allow.py:515 |
| tests/acceptance/test_allow.py:518 |  | write `{}` before raising | tests/acceptance/test_allow.py:518 |
| tests/acceptance/test_allow.py:520 |  | allow.py `read_settings`: truncate the file in the invalid-JSON `except` | tests/acceptance/test_allow.py:527 |
| claim tests/acceptance/test_allow.py:520 | invalid json fails before any write | allow.py `read_settings`: truncate the file in the `except` | tests/acceptance/test_allow.py:527 |
| claim tests/acceptance/test_allow.py:520 | non-git repo dir fails and creates nothing | allow.py `main`: `os.makedirs(repo/.claude)` before the git call | tests/acceptance/test_allow.py:532 |
| tests/acceptance/test_allow.py:524 |  | `read_settings` exits 0 on invalid JSON | tests/acceptance/test_allow.py:524 |
| tests/acceptance/test_allow.py:525 |  | message changed to `bad json` | tests/acceptance/test_allow.py:525 |
| tests/acceptance/test_allow.py:527 |  | truncate in the `except` | tests/acceptance/test_allow.py:527 |
| tests/acceptance/test_allow.py:531 |  | allow.py `main`: `root = os.getcwd()` (no git check) | tests/acceptance/test_allow.py:531 |
| tests/acceptance/test_allow.py:532 |  | `os.makedirs(repo/.claude)` before git | tests/acceptance/test_allow.py:532 |
| tests/acceptance/test_allow.py:534 |  | allow.py `ADDING` without `--with-network` | tests/acceptance/test_allow.py:540 |
| claim tests/acceptance/test_allow.py:534 | exits 2 | allow.py `ADDING` without `--with-network` | tests/acceptance/test_allow.py:540 |
| claim tests/acceptance/test_allow.py:534 | writes nothing | allow.py `ADDING` without `--with-run` (prune runs and writes) | tests/acceptance/test_allow.py:543 |
| tests/acceptance/test_allow.py:538 |  | `ADDING` without `--with-run` | tests/acceptance/test_allow.py:540 |
| claim tests/acceptance/test_allow.py:538 | row `--with-run` | `ADDING` without `--with-run` | tests/acceptance/test_allow.py:540 |
| claim tests/acceptance/test_allow.py:538 | row `--with-prs` | `ADDING` without `--with-prs` | tests/acceptance/test_allow.py:540 |
| claim tests/acceptance/test_allow.py:538 | row `--with-merge` | `ADDING` without `--with-merge` | tests/acceptance/test_allow.py:540 |
| claim tests/acceptance/test_allow.py:538 | row `--with-network` | `ADDING` without `--with-network` | tests/acceptance/test_allow.py:540 |
| tests/acceptance/test_allow.py:540 |  | same four | tests/acceptance/test_allow.py:540 |
| tests/acceptance/test_allow.py:541 |  | message `cannot be combined` without the flag | tests/acceptance/test_allow.py:541 |
| tests/acceptance/test_allow.py:543 |  | `ADDING` without `--with-run` (prune runs, file rewritten) | tests/acceptance/test_allow.py:543 |
| tests/acceptance/test_prune_sh_rules_migration.py:96 |  | migration `files`: first file without `--prune` (allow adds rules, stdout/stderr differ at the shared check) | tests/acceptance/test_prune_sh_rules_migration.py:96 |
| tests/acceptance/test_prune_sh_rules_migration.py:109 |  | migration `files`: repo file's flags `[]` (allow adds instead of pruning) | tests/acceptance/test_prune_sh_rules_migration.py:115 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:109 | removes only the stale rule | migration `files`: repo file's flags `[]` (allow adds instead of pruning) | tests/acceptance/test_prune_sh_rules_migration.py:115 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:109 | a rerun changes nothing | migration `pending` all files and allow `if True:` (always rewrites) | tests/acceptance/test_prune_sh_rules_migration.py:120 |
| tests/acceptance/test_prune_sh_rules_migration.py:115 |  | repo flags `[]` | tests/acceptance/test_prune_sh_rules_migration.py:115 |
| tests/acceptance/test_prune_sh_rules_migration.py:117 |  | allow.py `prune`: write only `{"permissions": perms}` | tests/acceptance/test_prune_sh_rules_migration.py:117 |
| tests/acceptance/test_prune_sh_rules_migration.py:120 |  | pending all plus allow always rewrites | tests/acceptance/test_prune_sh_rules_migration.py:120 |
| tests/acceptance/test_prune_sh_rules_migration.py:121 |  | allow.py `write_settings`: re-create `.tmp` | tests/acceptance/test_prune_sh_rules_migration.py:121 |
| tests/acceptance/test_prune_sh_rules_migration.py:123 |  | migration: repo file skipped (`files = []`) | tests/acceptance/test_prune_sh_rules_migration.py:142 |
| tests/acceptance/test_prune_sh_rules_migration.py:132 |  | migration: repo file skipped (`files = []`) | tests/acceptance/test_prune_sh_rules_migration.py:142 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:132 | row both | migration: repo file skipped (`files = []`) | tests/acceptance/test_prune_sh_rules_migration.py:142 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:132 | row user-only | migration: nothing ever pruned (`pending = []`) | tests/acceptance/test_prune_sh_rules_migration.py:146 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:132 | row neither | migration: pending all, no writability check, allow always rewrites (creates the file) | tests/acceptance/test_prune_sh_rules_migration.py:144 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:132 | row foreign | migration `ours` selects any `Bash(bash ` rule AND allow's `STALE_RULE` prunes any scripts dir (the rejected alternative) | tests/acceptance/test_prune_sh_rules_migration.py:148 |
| tests/acceptance/test_prune_sh_rules_migration.py:142 |  | repo file skipped | tests/acceptance/test_prune_sh_rules_migration.py:142 |
| tests/acceptance/test_prune_sh_rules_migration.py:144 |  | pending all, no writability check, allow always rewrites | tests/acceptance/test_prune_sh_rules_migration.py:144 |
| tests/acceptance/test_prune_sh_rules_migration.py:146 |  | `pending = []` | tests/acceptance/test_prune_sh_rules_migration.py:146 |
| tests/acceptance/test_prune_sh_rules_migration.py:148 |  | any-plugin selection plus any-dir prune | tests/acceptance/test_prune_sh_rules_migration.py:148 |
| tests/acceptance/test_prune_sh_rules_migration.py:153 |  | migration: no `raise Exit(3)` after the `blocked` lines | tests/acceptance/test_prune_sh_rules_migration.py:160 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:153 | exits 3 | migration: no `raise Exit(3)` after the `blocked` lines | tests/acceptance/test_prune_sh_rules_migration.py:160 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:153 | before any write | migration: run allow on writable pending files before the check | tests/acceptance/test_prune_sh_rules_migration.py:161 |
| tests/acceptance/test_prune_sh_rules_migration.py:160 |  | no `raise Exit(3)` | tests/acceptance/test_prune_sh_rules_migration.py:160 |
| tests/acceptance/test_prune_sh_rules_migration.py:161 |  | writes before the check | tests/acceptance/test_prune_sh_rules_migration.py:161 |
| tests/acceptance/test_prune_sh_rules_migration.py:164 |  | allow.py `write_settings` always raises | tests/acceptance/test_prune_sh_rules_migration.py:174 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:164 | the owner's command works | allow.py `write_settings` always raises | tests/acceptance/test_prune_sh_rules_migration.py:174 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:164 | a rerun needs no write access | migration: pending all and no writability check (checks the read-only file) | tests/acceptance/test_prune_sh_rules_migration.py:176 |
| tests/acceptance/test_prune_sh_rules_migration.py:171 |  | repo file skipped (printed line missing) | tests/acceptance/test_prune_sh_rules_migration.py:171 |
| tests/acceptance/test_prune_sh_rules_migration.py:174 |  | allow.py `write_settings` always raises | tests/acceptance/test_prune_sh_rules_migration.py:174 |
| tests/acceptance/test_prune_sh_rules_migration.py:179 |  | migration: `pending = []` | tests/acceptance/test_prune_sh_rules_migration.py:185 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:179 | a file with nothing to prune needs no write access | migration: pending all (writability before staleness) | tests/acceptance/test_prune_sh_rules_migration.py:184 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:179 | the stale one is pruned | migration: `pending = []` | tests/acceptance/test_prune_sh_rules_migration.py:185 |
| tests/acceptance/test_prune_sh_rules_migration.py:185 |  | `pending = []` | tests/acceptance/test_prune_sh_rules_migration.py:185 |
| tests/acceptance/test_prune_sh_rules_migration.py:187 |  | migration `normal_shell`: no `shlex.quote` | tests/acceptance/test_prune_sh_rules_migration.py:198 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:187 | one shell command, spaced paths | migration `normal_shell`: no `shlex.quote` | tests/acceptance/test_prune_sh_rules_migration.py:198 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:187 | exit 3 on a failed write | migration: `raise Exit(0)` after the lines | tests/acceptance/test_prune_sh_rules_migration.py:194 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:187 | stderr passed through | migration: drop `sys.stderr.write(done.stderr)` | tests/acceptance/test_prune_sh_rules_migration.py:195 |
| tests/acceptance/test_prune_sh_rules_migration.py:194 |  | `Exit(0)` | tests/acceptance/test_prune_sh_rules_migration.py:194 |
| tests/acceptance/test_prune_sh_rules_migration.py:195 |  | stderr dropped | tests/acceptance/test_prune_sh_rules_migration.py:195 |
| tests/acceptance/test_prune_sh_rules_migration.py:198 |  | no `shlex.quote` | tests/acceptance/test_prune_sh_rules_migration.py:198 |
| tests/acceptance/test_prune_sh_rules_migration.py:203 |  | migration: unreadable files not selected | tests/acceptance/test_prune_sh_rules_migration.py:215 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:203 | stops the run before any write | migration: write the repo file before the user file's plan | tests/acceptance/test_prune_sh_rules_migration.py:217 |
| tests/acceptance/test_prune_sh_rules_migration.py:207 |  | migration: unreadable files not selected | tests/acceptance/test_prune_sh_rules_migration.py:215 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:207 | row not valid JSON | migration: unreadable files not selected | tests/acceptance/test_prune_sh_rules_migration.py:215 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:207 | row allow is a string | same | tests/acceptance/test_prune_sh_rules_migration.py:215 |
| tests/acceptance/test_prune_sh_rules_migration.py:215 |  | unreadable files not selected; print failure ignored | tests/acceptance/test_prune_sh_rules_migration.py:215 |
| tests/acceptance/test_prune_sh_rules_migration.py:216 |  | migration `passed`: drop the message (`Exit(code, "")`) | tests/acceptance/test_prune_sh_rules_migration.py:216 |
| tests/acceptance/test_prune_sh_rules_migration.py:217 |  | repo pruned before the user plan fails | tests/acceptance/test_prune_sh_rules_migration.py:217 |
| tests/acceptance/test_prune_sh_rules_migration.py:219 |  | migration `call`: missing script exits 2 | tests/acceptance/test_prune_sh_rules_migration.py:236 |
| tests/acceptance/test_prune_sh_rules_migration.py:224 |  | migration `passed`: drop the message | tests/acceptance/test_prune_sh_rules_migration.py:234 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:224 | row outside git | migration `passed`: drop the message | tests/acceptance/test_prune_sh_rules_migration.py:234 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:224 | row no allow | migration `call`: message `missing allow` | tests/acceptance/test_prune_sh_rules_migration.py:237 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:224 | row no code-repo | same message change | tests/acceptance/test_prune_sh_rules_migration.py:237 |
| tests/acceptance/test_prune_sh_rules_migration.py:233 |  | migration `passed`: `Exit(0, ...)` | tests/acceptance/test_prune_sh_rules_migration.py:233 |
| tests/acceptance/test_prune_sh_rules_migration.py:234 |  | message dropped | tests/acceptance/test_prune_sh_rules_migration.py:234 |
| tests/acceptance/test_prune_sh_rules_migration.py:236 |  | migration `call`: missing script exits 2 | tests/acceptance/test_prune_sh_rules_migration.py:236 |
| tests/acceptance/test_prune_sh_rules_migration.py:237 |  | message `missing {name}` | tests/acceptance/test_prune_sh_rules_migration.py:237 |
| tests/acceptance/test_prune_sh_rules_migration.py:238 |  | migration `main`: create `<code>/.claude` after resolving the repo | tests/acceptance/test_prune_sh_rules_migration.py:238 |
| tests/acceptance/test_prune_sh_rules_migration.py:239 |  | migration `main`: create `$HOME/.claude` first | tests/acceptance/test_prune_sh_rules_migration.py:239 |
| tests/acceptance/test_prune_sh_rules_migration.py:241 |  | migration `main`: `len(argv) > 1` | tests/acceptance/test_prune_sh_rules_migration.py:247 |
| tests/acceptance/test_prune_sh_rules_migration.py:244 |  | migration `main`: `len(argv) > 1` (zero args crash) | tests/acceptance/test_prune_sh_rules_migration.py:247 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:244 | row 0 args | migration `main`: `len(argv) > 1` (zero args crash) | tests/acceptance/test_prune_sh_rules_migration.py:247 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:244 | row 2 args | migration `main`: `len(argv) < 1` | tests/acceptance/test_prune_sh_rules_migration.py:247 |
| tests/acceptance/test_prune_sh_rules_migration.py:247 |  | `len(argv) > 1` | tests/acceptance/test_prune_sh_rules_migration.py:247 |
| tests/acceptance/test_prune_sh_rules_migration.py:248 |  | usage message without `usage:` | tests/acceptance/test_prune_sh_rules_migration.py:248 |
| tests/acceptance/test_prune_sh_rules_migration.py:252 |  | migration header `# required: yes` | tests/acceptance/test_prune_sh_rules_migration.py:264 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:252 | listed optional by state-version | migration header `# required: yes` | tests/acceptance/test_prune_sh_rules_migration.py:264 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:252 | upgrade-plan runnable | migration header `# unattended: no` | tests/acceptance/test_prune_sh_rules_migration.py:266 |
| tests/acceptance/test_prune_sh_rules_migration.py:256 |  | template `stateVersion: 20` | tests/acceptance/test_prune_sh_rules_migration.py:256 |
| tests/acceptance/test_prune_sh_rules_migration.py:264 |  | `# required: yes` | tests/acceptance/test_prune_sh_rules_migration.py:264 |
| tests/acceptance/test_prune_sh_rules_migration.py:266 |  | `# unattended: no` | tests/acceptance/test_prune_sh_rules_migration.py:266 |

Notes on the table:

- The ticket says a mutation that selects files by a rule for any plugin path fails a case. Alone it cannot: `allow --prune` leaves a foreign rule alone, so selecting such a file is a no-op. The row at `:148` fails only for the two-part rejected alternative (select by any plugin path and prune stale rules under any directory). The first part alone passes.
- In the breaks marked "pending all" the migration's `pending` list is built from every selected file rather than those with a rule to remove.
- Where an item's own failing line is the shared helper at `:96` or the call line, that is the line the frame points at; the item's own assertion lines (`:115`, `:142`, and others) are listed separately.

## Codegen, build, lint

- No codegen or build command is set.
- Lint (`py_compile`, shellcheck skipped note, `test_allow_coverage.py`, `test_load_budget.py`, `scripts/migration-check.py`): zero issues at the first commit. Re-run at the tip: `py_compile` OK, both unittests OK, `migration-check.py` exit 0.
- Unit (`bot/tests`): OK, 66 skipped (no discord.py).

## Invariant check

- State upgrades are never skipped: migration 021 and the `stateVersion` 21 bump land together; `migration-check.py` passes.
- Merging stays gated: `--prune` only removes rules; the migration calls no `gh`.
- Rules agree across agents and Plugin paths stay portable: no prompt file changed.
- No existing test changes an assertion.

## Unverified assumptions added

None. The ticket's three assumptions are the ones relied on. The `chmod`-read-only fake for the sandbox is already listed.

## Defects fixed in code this ticket adds or changes

- `migrations/021-prune-sh-rules.py` `not_writable` first carried the non-directory branch copied from 020. It was unreachable here (a selected file exists), so the branch was deleted rather than left untested.
- A `.tmp` re-creation and a `getsize` guard each have a break test; no other defect was found.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 342fc48b1c3f8f6bcb2db64d1fdfcdf12d194461
