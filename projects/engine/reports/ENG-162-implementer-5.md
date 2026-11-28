# ENG-162 implementer report 5

- Ticket ENG-162, branch `eng-162-mutation-items-script`, tip `1a2c7099907024ab58db825ab018a1a929ddecc1` (two commits on origin/main e385c63), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-162-mutation-items-script`.

## Files touched
- `scripts/mutation-items.sh` (new): bash wrapper (usage/exit validation) plus python heredoc; lists test items from `git diff -U0 <base>` and untracked files.
- `tests/acceptance/test_mutation_items.py` (new): 10 cases on `fixture.py`.
- `scripts/allow.sh`: rule `Bash(bash $scripts/mutation-items.sh *)` and header list entry.
- `agents/implementer.md`: Unit tests points at the script; Report back Mutation checks is now a table, one row per printed item.
- `agents/review.md`: Contract runs the script on the reviewed range and checks the table against it.
- `docs/guide.md`: GATES row names `mutation-items.sh`.
- `CHANGELOG.md`: one Unreleased bullet (allow.sh rule, owners re-run allow.sh).

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_mutation_items.py`: 10 pass.
- Full `commands.acceptance` (822 tests, run before the final test edit): OK, including `test_allow_coverage`. `commands.unit`: 113 OK (36 skipped, discord.py). Lint: bash -n, py_compile, shellcheck -S warning clean. No codegen/build set.
- Invariants encoded: recognition per pattern (JS/TS, Python, Go, bats), new-side line numbers, committed/untracked work read, changed line counts, move/re-indent prints none, one-to-one pairing, test-file filter, stderr skip, exit codes 2 and 1 with empty stdout.
- Pre-existing tests edited: none (test_allow_coverage needed no edit; passes with the allow rule).

## Doc claims
- allow.sh header "mutation-items" entry: true by the added rule line.
- guide.md: "`mutation-items.sh` (implementer and review: prints one `file:line kind text` line per test, table row, or assertion a work tree adds or changes against a base, which the implementer's mutation record matches row for row)": matches script output.
- CHANGELOG bullet: kinds, languages, untracked read, move rule, stderr skip, allow.sh rule: all in `scripts/mutation-items.sh`.
- implementer.md / review.md prose: describes the table and the review check; no claim beyond the script's output.

## Mutation checks
Ran in scratch `mutate-ENG-162` (task branch; test file copied in after edits; reset with `git checkout -- scripts` and verified clean; runner `/tmp/eng162-mut.py`, outside the checkout). Provisioning: none needed (no dependencies, no codegen). `tree-record.sh` before and after (task checkout, clean after commit): `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both, empty status listing; they match. Each break was applied to `scripts/mutation-items.sh`, the single spec file run, then reset.

| Item | Break (script, symbol) | Failed check |
|---|---|---|
| recognition js `it(` | LANGS js pattern `(?:it|test)` -> `(?:test)` | recognition (language='js') list equality; also committed/lines/only_test_files |
| js `test(` | -> `(?:it)` | recognition js |
| js `.each` rows | table trigger `\.each` -> `\.eachZ` | recognition js |
| js `.each` modifier | drop `each` from modifiers | recognition js |
| js `expect(` | pattern `expectZ` | recognition js, changed_assertion, lines, new_copy |
| py `def test_` | `tesZ_` | recognition python |
| py `assert` | `assertZ` | recognition python |
| py `self.assert*` | `assertZ` | recognition python |
| py parametrize | `parametrizeZ` | recognition python |
| py parametrize rows | row regex start `Z` | recognition python |
| py subTest | `subTestZ` | recognition python |
| go `func Test` | `TesZ` | recognition go |
| go table rows | row regex `Z` | recognition go |
| go t.Error / t.Fatal | removed from alternation, one each | recognition go |
| go require / assert. | removed from alternation, one each | recognition go |
| bats | `@testZ` | recognition shell test dir |
| new-side line numbers | line counter not incremented (hunk-start line) | lines_are_new_side, new_copy |
| untracked read | `for path in untracked` -> empty | recognition (all), only_test_files, unrecognized_test_file |
| committed work vs base | diff against `HEAD` instead of base (stated choice: base, not HEAD) | committed_work_is_read_against_the_base |
| changed assertion counts | rejected alternative: added lines dropped whenever file has removals ("only wholly new") | changed_assertion, new_copy |
| text equality alone | rejected alternative: drop added lines whose text is among removed | new_copy_of_a_removed_assertion |
| move not an item | no pairing at all | moved_or_reindented (both subcases), new_copy |
| test-file filter | `language()` returns js for any file | only_test_files_are_read |
| stderr skip | skip message removed | unrecognized_test_file_is_named_on_stderr |
| usage rows | `$# -ge 1`; empty-arg check removed | test_usage_errors rows |
| exit 1 | bad-base exit 1 -> 0 | failures_exit_1 rows |

Not-covered case: the not-a-worktree row of `test_failures_exit_1_with_nothing_on_stdout` and the `-n` check were not separately broken beyond the rows above. I deleted `test_no_test_changes_print_nothing` since no break could fail it; the empty-output case is asserted by `test_committed_work_is_read_against_the_base` (`items("HEAD") == []`) and `test_only_test_files_are_read`. A first version of `test_new_copy_of_a_removed_assertion` passed under the text-equality break (git aligned the diff so nothing was removed); rewritten with unambiguous lines, now fails it.
Mutation caveat: the recognition test is one test with a subTest per language, so a pattern break fails that language's list equality, not a per-pattern assertion.

## Invariant check
Rules agree across agents: implementer.md, review.md, guide.md agree on the unit (test, row, claimed case, assertion); `acceptance-test.md` and `common.md` still say "one entry per break" by ticket scope. Merging stays gated and plugin paths: upheld (`${CLAUDE_PLUGIN_ROOT}` in prompts, script calls no gh).

## Unverified assumptions added
None. The `--end-of-options` flag of `git rev-parse` is exercised on git 2.43 (`--bogus` base exits 1).

## Out-of-scope findings
- Rows in a JS template-literal `.each` table and `t.Run(` subtests are not recognized (the ticket lists array rows only).

## Status
needs_review
