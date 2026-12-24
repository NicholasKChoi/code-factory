# ENG-310 implementer report 9

- Ticket ENG-310 (this pass covers Re-spec 2), branch `eng-310-migration-021-prune`, base `origin/main` (d7f67fa2).
- Tip: `192e98b1048ac60f070404e54f0d086921e0db13`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-310-migration-021-prune`.
- `checkout.py task` reused the checkout at `342fc48b`. The checkout has no `origin/eng-310-migration-021-prune`
  ref, so the own-commit check was skipped (common.md Skips). The tip did not move during the call.
- Re-spec 2 says the branch work at `342fc48b` still stands, so the code is unchanged. Two test-only commits
  were added on top:
  - `ddc8f04e`: the five Re-spec 2 fixes.
  - `192e98b1`: narrows one comment.
- All five Re-spec 2 checklist boxes are ticked in the ticket.

## Files touched

- `tests/acceptance/test_allow.py`:
  - The wrong-type stderr check is now an exact equality on `allow.py: <settings path>: <key> is <value>, not a JSON <kind>; nothing written`, with each row's value and kind given.
  - The `--print` test adds an absent-file run for the repo file (in a fresh git repo, since the scratch code repo already holds `.claude/`) and for `--user`. Each run asserts the directory is absent before and after.
  - The symlink test no longer assigns `done`.
- `tests/acceptance/test_prune_sh_rules_migration.py`:
  - Dropped `World(real=...)`, its branch, its docstring sentence, and `self._printed`.
  - Renamed the another-plugin row to "... it is left byte-identical".
  - Reworked the failed-write test, now `test_a_failed_write_exits_3_with_one_quoted_line_for_it_and_each_later_file` (details under Criterion 7 below).

### Re-spec 2 fixes, item by item

1. Wrong-type stderr: done. I used `assertEqual` on the whole line, not `assertRegex` with `re.escape`. It is strictly stronger: the path, the value text (`[1, 2]`, `"x"`, `{"a": 1}`, `null`) and the kind (`object` or `array`) are all pinned. Under the break that formats `os.path.basename(path)`, it fails at `test_allow.py:522` on all 8 rows. Under the break that prints `str(value)`, it fails on the `"x"`, `{"a": 1}` and `null` rows.
2. `--print` on an absent file: done (`test_allow.py:468-470`).
3. Row rename: done (`test_prune_sh_rules_migration.py:124`).
4. Dead code: done.
5. Criterion 7 and the root-skip condition: confirmed and tightened.
   - The case makes only `<repo file>.tmp` a directory. Before, both `.tmp` paths were directories, so the user file's line could have come from its own failure instead of from being "a later pending file".
   - A directory at `.tmp` makes `open(tmp, "w")` fail even for root, so the test has no root skip and runs both as root and as a normal user.
   - It asserts:
     - exit `3` (`:190`);
     - allow's own `allow.py: <repo file>: cannot write: ` line on stderr (`:191`);
     - the user file left untouched (`:192`);
     - quoted lines `[[python3, allow, --prune, code], [python3, allow, --prune, --user, code]]` with spaced paths (`:195`).
   - It fails under each of these breaks:
     - a migration that exits `0` or `1` after the failure (`:190`);
     - an `allow` that ends in a traceback (its `except OSError` narrowed, `:191`);
     - a migration that drops allow's stderr (`:191`);
     - a migration that goes on to write later files (`:192`);
     - lines left unquoted, or only the failing file's line printed (`:195`).
   - All three permission-bit tests (`:147`, `:158`, `:173`) carry `@unittest.skipIf(IS_ROOT, "root ignores permission bits")`.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_allow.py`: 33 tests, OK.
  - Only `bash <scripts>/<x>.sh` rules whose file is missing are removed; every other entry and key is kept, in order.
  - `--print` writes no file or directory, absent file included.
  - A rerun rewrites nothing and leaves no `.tmp`.
  - Wrong types exit 1 with the exact one-line message and leave the file byte-identical.
  - Invalid JSON and a non-git dir fail before any write.
  - Each adding flag combined with `--prune` exits 2.
- `python3 -m unittest discover -s tests/acceptance -p test_prune_sh_rules_migration.py`: 10 tests, OK. No skips: I am not root.
  - The migration's result and idempotence.
  - Settings-file contents per selection case.
  - Exit 3 before any write.
  - A file with no stale rule needs no write access.
  - The failed-write path.
  - Failures write nothing.
  - The header lines are read.
