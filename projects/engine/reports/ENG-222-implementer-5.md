# ENG-222 implementer report 5

- Ticket ENG-222, branch `eng-222-link-py-urls`, tip `6d8fec17829027118fb52a087249bb53b99ab851` (two commits on `origin/main` 2828c80), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-222-link-py-urls`.

## Files touched

- `scripts/link.py` (new, executable, 302 lines): REPO.md hand reader, `code`/`state`/`pr`/`preview`, header with stdout forms, exits, caller action per exit.
- `scripts/allow.sh`: base-group rule `Bash(python3 $scripts/link.py *)` after `driver-handoff.py`.
- `commands/upgrade.md`: bullet for `link.py` (denied call, item carries no link).
- `tests/acceptance/test_link.py` (new): 32 cases on `ScratchCase`, own `gh` shim answering by arguments.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_link.py`: 32 pass. Single-file command for this spec; `commands.acceptanceSetup` is empty.
- `bot/tests` unit suite: 155 ran, OK (61 skipped, discord.py absent: Tooling gap). `test_allow*.py`: 29 pass.
- Invariants encoded: pr makes no gh call and rejects 0/-1/non-integers with exit 2; URL SHA is `origin/<base>` not HEAD or branch name; line counting as blob view (final `\n` opens no line, no-final-newline last line counts, empty file has no line, b<a and 0 exit 3, counted from the blob not the working copy); `#` and space encoded, `#L` parsed only at the end; failed fetch falls back to the last ref, none means exit 3; state needs pushState true, pushed, equal to working copy (unpushed edit and deleted working copy exit 3), relative/absolute/symlinked-absolute paths, outside paths exit 3; REPO.md missing/empty/unknown forms exit 3; preview ordering by `created_at`, newest status only, empty `environment_url` skipped, environment never filters, gh failure on a newest deployment exits 3 even if an older one qualifies; exit 0 is one stdout line and empty stderr, exit 3 empty stdout with one reason line; executable bit via `os.access`; allow rule printed.

## Pre-existing tests edited

None.

## Doc claims

- `commands/upgrade.md`: "`link.py`: the call that builds a board item's URL is denied in a drive pass, so the item carries no link." True because the rule is in `scripts/allow.sh` base group and absent means the call is denied.
- `scripts/link.py` header: each sentence matches `main`, `blob_link`, `state_path`, `check_lines`, `preview_url`. Checked: "first 100" deployments (per_page=100), the exit codes, and one stdout line.

## Pinned outputs

None pinned from an engine.

## Mutation checks

`mutation-items.sh` first run: `at 999ee6a6eee5a366d617b2cf3ca93f7ce0257737 f6befe1ac3e95189`; the final tip run prints `at 6d8fec17829027118fb52a087249bb53b99ab851 de48ee6ce2ffead0`. The test file changed between them (rows added or removed after survivors), so I re-ran the breaks for the changed items against the final test file (copied into the scratch and committed there before the second batch). Breaks ran in scratch `mutate-222` (task branch, `checkout.sh scratch`; stdlib only, no provisioning commands, codegen empty). `tree-record.sh` of the task checkout before the scratch: no status entries, `hash 6d9b3f28...a646f`; after removal: no status entries, same hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (match; both taken with a clean tree).

Table: break (in `scripts/link.py` of the scratch) -> failing assertion/test. Each item file is `tests/acceptance/test_link.py`; failing lines are of the test named.

