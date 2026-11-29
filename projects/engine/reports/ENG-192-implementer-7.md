# ENG-192 implementer report 7

- Ticket: ENG-192 (Bug). Branch: `eng-192-tie-mutation-record-to-test-file-state`, base `origin/main` (87de979).
- Tip: `09637ec6e18db7b120c15a9f7e447db77173c4ff`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-192-tie-mutation-record-to-test-file-state`

## Files touched

- `scripts/mutation-items.sh`: prints `at <HEAD sha> <hash>` first, always. The 16-hex hash is a sha256 over sorted (path, sha256 of final worktree content or `deleted`) for every `language()`-recognized test path in `git diff --name-only --no-renames <merge-base>` plus untracked non-ignored files. Header updated.
- `scripts/verdict.py`: parses `## Mutation checks` table rows (`parse_mutation_rows`); `rule_implementer` rejects a `needs_review` implementer report whose data row has an empty, `none`, or `gap` last cell (case-insensitive, trailing period ignored), naming the row. Header cross-field list documents it.
- `agents/implementer.md`: Report, Mutation checks: heading, quote of the `at` line, re-run at the final tip, rebuild on a differing hash, failing-line cell last and never empty/none/gap.
- `agents/review.md`: full-range hash comparison against the newest implementer report, one "stale record" `test` finding, skip when an earlier acceptance-test report exists.
- `docs/guide.md`: GATES row names the `at` line.
- `tests/acceptance/test_mutation_items.py`: helper `items()` drops the `at` line; new `output()` and `stamp()`; 4 new tests; the no-item test expects only the `at` line.
- `tests/acceptance/test_verdict.py`: new `MutationChecksTest` (7 tests).

## Tests run

- `python3 -m unittest test_allow_coverage test_verdict test_mutation_items` in `tests/acceptance`: 57 tests, OK. `commands.unit` (`bot/tests`): 113 tests OK, 36 skipped (no discord.py locally).
- No acceptance spec file added beyond the two unit-style acceptance modules above, which are the repo's own test files; I ran them by file.
- Invariants encoded: the hash is equal before and after committing the same test-file state (unstaged, staged, untracked), a deleted test file changes it, it changes on an edit and on an added untracked test file, it is stable across runs, it ignores non-test files, and it survives an amend of the same content. Verdict: the row rule, the allowed cells (`n/a`, a file:line, `gap: reason`, `none of them`), no-table sections, rows outside the section, other verdict words, and the docs agent.

## Pre-existing tests edited

- `test_mutation_items.py:items` (helper): drops the first (`at`) line; item-line expectations are unchanged (ticket Scope, Existing tests).
- `test_mutation_items.py:test_unrecognized_test_file_is_named_on_stderr`: `stdout == ""` became "one line" (the `at` line); the ticket allows the new no-item value.
- Search found no other reader of `mutation-items.sh` output outside `tests/acceptance/test_mutation_items.py` (`scripts/allow.sh` only lists the call).

## Doc claims

- `scripts/mutation-items.sh` header: "first an `at <sha> <hash>` line ... 16 hex digits over the final state of every test file that differs from the merge-base ... It does not depend on whether that state is committed, staged, or loose, and a non-test file never changes it". True per `state_hash` and `test_hash_is_the_same_once_the_test_file_state_is_committed`, `test_hash_follows_the_test_file_state_only`. A mode-only change on a test file is not covered; the header does not claim it.
- `scripts/verdict.py` header: "last cell of each data row ... is not empty and not `none` or `gap` ..." true per `rule_implementer` and `MutationChecksTest`.
- `agents/*.md` and `docs/guide.md` prose: restates the ticket scope; no other claim.

## Pinned outputs

None.

## Bug regression at base

Base SHA 87de9799b1eeeaa090aaa81178a2f12a1eb858a8 in scratch `regress-ENG-192` (removed afterwards). Command: `python3 -m unittest test_mutation_items test_verdict` in `tests/acceptance` with the two new test files copied in. 25 failures or errors, all expected. The bug-naming ones: `test_hash_is_the_same_once_the_test_file_state_is_committed` (all three subTests) and `test_hash_follows_the_test_file_state_only` fail at `stamp` with `Tuples differ: (6, 'a.test.ts:1') != (3, 'at')` because the base prints no `at` line. `test_empty_none_or_gap_last_cell_is_unparsed_naming_the_row` (every cell) and `test_the_last_cell_decides_not_an_earlier_one` fail with `0 != 3` because the base parses a `none`/`gap`/empty row.

## Mutation checks

Ran in scratch `mutate-ENG-192` (created with `checkout.sh scratch` from the final committed tip; no file copy needed because the task checkout had no uncommitted state). No provisioning: the repo has no dependency install, codegen, or `acceptanceSetup`, and the tests run on python3 stdlib. `tree-record.sh` on the task checkout before: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after: identical. Quoted `at` line of the final `scripts/mutation-items.sh` run in the checkout: `at 09637ec6e18db7b120c15a9f7e447db77173c4ff a8919cc2f42ce695`. (The item list below came from the pre-existing `mutation-items.sh` on main, which prints the same items; item line numbers were taken from the final test files.)