- These two files are the acceptance spec files I edited. Each ran alone with the single-file form `python3 -m unittest discover -s tests/acceptance -p <file>`. `commands.acceptanceSetup` is empty.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests, OK, 66 skipped (`discord.py` is absent locally; it is a REPO.md Tooling gap).
- I did not run the full acceptance suite on this pass: that run belongs to acceptance-test. The code files are byte-identical to `342fc48b`. Report 5 recorded 158/158 modules at an earlier commit.

## Pre-existing tests edited

None. Both files are new or were added by this branch; `test_allow.py`'s pre-base tests are untouched.

## Doc claims

- `test_prune_sh_rules_migration.py:187`: "A directory at <file>.tmp fails allow's write even for root, whose os.access W_OK check passes."
  - `scripts/allow.py` `write_settings` opens `path + ".tmp"` for writing, which raises `IsADirectoryError` for any user.
  - The migration's `not_writable` uses `os.access(..., os.W_OK)`, which is true for root on a writable filesystem.
- `World` docstring: I deleted its last sentence ("`real` runs the plugin tree itself") and added nothing.

## Pinned outputs

- `test_allow.py:522` pins `allow.py: <settings>: <key> is <value>, not a JSON <kind>; nothing written` per row. The inputs come from the ticket ("The implementer's test pins the text the code prints"):

  | Input | Key | Value | Kind |
  |---|---|---|---|
  | `[1, 2]` | `top level` | `[1, 2]` | `object` |
  | `{"permissions": "x"}` | `permissions` | `"x"` | `object` |
  | `{"permissions": {"allow": {"a": 1}}}` | `permissions.allow` | `{"a": 1}` | `array` |
  | `{"permissions": {"allow": null}}` | `permissions.allow` | `null` | `array` |

## Mutation checks

at 192e98b1048ac60f070404e54f0d086921e0db13 44c134080ae4458a

