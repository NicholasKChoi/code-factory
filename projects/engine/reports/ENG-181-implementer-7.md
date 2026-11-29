# ENG-181 implementer report (Rework 1)

- Ticket: ENG-181 (Bug, risk high). Corrective pass on `## Rework 1`.
- Branch: `eng-181-requirechecks-unrun-workflow`
- Tip: `44e01f423f4719fdd790a38d8528a913a6e258b2`; the previous tip was 8553e39.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-181-requirechecks-unrun-workflow`
- Base: `origin/main`. The branch sits on 8c7cd80, which is also the merge-base.
- checkout.sh `task` reused the checkout and left the tip unchanged. The checkout had no `origin/<branch>` ref, so the own-commit check was skipped, as common.md allows.

## What this pass did

I made exactly the one Required fix and ticked its box in the ticket.

- `scripts/required-checks.sh` `block()`: when the line that ends the block (non-blank, indent at most 2 spaces) starts with `-` after `lstrip()`, the script now calls `fail(line.strip())` and exits 5. Before, it hit `break` and read the list as empty.
  - This covers a `- ci` item at the key's own indent.
  - It also covers a tab-indented item: the indent count only counts spaces, so a tab-indented line counts as indent 0.
- Header (the bare-key lines): now says a `- ` item indented two spaces or less, by spaces or a tab, is a config error.
- `tests/acceptance/test_required_checks.py` `test_malformed_values_exit_the_config_code`: added the two rows verbatim from the fix:
  - `("block item at the key's indent", repo_md("  requiredChecks:\n  - ci\n"), "- ci")`
  - `("tab-indented block item", repo_md("  requiredChecks:\n\t- ci\n"), "- ci")`

## Files touched (this pass)

- `scripts/required-checks.sh`: a block item at shallow indent is now a config error, and the header says so.
- `tests/acceptance/test_required_checks.py`: two new malformed rows.

The full branch file list is unchanged from report ENG-181-implementer-5.

## Tests run

- Ran `python3 -m unittest discover -s tests/acceptance -p test_required_checks.py -v` under `timeout 300`: 3 tests, OK. `commands.acceptanceSetup` is empty. This is the only acceptance spec file this pass edited.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK, 36 skipped (discord.py is not installed locally, per Tooling gaps).
- Invariant encoded: a malformed `requiredChecks` fails closed (exit 5, no name printed, stderr names the key and the value). It is never read as the empty list.

## Pre-existing tests edited

None. `test_required_checks.py` is new on this branch, and the two rows are the ones the Rework fix specifies.

## Doc claims

- `scripts/required-checks.sh` header: "a `- ` item indented two spaces or less, by spaces or a tab, is a config error".
  - Made true by `block()`. `indent` counts only leading spaces (`line.lstrip(" ")`), so a tab-led line has indent 0. Then `if indent <= 2: if line.lstrip().startswith("-"): fail(line.strip())`.
  - The `tab-indented block item` and `block item at the key's indent` rows exit 5.

## Pinned outputs

None.

## Bug regression at base

This pass does not change the regression test. The record in report ENG-181-implementer-5 still stands:
- base 8c7cd80;
- `test_ci_wait.py:102`, row "only a passing vercel check", fails `0 != 124` at base;
- `test_checks_evidence.py:179` fails `0 != 124` at base.

## Mutation checks