| item (test / row / claim) | break | failed on |
|---|---|---|
| pr_prints_pull_url_without_calling_gh (url; no gh call claim) | `pr` also calls `gh_json` | `test_pr_prints_the_pull_url_without_calling_gh` (gh.log assertion) |
| pr_number rows `0` | `int(text) < 1` -> `< 0` | row n='0' |
| pr_number row `-1` | pattern `-?[0-9]+`, `== 0` check | row n='-1' |
| pr_number rows `abc`, `1.5`, empty, `4 2` | pattern `[0-9a-z. ]*` | rows abc, 1.5, '', '4 2' |
| usage rows `[]`, `[code]`, `[code, dir]` | `len(argv) != 3` -> `> 3` | those three rows |
| usage row with 4 args | `!= 3` -> `< 3` | the 4-arg row |
| usage row unknown subcommand | membership check removed | the `bogus` row |
| usage row FACTORY_DIR missing; `usage:` claim | exit 3 instead of 2; message without USAGE | the `nodir` row |
| usage stdout empty / exit 3 stdout empty / reason line | usage and error text printed to stdout; reason dropped | helper assertions `no_url` (stdout, stderr regex) and usage row stdout |
| script_is_executable | `chmod -x` in scratch | `test_script_is_executable` |
| repo_md rows `host ""`, empty `host`, `repo ''`, missing key | HOST/SLUG regexes `.*` | each of those rows and `test_missing_repo_md_and_missing_key_exit_3` |
| repo_md rows unterminated `"github.com`, `'acme/widgets`, `acme/widgets#x` | unknown form guessed (quote-stripped value); and comment without preceding space | the three rows (`#x` also by glued-comment break) |
| quoted_and_commented_scalars (quoted, comment, port host) | comments unsupported; port dropped; dq/sq alternatives broken | `test_quoted_and_commented_scalars_are_read` |
| code url uses origin tip | URL from `HEAD`; `main` literal | `test_url_uses_the_origin_tip...` (and the other URL tests) |
| fetch_brings_in_newer_origin_tip | fetch removed | that test |
| failed_fetch (code, state) | failed fetch raises exit 3 | both fetch tests |
| paths_not_files rows `src`, `nope.txt`, `src/nope.txt` | blob read failure returns empty bytes | those rows |
| paths_not_files rows `../x`, `/etc/passwd` | `repo_path` takes basename (with `x`, `passwd` pushed) | those rows |
| lines_inside rows (#L1, #L3, #L1-L3, #L2-L2) | `last >= count`; `b <= a` | rows #L3, #L1-L3, #L2-L2 (#L1 killed by `stdout-extra` break: extra stdout line) |
| lines_outside rows `#L4`, `#L1-L4` | final newline counted as a line | rows #L4, #L1-L4 |
| lines_outside rows `#L0`, `#L0-L2` | `a < 1` check removed | those rows |
| lines_outside row `#L3-L2` | `b < a` check removed | that row |
| lines_outside row huge | `last > count` capped at 10**9 | row `#L999...` |
| line_count final-newline claim (`#L3`, `#L1-L3` exit 3) | final `\n` counted | those subtests |
| line_count no-final-newline claim (`#L2` accepted) | only `\n` counted | `no-final-newline.txt` inside rows |
| line_count empty file `#L1` | empty counts one line | `empty.txt` outside `#L1` |
| line_count `\n` file (one empty line) | `a < 1`/count breaks above | `blank-line.txt` rows (`last>=count`, final-nl break) |
| lines_come_from_blob | read working copy | that test |
| encoding space and hash (3 assertions) | no `quote`; `#` kept safe; path regex excludes `#`; `$` dropped from suffix regex | assertions 194, 195, 196 respectively |
| state relative, absolute | `rel` = basename; abs branch removed | `test_relative_and_absolute_paths_link_the_pushed_tip` |
| state absolute via symlink | no `realpath` | `test_absolute_path_through_a_symlink...` |
| state line check | line checks broken as above | `test_state_applies_the_line_check` |
| state not-linkable rows `notes/local.md`, `notes/missing.md`, `notes` | blob read failure ignored | those rows |
| state rows `../outside.md`, absolute outside, `notes/../../outside.md` | `rel` = basename (outside.md pushed in tree and equal on disk) | those rows |
| state unpushed edit; deleted working copy | `git diff --quiet` check removed | both tests |
| state pushState rows `false`, `""`, `yes` | check removed; and `== "false"` only | rows `false` (first); `""`, `yes` (second) |
| state failed fetch | fetch failure raises | `test_failed_fetch_uses_the_last_fetched_state_ref...` |
| preview newest wins (+ sha= assertion) | no sort; ascending sort; `sha=` filter dropped | `test_newest_successful...` (sha assertion by the filter drop) |
| preview newest status not success | first status used; any success used | `test_a_newest_status_that_is_not_success...` |
| preview status by time | list-order status | `test_the_newest_status_is_chosen_by_time...` |
| preview empty environment_url (+ empty url row) | empty accepted | that test and the empty-url row |
| preview env never filters | filter on environment | `test_the_environment_name_never_filters` |
| preview no-qualifying rows | not applicable: covered by status/empty-url breaks above | rows failure, empty-url |
| preview gh failure | failure returns `[]` | `test_a_failed_gh_call_exits_3_even_when_an_older...` |
| allow rule | rule line deleted in scratch | `test_allow_prints_a_rule_matching_a_link_call` |

Rows I deleted because no break could fail them: `code` path `""` and `src/a.txt/x`; state paths `..` and `""`; repo_md rows `[a, b]` and `{a: b}`; the `..` segment assertion on `notes/../notes/a.md`; gh-failure rows for the head and deployments calls (a failure there and an empty answer both give exit 3, indistinguishable). Production checks no break could reach were deleted too (the `-t` blob check, the working-copy `isfile` check). Control assertions kept: `assertNotEqual(HEAD, tip)` (test_link.py:137) states the precondition; `assertEqual(n, 1, key)` (line 42) is a setup guard. The `#L1` row of lines_inside has no break of its own other than the output-format breaks.

## Codegen, build, lint

Codegen and build unset. `commands.lint`: `bash -n`, `py_compile`, `test_allow_coverage.py` (19 pass), `migration-check.sh` all pass; shellcheck absent locally (lint prints a skip note).

## Invariant check

Merging stays gated: `link.py` reads only (`gh pr view`, `gh api` GET; git fetch/rev-parse/cat-file/diff). Rules agree: upgrade.md names the rule and its cost like its siblings. Portable paths: upgrade.md bullet uses the script name only.

## Unverified assumptions added

None beyond the ticket's list (the `gh` shim stands in for `pr view` and `api`; I used `gh pr view <n> --repo <host>/<repo>`, `--repo` after the subcommand since it is a per-command flag, and `gh api --hostname <host> repos/<slug>/...`; the shim matches on the argument text).

## Defects fixed in this ticket's code

- Scalar reader treated `acme/widgets#x` as a value with a comment: comments now need a preceding space (`(?<![^\s:])#`); test row `repo: acme/widgets#x`.
- Shim bug in the test (`${*##...}` applies per word): fixed in the shim, not the product.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 6d8fec17829027118fb52a087249bb53b99ab851