- **Where the breaks ran.** In the `mutate-ENG-310` scratch, created with `checkout.py scratch ... mutate-ENG-310 eng-310-migration-021-prune eng-310-migration-021-prune` at `ddc8f04e` and removed afterwards.
- **Item list.** The breaks ran at `ddc8f04e`, whose listing (`d1508bd427c5ee25`) has the same items, lines, and text as the one quoted above. `192e98b1` changes only the comment at `:187`, which is not an item.
- **Scratch contents.** The task checkout had no uncommitted changes, so nothing was copied in. No provisioning was needed: stdlib only, no codegen.
- **Tree record.** `tree-record.py` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` before and after; the two match. It ran outside the sandbox because the sandbox's dotfile placeholders are unreadable to `git`.
- **Runner.** A script outside the checkout applied each break in the scratch and ran that one test method. It read the deepest test-file frame of each failure, then ran `git checkout -- <file>` and `git diff --exit-code` before the next break. 88 break runs; each one failed. The last cell is the test-file line that raised.
- **Two failing-line conventions:**
  - Where the line is `:91`, the failure is the `ok` helper's assertion, called from the line given in the cell.
  - `test_allow.py:440` and `test_prune_sh_rules_migration.py:112` fail with a `KeyError` raised by the item's own line, when the dropped key is read.

Rows from `test_allow.py`:

| Item | Claim | Break | Failing line |
|---|---|---|---|
| tests/acceptance/test_allow.py:427 | | allow.py:200 `stale_sh_rule` returns `bool(m)` (drop the isfile test) | tests/acceptance/test_allow.py:436 |
| claim tests/acceptance/test_allow.py:427 | removes only rules whose sh is gone | allow.py:200 `return bool(m)` | tests/acceptance/test_allow.py:436 |
| claim tests/acceptance/test_allow.py:427 | keeps the rest in order | allow.py:220 kept list written reversed (`[::-1]`) | tests/acceptance/test_allow.py:439 |
| tests/acceptance/test_allow.py:435 | | allow.py:214 no `isinstance(r, str)` before matching (the non-string entry crashes) | tests/acceptance/test_allow.py:435 |
| tests/acceptance/test_allow.py:436 | | allow.py:224 removed rules printed without the two-space indent | tests/acceptance/test_allow.py:436 |
| tests/acceptance/test_allow.py:439 | | allow.py:220 kept list reversed | tests/acceptance/test_allow.py:439 |
| tests/acceptance/test_allow.py:440 | | allow.py:221 `write_settings(path, {"permissions": perms})` (other keys dropped) | tests/acceptance/test_allow.py:440 |
| tests/acceptance/test_allow.py:442 | | allow.py:200 `return bool(m)` | tests/acceptance/test_allow.py:446 |
| claim tests/acceptance/test_allow.py:442 | pruned only while its sh is missing | allow.py:200 `return bool(m)` (a live rule is removed) | tests/acceptance/test_allow.py:446 |
| tests/acceptance/test_allow.py:446 | | allow.py:200 `return bool(m)` | tests/acceptance/test_allow.py:446 |
| tests/acceptance/test_allow.py:448 | | allow.py:224 no indent on rule lines | tests/acceptance/test_allow.py:448 |
| tests/acceptance/test_allow.py:449 | | allow.py:219 `if removed:` to `if False:` (count printed, nothing written) | tests/acceptance/test_allow.py:449 |
| tests/acceptance/test_allow.py:451 | | allow.py:70 `STALE_RULE` built on `os.path.realpath(SCRIPTS)` | tests/acceptance/test_allow.py:458 |
| claim tests/acceptance/test_allow.py:451 | rules naming a symlinked scripts dir are the ones removed | rejected alternative: allow.py:70 resolves the dir with `realpath` | tests/acceptance/test_allow.py:458 |
| tests/acceptance/test_allow.py:458 | | allow.py:70 realpath | tests/acceptance/test_allow.py:458 |
| tests/acceptance/test_allow.py:460 | | allow.py:70 lookahead `(?= )` (a bare rule is not matched) | tests/acceptance/test_allow.py:475 |
| claim tests/acceptance/test_allow.py:460 | lists exactly the removed rules | allow.py:70 `(?= )` (bare rule not listed) | tests/acceptance/test_allow.py:475 |
| claim tests/acceptance/test_allow.py:460 | writes nothing (no directory) | allow.py:215 `os.makedirs(dirname(path))` at the top of the print branch | tests/acceptance/test_allow.py:470 |
| claim tests/acceptance/test_allow.py:460 | writes nothing (no file) | allow.py:215 print branch calls `write_settings` when it would remove rules | tests/acceptance/test_allow.py:477 |
| tests/acceptance/test_allow.py:467 | | allow.py:70 `(?= )` (both rows fail) | tests/acceptance/test_allow.py:475 |
| claim tests/acceptance/test_allow.py:467 | row `flags=()` | allow.py:230 repo path `settings.json` instead of `settings.local.json` (only the `()` row fails) | tests/acceptance/test_allow.py:475 |
| claim tests/acceptance/test_allow.py:467 | row `flags=('--user',)` | allow.py:228 `--user` ignored (only the `--user` row fails) | tests/acceptance/test_allow.py:475 |
| tests/acceptance/test_allow.py:468 | | allow.py:215 print branch creates `$HOME/.claude` (the repo-row print creates the dir the `--user` row asserts absent) | tests/acceptance/test_allow.py:468 |
| tests/acceptance/test_allow.py:469 | | allow.py:215 print branch exits 1 when the settings file is absent | tests/acceptance/test_allow.py:469 |
| tests/acceptance/test_allow.py:470 | | allow.py:215 `os.makedirs(dirname(path))` in the print branch | tests/acceptance/test_allow.py:470 |
| tests/acceptance/test_allow.py:475 | | allow.py:70 `(?= )` | tests/acceptance/test_allow.py:475 |
| tests/acceptance/test_allow.py:477 | | allow.py:215 print branch writes when it would remove rules | tests/acceptance/test_allow.py:477 |
| tests/acceptance/test_allow.py:479 | | allow.py:222 count printed as `len(allow)` | tests/acceptance/test_allow.py:479 |
| tests/acceptance/test_allow.py:480 | | allow.py:219 `if False:` (no write) | tests/acceptance/test_allow.py:480 |
| tests/acceptance/test_allow.py:482 | | allow.py:228 `--user` ignored | tests/acceptance/test_allow.py:486 |
| claim tests/acceptance/test_allow.py:482 | acts on the home settings | allow.py:228 `--user` ignored | tests/acceptance/test_allow.py:486 |
| claim tests/acceptance/test_allow.py:482 | only | allow.py:245 `--user` also prunes the repo file | tests/acceptance/test_allow.py:487 |
| tests/acceptance/test_allow.py:486 | | allow.py:228 `--user` ignored | tests/acceptance/test_allow.py:486 |
| tests/acceptance/test_allow.py:487 | | allow.py:245 `--user` also prunes the repo file | tests/acceptance/test_allow.py:487 |
| tests/acceptance/test_allow.py:489 | | allow.py:219 `if True:` (always rewrite) | tests/acceptance/test_allow.py:498 |
| claim tests/acceptance/test_allow.py:489 | removes nothing | allow.py:219 `if False:` (first run leaves the rule, the rerun reports 1) | tests/acceptance/test_allow.py:496 |
| claim tests/acceptance/test_allow.py:489 | rewrites nothing | allow.py:219 `if True:` | tests/acceptance/test_allow.py:498 |
| claim tests/acceptance/test_allow.py:489 | leaves no tmp | allow.py:172 re-create `.tmp` after `os.replace` | tests/acceptance/test_allow.py:499 |
| tests/acceptance/test_allow.py:496 | | allow.py:219 `if False:` | tests/acceptance/test_allow.py:496 |
| tests/acceptance/test_allow.py:498 | | allow.py:219 `if True:` | tests/acceptance/test_allow.py:498 |
| tests/acceptance/test_allow.py:499 | | allow.py:172 `.tmp` re-created | tests/acceptance/test_allow.py:499 |
| tests/acceptance/test_allow.py:501 | | allow.py:219 `if True:` (absent file created) | tests/acceptance/test_allow.py:504 |
| claim tests/acceptance/test_allow.py:501 | an absent file is not created | allow.py:219 `if True:` | tests/acceptance/test_allow.py:504 |
| claim tests/acceptance/test_allow.py:501 | (absent) its directory is not created | allow.py:211 `os.makedirs(dirname(path))` before reading | tests/acceptance/test_allow.py:505 |
| claim tests/acceptance/test_allow.py:501 | an empty file is not rewritten | allow.py:219 `if removed or os.path.exists(path):` | tests/acceptance/test_allow.py:510 |
| tests/acceptance/test_allow.py:504 | | allow.py:219 `if True:` | tests/acceptance/test_allow.py:504 |
| tests/acceptance/test_allow.py:505 | | allow.py:211 `os.makedirs` before reading | tests/acceptance/test_allow.py:505 |
| tests/acceptance/test_allow.py:508 | | allow.py:146 drop the `getsize` guard (empty file is invalid JSON) | tests/acceptance/test_allow.py:508 |
| tests/acceptance/test_allow.py:510 | | allow.py:219 `if removed or os.path.exists(path):` | tests/acceptance/test_allow.py:510 |
| tests/acceptance/test_allow.py:512 | | allow.py:213 no `permissions.allow` `require` | tests/acceptance/test_allow.py:521 |
| claim tests/acceptance/test_allow.py:512 | exit 1 | allow.py:213 no `permissions.allow` `require` (dict rows exit 0) | tests/acceptance/test_allow.py:521 |
| claim tests/acceptance/test_allow.py:512 | one stderr line | allow.py:205 message names `os.path.basename(path)` (all 8 rows) | tests/acceptance/test_allow.py:522 |
| claim tests/acceptance/test_allow.py:512 | leave the file | allow.py:204 `require` writes `{}` to the file before raising | tests/acceptance/test_allow.py:525 |
| tests/acceptance/test_allow.py:518 | | allow.py:211 no top-level `require` (traceback) | tests/acceptance/test_allow.py:522 |
| claim tests/acceptance/test_allow.py:518 | row top level | allow.py:211 no top-level `require` | tests/acceptance/test_allow.py:522 |
| claim tests/acceptance/test_allow.py:518 | row permissions | allow.py:212 no `permissions` `require` | tests/acceptance/test_allow.py:522 |
| claim tests/acceptance/test_allow.py:518 | row allow object | allow.py:213 no `permissions.allow` `require` (exit 0) | tests/acceptance/test_allow.py:521 |
| claim tests/acceptance/test_allow.py:518 | row allow null | allow.py:213 no `permissions.allow` `require` (traceback) | tests/acceptance/test_allow.py:522 |
| claim tests/acceptance/test_allow.py:518 | rows with `--print` | allow.py:245 `--print` swallows the `Exit` (exit 0) | tests/acceptance/test_allow.py:521 |
| claim tests/acceptance/test_allow.py:518 | each row's value text | allow.py:205 `{value}` instead of `json.dumps(value)[:40]` (rows `"x"`, `{"a": 1}`, `null` fail) | tests/acceptance/test_allow.py:522 |
| claim tests/acceptance/test_allow.py:518 | each row's kind | allow.py:206 kind always `object` (`permissions.allow` rows fail) | tests/acceptance/test_allow.py:522 |
| tests/acceptance/test_allow.py:521 | | allow.py:213 no `permissions.allow` `require` | tests/acceptance/test_allow.py:521 |
| tests/acceptance/test_allow.py:522 | | allow.py:205 `basename(path)` in the message | tests/acceptance/test_allow.py:522 |
| tests/acceptance/test_allow.py:525 | | allow.py:204 `require` writes `{}` first | tests/acceptance/test_allow.py:525 |
| tests/acceptance/test_allow.py:527 | | allow.py:150 truncate the file in the invalid-JSON `except` | tests/acceptance/test_allow.py:534 |
| claim tests/acceptance/test_allow.py:527 | invalid json fails before any write | allow.py:150 truncate in the `except` | tests/acceptance/test_allow.py:534 |
| claim tests/acceptance/test_allow.py:527 | a non-git repo dir fails before any write | allow.py:242 `os.makedirs(".claude")` before the git call | tests/acceptance/test_allow.py:539 |
| tests/acceptance/test_allow.py:531 | | allow.py:151 invalid JSON raises `Exit(0, ...)` | tests/acceptance/test_allow.py:531 |
| tests/acceptance/test_allow.py:532 | | allow.py:151 message `bad json` | tests/acceptance/test_allow.py:532 |
| tests/acceptance/test_allow.py:534 | | allow.py:150 truncate in the `except` | tests/acceptance/test_allow.py:534 |
| tests/acceptance/test_allow.py:538 | | allow.py:243 `root = os.getcwd()` (no git check) | tests/acceptance/test_allow.py:538 |
| tests/acceptance/test_allow.py:539 | | allow.py:242 `os.makedirs(".claude")` before git | tests/acceptance/test_allow.py:539 |
| tests/acceptance/test_allow.py:541 | | allow.py:72 `ADDING` without `--with-run` | tests/acceptance/test_allow.py:547 |
| claim tests/acceptance/test_allow.py:541 | exits 2 | allow.py:72 `ADDING` without `--with-network` | tests/acceptance/test_allow.py:547 |
| claim tests/acceptance/test_allow.py:541 | writes nothing | allow.py:238 write `{}` to the repo settings before raising `Exit(2)` | tests/acceptance/test_allow.py:550 |
| tests/acceptance/test_allow.py:545 | | allow.py:72 `ADDING` without `--with-run` | tests/acceptance/test_allow.py:547 |
| claim tests/acceptance/test_allow.py:545 | row `--with-run` | allow.py:72 `ADDING` without `--with-run` (fails in that row) | tests/acceptance/test_allow.py:547 |
| claim tests/acceptance/test_allow.py:545 | row `--with-prs` | allow.py:72 `ADDING` without `--with-prs` (fails in that row) | tests/acceptance/test_allow.py:547 |
| claim tests/acceptance/test_allow.py:545 | row `--with-merge` | allow.py:72 `ADDING` without `--with-merge` (fails in that row) | tests/acceptance/test_allow.py:547 |
| claim tests/acceptance/test_allow.py:545 | row `--with-network` | allow.py:72 `ADDING` without `--with-network` (fails in that row) | tests/acceptance/test_allow.py:547 |
| tests/acceptance/test_allow.py:547 | | allow.py:72 `ADDING` without `--with-run` | tests/acceptance/test_allow.py:547 |
| tests/acceptance/test_allow.py:548 | | allow.py:238 message names no flag | tests/acceptance/test_allow.py:548 |
| tests/acceptance/test_allow.py:550 | | allow.py:238 write `{}` before `Exit(2)` | tests/acceptance/test_allow.py:550 |

Rows from `test_prune_sh_rules_migration.py`:

| Item | Claim | Break | Failing line |
|---|---|---|---|
| tests/acceptance/test_prune_sh_rules_migration.py:91 | | 021:`__main__` prints `done` after `main` | tests/acceptance/test_prune_sh_rules_migration.py:91 |
| tests/acceptance/test_prune_sh_rules_migration.py:104 | | 021 `main`: repo file run with flags `[]` (allow without `--prune`) | tests/acceptance/test_prune_sh_rules_migration.py:110 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:104 | only the rule for a missing sh is removed | allow.py:200 `return bool(m)` (the live `.sh` rule goes too) | tests/acceptance/test_prune_sh_rules_migration.py:110 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:104 | a rerun changes nothing | 021 `pending` takes every selected file, plus allow.py:219 `if True:` | tests/acceptance/test_prune_sh_rules_migration.py:115 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:104 | criterion 5: allow run without `--prune` fails a case | 021 repo flags `[]` | tests/acceptance/test_prune_sh_rules_migration.py:110 |
| tests/acceptance/test_prune_sh_rules_migration.py:110 | | 021 repo flags `[]` | tests/acceptance/test_prune_sh_rules_migration.py:110 |
| tests/acceptance/test_prune_sh_rules_migration.py:112 | | allow.py:221 writes only `{"permissions": perms}` | tests/acceptance/test_prune_sh_rules_migration.py:112 |
| tests/acceptance/test_prune_sh_rules_migration.py:115 | | 021 `pending` all plus allow always rewrites | tests/acceptance/test_prune_sh_rules_migration.py:115 |
| tests/acceptance/test_prune_sh_rules_migration.py:116 | | allow.py:172 `.tmp` re-created | tests/acceptance/test_prune_sh_rules_migration.py:116 |
| tests/acceptance/test_prune_sh_rules_migration.py:118 | | 021 `selected` reads only `read[1:]` (repo file never selected beside the user file) | tests/acceptance/test_prune_sh_rules_migration.py:137 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:118 | settings file selection (contents per case) | 021 `selected` from `read[1:]` | tests/acceptance/test_prune_sh_rules_migration.py:137 |
| tests/acceptance/test_prune_sh_rules_migration.py:127 | | 021 `selected` from `read[1:]` | tests/acceptance/test_prune_sh_rules_migration.py:137 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:127 | row both files: both are pruned | 021 `selected` from `read[1:]` | tests/acceptance/test_prune_sh_rules_migration.py:137 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:127 | row only the user file: repo file not created | 021 `pending = []` (fails in that row) | tests/acceptance/test_prune_sh_rules_migration.py:141 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:127 | row neither: nothing is created | 021 `pending` all, `blocked = []`, and allow.py:219 `if True:` (absent repo file created) | tests/acceptance/test_prune_sh_rules_migration.py:139 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:127 | row another plugin's rule: left byte-identical | rejected alternative: 021 `ours` selects any `Bash(bash `/`Bash(python3 ` rule AND allow.py:70 `STALE_RULE` matches `.sh` under any directory | tests/acceptance/test_prune_sh_rules_migration.py:143 |
| tests/acceptance/test_prune_sh_rules_migration.py:137 | | 021 `selected` from `read[1:]` | tests/acceptance/test_prune_sh_rules_migration.py:137 |
| tests/acceptance/test_prune_sh_rules_migration.py:139 | | 021 pending all, `blocked = []`, allow always rewrites | tests/acceptance/test_prune_sh_rules_migration.py:139 |
| tests/acceptance/test_prune_sh_rules_migration.py:141 | | 021 `pending = []` | tests/acceptance/test_prune_sh_rules_migration.py:141 |
| tests/acceptance/test_prune_sh_rules_migration.py:143 | | 021 any-plugin `ours` plus allow any-dir `STALE_RULE` | tests/acceptance/test_prune_sh_rules_migration.py:143 |
| tests/acceptance/test_prune_sh_rules_migration.py:148 | | 021 no `raise Exit(3)` after the `blocked` lines | tests/acceptance/test_prune_sh_rules_migration.py:155 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:148 | a read-only file exits 3 | 021 no `raise Exit(3)` after the `blocked` lines | tests/acceptance/test_prune_sh_rules_migration.py:155 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:148 | before any write | 021 writes each writable pending file before the check | tests/acceptance/test_prune_sh_rules_migration.py:156 |
| tests/acceptance/test_prune_sh_rules_migration.py:155 | | 021 `normal_shell` drops `--prune` (`*flags[1:]`) | tests/acceptance/test_prune_sh_rules_migration.py:155 |
| tests/acceptance/test_prune_sh_rules_migration.py:156 | | 021 writes before the check | tests/acceptance/test_prune_sh_rules_migration.py:156 |
| tests/acceptance/test_prune_sh_rules_migration.py:159 | | allow.py:166 `write_settings` always raises | tests/acceptance/test_prune_sh_rules_migration.py:169 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:159 | after the owner ran the command | allow.py:166 `write_settings` always raises (the printed command fails) | tests/acceptance/test_prune_sh_rules_migration.py:169 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:159 | a rerun needs no write access | rejected alternative: 021 `pending` takes every selected file (writability before staleness) | tests/acceptance/test_prune_sh_rules_migration.py:91 (`self.ok` called at :170) |
| tests/acceptance/test_prune_sh_rules_migration.py:166 | | 021 `normal_shell` drops `--prune` | tests/acceptance/test_prune_sh_rules_migration.py:166 |
| tests/acceptance/test_prune_sh_rules_migration.py:169 | | allow.py:166 `write_settings` always raises | tests/acceptance/test_prune_sh_rules_migration.py:169 |
| tests/acceptance/test_prune_sh_rules_migration.py:174 | | 021 `pending = []` | tests/acceptance/test_prune_sh_rules_migration.py:180 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:174 | a file with nothing to prune needs no write access | 021 `pending` takes every selected file | tests/acceptance/test_prune_sh_rules_migration.py:91 (`self.ok` called at :179) |
| claim tests/acceptance/test_prune_sh_rules_migration.py:174 | beside a stale one (which is pruned) | 021 `pending = []` | tests/acceptance/test_prune_sh_rules_migration.py:180 |
| tests/acceptance/test_prune_sh_rules_migration.py:180 | | 021 `pending = []` | tests/acceptance/test_prune_sh_rules_migration.py:180 |
| tests/acceptance/test_prune_sh_rules_migration.py:182 | | 021 write-failure path raises `Exit(0)` | tests/acceptance/test_prune_sh_rules_migration.py:190 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:182 | a failed write exits 3 | 021 write-failure path raises `Exit(1)` | tests/acceptance/test_prune_sh_rules_migration.py:190 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:182 | (criterion 7) a write ending in a traceback fails | allow.py:173 `except KeyError` (the `IsADirectoryError` escapes as a traceback) | tests/acceptance/test_prune_sh_rules_migration.py:191 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:182 | one quoted line for it | 021 `normal_shell` without `shlex.quote(code)` | tests/acceptance/test_prune_sh_rules_migration.py:195 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:182 | and each later file | 021 lines for `pending[i:i + 1]` only | tests/acceptance/test_prune_sh_rules_migration.py:195 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:182 | later files are left for the owner, not written | rejected alternative: 021 goes on to later files, prints a line per failing file, exit 3 at the end | tests/acceptance/test_prune_sh_rules_migration.py:192 |
| tests/acceptance/test_prune_sh_rules_migration.py:190 | | 021 write-failure `Exit(0)` | tests/acceptance/test_prune_sh_rules_migration.py:190 |
| tests/acceptance/test_prune_sh_rules_migration.py:191 | | 021 drops `sys.stderr.write(done.stderr)` | tests/acceptance/test_prune_sh_rules_migration.py:191 |
| tests/acceptance/test_prune_sh_rules_migration.py:192 | | 021 continues to later files | tests/acceptance/test_prune_sh_rules_migration.py:192 |
| tests/acceptance/test_prune_sh_rules_migration.py:195 | | 021 no `shlex.quote(code)` | tests/acceptance/test_prune_sh_rules_migration.py:195 |
| tests/acceptance/test_prune_sh_rules_migration.py:200 | | 021 unreadable files not selected (`is not UNREADABLE and ours`) | tests/acceptance/test_prune_sh_rules_migration.py:212 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:200 | stops the run before any write | 021 writes the repo file during its plan, before the user file's plan fails | tests/acceptance/test_prune_sh_rules_migration.py:214 |
| tests/acceptance/test_prune_sh_rules_migration.py:204 | | 021 unreadable files not selected | tests/acceptance/test_prune_sh_rules_migration.py:212 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:204 | row not valid JSON | 021 unreadable files not selected | tests/acceptance/test_prune_sh_rules_migration.py:212 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:204 | row permissions.allow is a string | 021 unreadable files not selected | tests/acceptance/test_prune_sh_rules_migration.py:212 |
| tests/acceptance/test_prune_sh_rules_migration.py:212 | | 021 unreadable files not selected | tests/acceptance/test_prune_sh_rules_migration.py:212 |
| tests/acceptance/test_prune_sh_rules_migration.py:213 | | 021 `passed` raises with an empty message | tests/acceptance/test_prune_sh_rules_migration.py:213 |
| tests/acceptance/test_prune_sh_rules_migration.py:214 | | 021 writes the repo file during its plan | tests/acceptance/test_prune_sh_rules_migration.py:214 |
| tests/acceptance/test_prune_sh_rules_migration.py:216 | | 021 `main` creates `<code>/.claude` after resolving the repo | tests/acceptance/test_prune_sh_rules_migration.py:235 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:216 | an unresolvable code repo writes nothing | 021 `main` creates `$HOME/.claude` before resolving | tests/acceptance/test_prune_sh_rules_migration.py:236 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:216 | a missing script writes nothing | 021 `main` creates `<code>/.claude` after resolving | tests/acceptance/test_prune_sh_rules_migration.py:235 |
| tests/acceptance/test_prune_sh_rules_migration.py:221 | | 021 `passed` raises with an empty message | tests/acceptance/test_prune_sh_rules_migration.py:231 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:221 | row state dir outside any git repo | 021 `passed` raises `Exit(0, ...)` (fails in that row) | tests/acceptance/test_prune_sh_rules_migration.py:230 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:221 | row no allow script | 021 `call` treats a missing `allow` as an empty run (fails in that row) | tests/acceptance/test_prune_sh_rules_migration.py:230 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:221 | row no code-repo script | 021 `call` message `missing <name>` (fails in that row) | tests/acceptance/test_prune_sh_rules_migration.py:234 |
| tests/acceptance/test_prune_sh_rules_migration.py:230 | | 021 `passed` raises `Exit(0, ...)` | tests/acceptance/test_prune_sh_rules_migration.py:230 |
| tests/acceptance/test_prune_sh_rules_migration.py:231 | | 021 `passed` empty message | tests/acceptance/test_prune_sh_rules_migration.py:231 |
| tests/acceptance/test_prune_sh_rules_migration.py:233 | | 021 `call` missing script raises `Exit(2, ...)` | tests/acceptance/test_prune_sh_rules_migration.py:233 |
| tests/acceptance/test_prune_sh_rules_migration.py:234 | | 021 `call` message `missing <name>` | tests/acceptance/test_prune_sh_rules_migration.py:234 |
| tests/acceptance/test_prune_sh_rules_migration.py:235 | | 021 creates `<code>/.claude` | tests/acceptance/test_prune_sh_rules_migration.py:235 |
| tests/acceptance/test_prune_sh_rules_migration.py:236 | | 021 creates `$HOME/.claude` first | tests/acceptance/test_prune_sh_rules_migration.py:236 |
| tests/acceptance/test_prune_sh_rules_migration.py:238 | | 021 `main`: `len(argv) > 1` | tests/acceptance/test_prune_sh_rules_migration.py:244 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:238 | wrong argument count exits 2 | 021 `main`: `len(argv) > 1` (zero args crash with 1) | tests/acceptance/test_prune_sh_rules_migration.py:244 |
| tests/acceptance/test_prune_sh_rules_migration.py:241 | | 021 `main`: `len(argv) > 1` | tests/acceptance/test_prune_sh_rules_migration.py:244 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:241 | row 0 args | 021 `main`: `len(argv) > 1` (fails in row `[0]`) | tests/acceptance/test_prune_sh_rules_migration.py:244 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:241 | row 2 args | 021 `main`: `len(argv) < 1` (fails in row `[2]`) | tests/acceptance/test_prune_sh_rules_migration.py:244 |
| tests/acceptance/test_prune_sh_rules_migration.py:244 | | 021 `len(argv) > 1` | tests/acceptance/test_prune_sh_rules_migration.py:244 |
| tests/acceptance/test_prune_sh_rules_migration.py:245 | | 021 usage text without `usage:` | tests/acceptance/test_prune_sh_rules_migration.py:245 |
| tests/acceptance/test_prune_sh_rules_migration.py:249 | | 021 header `# required: yes` | tests/acceptance/test_prune_sh_rules_migration.py:261 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:249 | state-version lists it as optional | 021 header `# required: yes` | tests/acceptance/test_prune_sh_rules_migration.py:261 |
| claim tests/acceptance/test_prune_sh_rules_migration.py:249 | upgrade-plan as runnable | 021 header `# unattended: no` | tests/acceptance/test_prune_sh_rules_migration.py:263 |
| tests/acceptance/test_prune_sh_rules_migration.py:253 | | templates/REPO.md `stateVersion: 20` | tests/acceptance/test_prune_sh_rules_migration.py:253 |
| tests/acceptance/test_prune_sh_rules_migration.py:261 | | 021 header `# required: yes` | tests/acceptance/test_prune_sh_rules_migration.py:261 |
| tests/acceptance/test_prune_sh_rules_migration.py:263 | | 021 header `# unattended: no` | tests/acceptance/test_prune_sh_rules_migration.py:263 |

Notes:

- **Criterion 5's selection mutation** is the two-part break Re-spec 2 names: select by any plugin path, and prune `.sh` rules under any directory. It fails the another-plugin row at `:143`.
- **Criterion 6's writability-before-staleness mutation** fails the rerun at `:91`, through `self.ok` at `:170`.
- **Breaks on report 5's items.** Report 5's rows are superseded by this table: every current item has a row here, and each break was re-run against the new lines.

## Codegen, build, lint

- `codegen` and `build`: not set.
- `commands.lint` at `ddc8f04e`: exit 0. It covers `bash -n`, `py_compile`, shellcheck (present), `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK) and `migration-check.py`. At `192e98b1`, which changes one comment, `py_compile` of the changed file is OK and its module passes (10 OK).
- `git diff --stat origin/main` names only the ticket's five files. No tool made a stray change.

## Invariant check

- **State upgrades are never skipped:** upheld. 021 and `stateVersion: 21` are unchanged on the branch, and `migration-check.py` exits 0.
- **Merging stays gated:** upheld. No `gh` call anywhere; `--prune` only removes rules.
- **Rules agree across agents, and plugin paths stay portable:** upheld. No prompt file changed.
- **Existing tests:** no pre-existing assertion changed.

## Unverified assumptions added

None. Re-spec 2 already corrected the read-only-path assumption. The failed-write case relies on a directory at `<file>.tmp` failing `open(..., "w")` for any user. That is real filesystem behavior, exercised by the test and not faked.

## Defects fixed in code this ticket adds or changes

None in production code. In the tests:

- The failed-write case made both `.tmp` paths directories. That let a migration that printed lines only for failing files pass. Only the repo file's `.tmp` is now a directory, and the user file is asserted unchanged (`:192`).

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 192e98b1048ac60f070404e54f0d086921e0db13