- **Where:** scratch `mutate-ENG-181`, created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-181 eng-181-requirechecks-unrun-workflow eng-181-requirechecks-unrun-workflow` at 44e01f4, then removed with `checkout.sh remove` (exit 0).
- **Tree record:** `tree-record.sh` on the task checkout, before creating the scratch and after removing it, printed the same output both times: an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The two match.
- **Provisioning:** none. The repo is stdlib Python and bash, with no lockfile install, codegen, or acceptanceSetup.
- **How it ran:** driver `/tmp/implementer-ENG-181/mutate.py`, break list `/tmp/implementer-ENG-181/muts7.py`, log `/tmp/implementer-ENG-181/run7.log`.
  - The break list reran every `rc-*` break from the earlier pass against the new tip, plus three new breaks.
  - Each break was applied, its test run, the file reset with `git checkout --`, and the scratch confirmed clean before the next break.
  - All 32 breaks failed their test.
- **Scope of the table:** this pass changed only `scripts/required-checks.sh` and `tests/acceptance/test_required_checks.py`.
  - The rows for those two files below are fresh. RC means `scripts/required-checks.sh`; its line numbers are at tip 44e01f4.
  - Every other item `mutation-items.sh <checkout> origin/main` prints (`test_checks_evidence.py`, `test_ci_wait.py`, `test_required_checks_migration.py`, `test_pass_driver_migration.py`, `test_run_pass.py`) is in a file unchanged since 8553e39. Their rows in report ENG-181-implementer-5's table still stand.
  - One adjustment to those old rows: the RC line numbers they cite move down by 2 past the header (old line 11), and by 4 past `block()`'s indent check (old line 82).

| Item | Break (file:line, change) | Fails at | Stated-choice alternative |
|---|---|---|---|
| test_required_checks.py:36 test | RC:121 final `return ["x"]` | :57 [absent key] | |
| test_required_checks.py:54 row absent key | RC:121 final `return ["x"]` | :57 | |
| test_required_checks.py:54 row absent autoMerge block | RC:110 `return ["x"]` | :57 | |
| test_required_checks.py:54 row empty flow list | RC:59 `return ["x"]` | :57 | |
| test_required_checks.py:54 row bare key with no items | RC:121 always `flow(value)` | :56 | |
| test_required_checks.py:54 row flow list with a quoted name | RC:65 quote tracking off | :56 | |
| test_required_checks.py:54 row block list | RC:89 comment-only line not skipped | :56 | |
| test_required_checks.py:54 row trailing comments | RC:42 `strip_comment` returns `text.strip()` | :56 | |
| test_required_checks.py:54 row block list item comment | RC:88 `text = line.strip()` | :56 | |
| test_required_checks.py:54 row a requiredChecks line outside autoMerge | RC:116 `break` → `pass` | :57 | |
| test_required_checks.py:56 | RC:121 always `flow(value)` | :56 | |
| test_required_checks.py:57 | RC:121 final `return ["x"]` | :57 | |
| test_required_checks.py:58 | RC:125 a stderr note on success | :58 | |
| test_required_checks.py:60 test | RC:36 `fail()` exits 0 silently | :81 | malformed read as empty list |
| test_required_checks.py:79 row scalar | RC:56 scalar read as one name | :81 | scalar read as a name |
| test_required_checks.py:79 row quoted scalar | RC:56 scalar read as one name | :81 | |
| test_required_checks.py:79 row unclosed bracket | RC:56 drop `endswith("]")` | :81 | |
| test_required_checks.py:79 row unclosed quote | RC:72 auto-close the open quote | :81 | tolerant parse |
| test_required_checks.py:79 row empty flow item | RC:75 skip empty items | :81 | |
| test_required_checks.py:79 row empty quoted item | RC:48 drop `inner.strip()` | :81 | |
| test_required_checks.py:79 row empty block item | RC:94 skip empty block items | :81 | |
| test_required_checks.py:79 row nested flow item | RC:32 PLAIN allows brackets | :81 | |
| test_required_checks.py:79 row map | RC:56 non-list returns `[]` | :81 | malformed read as empty list |
| test_required_checks.py:79 row block map item | RC:92 non-item line skipped | :81 | |
| test_required_checks.py:79 row block item at the key's indent (new) | RC:84-86 guard reverted to a plain `break` | :81 | read as the empty list (base behavior of the finding) |
| test_required_checks.py:79 row tab-indented block item (new) | RC:84-86 guard reverted to a plain `break` | :81 | read as the empty list (base behavior of the finding) |
| test_required_checks.py:79 row tab-indented block item (new), second break | RC:85 `line.lstrip(" ")` (spaces only; the tab row alone fails) | :81 | spaces-only indent check |
| test_required_checks.py:79 row autoMerge with a value | RC:112 value check removed | :81 | |
| test_required_checks.py:79 row missing REPO.md | RC:103 OSError returns `[]` | :81 | |
| test_required_checks.py:81 | RC:36 `fail()` exits 0 silently | :81 | |
| test_required_checks.py:82 | RC:35 `fail()` prints the value to stdout | :82 | |
| test_required_checks.py:83 | RC:36 message drops `autoMerge.` | :83 | |
| test_required_checks.py:84 | RC:36 message drops the value (also RC:86 `fail("x")`, which fails :84 on both new rows) | :84 | |
| test_required_checks.py:86 test | RC:24 `(( $# > 1 ))` | :90 | |
| test_required_checks.py:88 row [] | RC:24 `(( $# > 1 ))` | :90 (args=[]) | |
| test_required_checks.py:88 row [a, b] | RC:24 `(( $# < 1 ))` | :90 (args=['a','b']) | |
| test_required_checks.py:88 row [""] | RC:24 drop `[[ -z $1 ]]` | :90 (args=['']) | |
| test_required_checks.py:90 | RC:24 `(( $# > 1 ))` | :90 | |
| test_required_checks.py:91 | RC:25 usage text changed | :91 | |

The rework's required break (the guard reverted to a plain `break`) fails both new rows at :81 with `AssertionError`: exit 0, not 5.

## Codegen, build, lint

- codegen: not set. build: not set.
- lint (`commands.lint` through run.sh): exit 0, including `shellcheck -S warning`.
- `git diff --stat 8553e39 HEAD`: the two files above only (7 insertions, 1 deletion). No tool-made changes.

## Invariant check

- **Merging stays gated:** upheld. A shallow item now fails closed instead of dropping the requirement.
- **State upgrades are never skipped:** unchanged by this pass. Migration 013 and `stateVersion: 13` stand. `origin/main` holds no migration above 012.
- **Rules agree across agents:** no prose changed.
- **Plugin paths stay portable:** no prose changed.

## Unverified assumptions added

None.

## Out-of-scope findings

- `origin/main` moved to a15e37b ("Move the retro gather into a parallel script that pins the window end") after the branch's base 8c7cd80. That commit touches `commands/init.md` and `docs/guide.md`, which this branch also edits, so a rebase may conflict there. It adds no migration, so 013 is still the next number. I did not rebase, since the Rework did not ask for it.

## Verdict
verdict: needs_review
tip: 44e01f423f4719fdd790a38d8528a913a6e258b2