The failing-line cell is last. Rows of a table or test with a subTest give the failing line of the `with self.subTest` body. Line numbers are in the test files.

| item | break | failing line |
|---|---|---|
| test_mutation_items.py:113 (stamp helper) | `mutation-items.sh` final print `out + [at_line]` (at last) | test_mutation_items.py:113 (via `test_hash_follows_the_test_file_state_only`) |
| :194 | print the at line only `if out` (no at line with no items) | test_mutation_items.py:194 |
| :197 test_at_line_comes_first... | at line after the items; hash `[:8]`; at line printed twice when empty | :202; :199; :200 |
| :199 | `hexdigest()[:8]`; sha string reversed | :199 |
| :200 | at line duplicated when no items | :200 |
| :202 | at line after items (items present) | :202 |
| :204 test_hash_is_the_same_once... | HEAD sha added to the digest (rejected alternative: hash covers HEAD) | :222 for each of the 3 rows |
| :215 row unstaged edit | HEAD sha in digest | :222 (`state='unstaged edit'`) |
| :215 row staged edit | HEAD sha in digest | :222 (`state='staged edit'`) |
| :215 row untracked file | untracked files excluded from the hash; HEAD sha in digest | :222 (`state='untracked file'`) |
| :222 | as the row breaks above; also hash of HEAD only | :222 |
| :224 test_deleted_test_file... | skip deleted paths (`continue`); hash only the first sorted path | :231; :233 |
| :231 | skip deleted paths | :231 |
| :233 | hash only the first sorted path | :233 |
| :235 test_hash_follows... | nondeterministic digest seed; HEAD-only hash | :239; :244 |
| :239 | digest seeded with random bytes | :239 |
| :241 | language filter dropped (`if True`) so `src/a.ts` counts | :241 |
| :244 | content not hashed (`body = "x"`); hash is HEAD only | :244 |
| :246 | HEAD sha added to the digest (amend changes HEAD, state equal) | :246 |
| :248 | untracked files excluded | :248 |
| test_verdict.py:297 test_empty_none_or_gap... | tuple loses `none`, `gap`, or `""`; `.lower()` dropped; `.rstrip(".")` dropped; cell strip dropped; reason without the row | :300 per cell (the `bad` helper's :94 or :98) |
| :299 row `''` | tuple loses `""` | :300 `cell=''` |
| :299 row `none` | tuple loses `none` | :300 `cell='none'` |
| :299 row `None` | `.lower()` dropped | :300 `cell='None'` |
| :299 row `gap` | tuple loses `gap` | :300 `cell='gap'` |
| :299 row `GAP` | `.lower()` dropped | :300 `cell='GAP'` |
| :299 row `none.` | `.rstrip(".")` dropped | :300 `cell='none.'` |
| :299 row `gap.` | `.rstrip(".")` dropped | :300 `cell='gap.'` |
| :302 test_allowed_last_cells | n/a rejected; `:` rejected; startswith `none`/`gap` rejected | :305 |
| :304 row `a.py:9` | cells containing `:` rejected | :305 `cell='a.py:9'` |
| :304 row `n/a` | `n/a` added to the rejected tuple | :305 `cell='n/a'` |
| :304 row `gap: ...` | cells starting `gap` rejected | :305 |
| :304 row `none of them` | cells starting `none` rejected | :305 |
| :307 test_the_last_cell_decides... | row cell is the first cell (rejected alternative: check any/first cell); rows dropped entirely | :309; :310 |
| :312 test_section_without_a_table... | a table made mandatory for implementer reports | :313 |
| :315 test_a_row_outside_the_section... | scan to the verdict instead of the next heading; scan from line 0 | :318; :317 |
| :320 test_other_verdict_words... | check also for docs; check rows for `bounced`, `needs_spec`, `blocked` (one break each) | :324; :323 per word |
| :322 row `bounced` / `needs_spec` / `blocked` | row check added for that word | :323 (each word's own subTest) |
| :326 test_header_and_separator_rows... | header not skipped; separator regex never matching | :327 |

Rejected-alternative breaks for the stated choices: the hash covering only HEAD (rows :235, :204), the hash including HEAD alongside the content, the check reading the first cell instead of the last (:307), the check scanning the whole report instead of the section (:315), and the check applying to the docs agent and to other verdict words (:320).

## Codegen, build, lint

- Codegen: not set. Build: not set. Lint (`commands.lint`, bash -n, py_compile, shellcheck -S warning): exit 0 on the final tip.
- `git status --short` clean after the commit; `git diff --stat origin/main` lists only the seven files above.

## Invariant check

- Rules agree across agents: the implementer, review, guide, and verdict.py all state the `at` line, the stale-record rule, and the no-empty-row rule the same way; no `agents/` or `docs/` statement says `mutation-items.sh` prints only item lines (grep found none).
- Merging stays gated: no merge step touched. Plugin paths stay portable: the new prose adds no absolute path (it reuses `mutation-items.sh` by name; the existing `${CLAUDE_PLUGIN_ROOT}` call is unchanged).

## Unverified assumptions

None added.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 09637ec6e18db7b120c15a9f7e447db77173c4ff
