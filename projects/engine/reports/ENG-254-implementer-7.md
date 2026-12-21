# ENG-254 implementer report 7

- Ticket: ENG-254 (risk standard), Rework 1 (review-6), corrective pass
- Branch: eng-254-rework-py-append, base main
- Tip: eb1327be7a03c33d477d34c80efd0c7f208bb4e2
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-254-rework-py-append

## Required fixes done

- [x] tests/acceptance/test_rework.py:267 - `test_unparsed_report` is now a table of (name, path, reason): needle `no ## Verdict heading` for the no-verdict-block row and `cannot read report` for the missing-file row, asserted through `assert_refused` (now line 270). The break `scripts/rework.py:238` -> `raise UsageError(f"{report}: unparsed") from e` fails both rows (see Mutation checks).
- [x] scripts/rework.py:13 - header "Checks" paragraph replaced with the exact text given.

## Files touched

- `scripts/rework.py`: header "Checks" paragraph (comment text only; code unchanged).
- `tests/acceptance/test_rework.py`: `test_unparsed_report` rows carry verdict.py's own reason.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_rework.py`: 16 tests OK.
- `py_compile scripts/*.py tests/acceptance/*.py`, `test_allow_coverage.py`, `test_load_budget.py`: OK. No codegen or build is configured. The rest of the lint and unit stages ran at 78bb6cee (report 5); this pass changed a header comment and one test table.
- No other test changed; the rest of report 5's results stand.

## Doc claims

- `scripts/rework.py` header: "Checks, in this order, all before anything is written: the gate is review, acceptance-test, or suite, and --text comes only with review; the row exists and its ticket file reads; the report parses; its word is the gate's bounce word; for review, --text agrees with the report's `text-only` key; it has a Required fixes item for the task (for suite, under `### <id>`); each `criterion: <n>:` is within the Acceptance criteria list." Reread against `append` (scripts/rework.py:247-283) and `_checked_report`: gate (250), --text with non-review (252), row (258), ticket read (262), parse (`_checked_report`), word, text agreement, fixes (269), criteria (281); the write is at 288. True.

## Pre-existing tests edited

None. `test_unparsed_report` was added in this ticket's branch.

## Pinned outputs

None.

## Invariant check

Unchanged from report 5: merging stays gated, one statement of the section rule (rework.py header), portable plugin paths.

## Mutation checks

Run in the `mutate-254` scratch. See the lead paragraph under the table heading below.

`at eb1327be7a03c33d477d34c80efd0c7f208bb4e2 53e5d13ca5970e50`

Rework 1 re-ran only the break the fix names; every other row below was run at 78bb6cee and its test and production lines are unchanged since (the test file's lines after 267 moved by +2/+3, and the rows are renumbered to match). The new break: in the `mutate-254` scratch (created with `checkout.sh scratch ... mutate-254 eng-254-rework-py-append eng-254-rework-py-append`, no install needed: stdlib only, no codegen), `scripts/rework.py:238` changed from `raise UsageError(f"{report}: unparsed: {e}") from e` to `raise UsageError(f"{report}: unparsed") from e`. `test_unparsed_report` failed for both rows at tests/acceptance/test_rework.py:270 via :141: `AssertionError: 'no ## Verdict heading' not found in '...ENG-7-review-1.md: unparsed'` and `'cannot read report' not found in '...none.md: unparsed'`. Reset with `git checkout -- scripts/rework.py` and `git diff --exit-code` clean; scratch removed with `checkout.sh remove`. `tree-record.sh` of the task checkout before the scratch and after removal: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, no status lines, both times; they match.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_rework.py:137 | rework.py unparsed report raised as NoFixes (code 3) | tests/acceptance/test_rework.py:137 via tests/acceptance/test_rework.py:270 |
| tests/acceptance/test_rework.py:138 | rework.py writes body_text + 'x' before raising NoFixes | tests/acceptance/test_rework.py:138 via tests/acceptance/test_rework.py:285 |
| tests/acceptance/test_rework.py:139 | rework.py main prints 'x' to stdout before the error line | tests/acceptance/test_rework.py:139 via tests/acceptance/test_rework.py:225 |
| tests/acceptance/test_rework.py:141 | rework.py CriterionError message becomes 'bad' | tests/acceptance/test_rework.py:141 via tests/acceptance/test_rework.py:225 |
| tests/acceptance/test_rework.py:145 | rework.py n = count + 2 | tests/acceptance/test_rework.py:149 |
| claim tests/acceptance/test_rework.py:145 | counts headings: rework.py n = len(sections) + 2 | tests/acceptance/test_rework.py:149 |
| claim tests/acceptance/test_rework.py:145 | outside fences: rework.py rework_sections drops the fence check | tests/acceptance/test_rework.py:149 |
| claim tests/acceptance/test_rework.py:145 | not reworkCount: rework.py n = int(row reworkCount) + 1 (the rejected alternative) | tests/acceptance/test_rework.py:149 |
| tests/acceptance/test_rework.py:149 | rework.py n from reworkCount | tests/acceptance/test_rework.py:149 |
| tests/acceptance/test_rework.py:151 | rework.py heading date becomes 2000-01-01 | tests/acceptance/test_rework.py:151 |
| tests/acceptance/test_rework.py:152 | rework.py cells reworkCount = count + 1 (stdout unchanged) | tests/acceptance/test_rework.py:152 |
| tests/acceptance/test_rework.py:154 | rework.py non-numeric reworkCount raises instead of counting 0 | tests/acceptance/test_rework.py:157 |
| claim tests/acceptance/test_rework.py:154 | non-numeric counts as 0: rework.py count = int(count) if count else 0 | tests/acceptance/test_rework.py:157 |
| tests/acceptance/test_rework.py:157 | rework.py count = int(count) if count else 0 | tests/acceptance/test_rework.py:157 |
| tests/acceptance/test_rework.py:158 | rework.py cells reworkCount = count + 1 | tests/acceptance/test_rework.py:158 |
| tests/acceptance/test_rework.py:160 | rework.py drops blank line after Source | tests/acceptance/test_rework.py:167 |
| claim tests/acceptance/test_rework.py:160 | section written: rework.py drops blank line after Source | tests/acceptance/test_rework.py:167 |
| claim tests/acceptance/test_rework.py:160 | row set: rework.py status becomes ready | tests/acceptance/test_rework.py:171 |
| tests/acceptance/test_rework.py:164 | rework.py lint check if True (lint always fails) | tests/acceptance/test_rework.py:164 |
| tests/acceptance/test_rework.py:166 | rework.py joins body and section with one newline | tests/acceptance/test_rework.py:166 |
| tests/acceptance/test_rework.py:167 | rework.py drops blank line after Source | tests/acceptance/test_rework.py:167 |
| tests/acceptance/test_rework.py:171 | rework.py status becomes ready | tests/acceptance/test_rework.py:171 |
| tests/acceptance/test_rework.py:173 | rework.py drops passed review tip; drops pop of own gate; no carry; no void | tests/acceptance/test_rework.py:190 |
| claim tests/acceptance/test_rework.py:173 | acceptance bounce records branchTip as review: rework.py drops passed['review'] = branchTip (row 'acceptance records branchTip as review') | tests/acceptance/test_rework.py:190 |
| claim tests/acceptance/test_rework.py:173 | later bounce carries earlier tips, drops its own: rework.py drops passed.pop(gate) and, separately, replaces the carried dict with {} (rows 'review drops its own...', 'acceptance drops its own...') | tests/acceptance/test_rework.py:190 |
| claim tests/acceptance/test_rework.py:173 | void after a later Re-spec heading: rework.py latest_rework matches Source without checking respec_after (row 'void after a Re-spec heading') | tests/acceptance/test_rework.py:190 |
| tests/acceptance/test_rework.py:186 | per-row breaks above, one per subtest row | tests/acceptance/test_rework.py:190 |
| tests/acceptance/test_rework.py:189 | rework.py lint check if True | tests/acceptance/test_rework.py:189 |
| tests/acceptance/test_rework.py:190 | rework.py drops passed.pop(gate) (rows 1 to 3 of the cases) and the no-carry and no-void breaks | tests/acceptance/test_rework.py:190 |
| tests/acceptance/test_rework.py:192 | rework.py heading ({gate} becomes (review (acceptance rows) | tests/acceptance/test_rework.py:192 |
| tests/acceptance/test_rework.py:194 | rework.py suite keeps every task's group | tests/acceptance/test_rework.py:202 |
| claim tests/acceptance/test_rework.py:194 | only its group copied: rework.py fixes keeps every task's group | tests/acceptance/test_rework.py:202 |
| claim tests/acceptance/test_rework.py:194 | no earlier tips carried: rework.py carries prev tips for suite | tests/acceptance/test_rework.py:202 |
| claim tests/acceptance/test_rework.py:194 | bounced tip from sha: rework.py suite reads the tip key instead of sha | tests/acceptance/test_rework.py:202 |
| tests/acceptance/test_rework.py:200 | rework.py lint check if True | tests/acceptance/test_rework.py:200 |
| tests/acceptance/test_rework.py:201 | rework.py heading ({gate} becomes (review | tests/acceptance/test_rework.py:201 |
| tests/acceptance/test_rework.py:202 | rework.py suite keeps every task's group; suite carries tips; suite reads tip key | tests/acceptance/test_rework.py:202 |
| tests/acceptance/test_rework.py:206 | rework.py replace[k] instead of replace[k - 1] | tests/acceptance/test_rework.py:213 |
| claim tests/acceptance/test_rework.py:206 | item n replaced in place: rework.py replace[k] instead of replace[k - 1] | tests/acceptance/test_rework.py:213 |
| claim tests/acceptance/test_rework.py:206 | new inserted before the anchor: rework.py inserts after the last item even with an anchor | tests/acceptance/test_rework.py:213 |
| claim tests/acceptance/test_rework.py:206 | tagged (rework N): rework.py drops the tag on replace and on insert (two breaks) | tests/acceptance/test_rework.py:213 |
| tests/acceptance/test_rework.py:210 | rework.py lint check if True | tests/acceptance/test_rework.py:210 |
| tests/acceptance/test_rework.py:213 | rework.py replace shifted; insert after last; tag dropped | tests/acceptance/test_rework.py:213 |
| tests/acceptance/test_rework.py:215 | rework.py no-anchor insert uses items[-1][0] | tests/acceptance/test_rework.py:219 |
| claim tests/acceptance/test_rework.py:215 | new goes after the last item without the anchor: rework.py items[-1][0] instead of items[-1][1] | tests/acceptance/test_rework.py:219 |
| tests/acceptance/test_rework.py:218 | rework.py lint check if True | tests/acceptance/test_rework.py:218 |
| tests/acceptance/test_rework.py:219 | rework.py no-anchor insert uses items[-1][0]; tag dropped | tests/acceptance/test_rework.py:219 |
| tests/acceptance/test_rework.py:221 | rework.py writes a partly changed ticket before raising CriterionError | tests/acceptance/test_rework.py:225 via tests/acceptance/test_rework.py:138 |
| claim tests/acceptance/test_rework.py:221 | past the list writes nothing: rework.py k > len(items) check removed; separately a partial write before the raise | tests/acceptance/test_rework.py:225 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:225 | rework.py past-list check removed; partial write; message changed | tests/acceptance/test_rework.py:225 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:227 | rework.py drops ', text' from the heading | tests/acceptance/test_rework.py:235 |
| claim tests/acceptance/test_rework.py:227 | --text writes a (review, text) heading: rework.py drops ', text' from the heading | tests/acceptance/test_rework.py:235 |
| claim tests/acceptance/test_rework.py:227 | --text leaves reworkCount unchanged: rework.py sets reworkCount = count + 1 under --text | tests/acceptance/test_rework.py:237 |
| tests/acceptance/test_rework.py:230 | rework.py drops count += 1 (the no-flag row) | tests/acceptance/test_rework.py:234 |
| tests/acceptance/test_rework.py:234 | rework.py drops count += 1 (the no-flag row prints 0) | tests/acceptance/test_rework.py:234 |
| tests/acceptance/test_rework.py:235 | rework.py drops ', text' from the heading | tests/acceptance/test_rework.py:235 |
| tests/acceptance/test_rework.py:237 | rework.py reworkCount bumped under --text | tests/acceptance/test_rework.py:237 |
| tests/acceptance/test_rework.py:239 | rework.py warnings = [] | tests/acceptance/test_rework.py:244 |
| claim tests/acceptance/test_rework.py:239 | warnings go to stderr: rework.py warnings = [] | tests/acceptance/test_rework.py:244 |
| claim tests/acceptance/test_rework.py:239 | not to stdout: rework.py main prints warnings to stdout | tests/acceptance/test_rework.py:243 |
| tests/acceptance/test_rework.py:243 | rework.py main prints warnings to stdout | tests/acceptance/test_rework.py:243 |
| tests/acceptance/test_rework.py:244 | rework.py warnings = [] | tests/acceptance/test_rework.py:244 |
| tests/acceptance/test_rework.py:248 | rework.py drops the --text only with review check | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:248 | --text with acceptance-test or suite refused: rework.py drops the text and gate != review check | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:248 | --text on text-only: no refused: rework.py agreement check only rejects a missing --text | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:248 | no --text on text-only: yes refused: rework.py agreement check only rejects an extra --text | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:248 | --rebase is a usage error: rework.py adds a --rebase argument | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:257 | rework.py adds a --rebase argument (row '--rebase'); the other four rows as claimed above | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:260 | rework.py drops the text and gate != review check | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:262 | rework.py unparsed raised as NoFixes | tests/acceptance/test_rework.py:270 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:262 | unparsed exits 2: rework.py unparsed raised as NoFixes (both rows) | tests/acceptance/test_rework.py:270 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:262 | reason on stderr: rework.py:238 becomes `raise UsageError(f"{report}: unparsed") from e` (both rows) | tests/acceptance/test_rework.py:270 via tests/acceptance/test_rework.py:141 |
| tests/acceptance/test_rework.py:269 | rework.py:238 reason dropped, per row: stderr lacks `no ## Verdict heading` (row 1) and `cannot read report` (row 2) | tests/acceptance/test_rework.py:270 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:270 | rework.py:238 reason dropped (path: unparsed only), and unparsed raised as NoFixes | tests/acceptance/test_rework.py:270 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:272 | rework.py word check dropped (if not v.word) | tests/acceptance/test_rework.py:280 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:272 | a non-bounce word exits 3 even with items: rework.py word check dropped, items copied (rows review, acceptance-test) | tests/acceptance/test_rework.py:280 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:279 | rework.py word check dropped (each row) | tests/acceptance/test_rework.py:280 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:280 | rework.py word check dropped | tests/acceptance/test_rework.py:280 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:282 | rework.py drops the if not fixes raise | tests/acceptance/test_rework.py:285 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:282 | no group for the task exits 3: rework.py drops the if not fixes raise | tests/acceptance/test_rework.py:285 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:282 | nothing written: rework.py writes the ticket before the raise | tests/acceptance/test_rework.py:285 via tests/acceptance/test_rework.py:138 |
| tests/acceptance/test_rework.py:285 | rework.py drops the if not fixes raise; message changed | tests/acceptance/test_rework.py:285 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:287 | rework.py row lookup takes the first row | tests/acceptance/test_rework.py:291 via tests/acceptance/test_rework.py:138 |
| claim tests/acceptance/test_rework.py:287 | id with no row exits 2: rework.py row lookup takes the first row (rejected alternative) | tests/acceptance/test_rework.py:291 via tests/acceptance/test_rework.py:138 |
| claim tests/acceptance/test_rework.py:287 | missing ticket exits 2: rework.py missing-ticket error raised as NoFixes | tests/acceptance/test_rework.py:294 |
| tests/acceptance/test_rework.py:291 | rework.py row lookup takes the first row | tests/acceptance/test_rework.py:291 via tests/acceptance/test_rework.py:138 |
| tests/acceptance/test_rework.py:294 | rework.py missing-ticket error raised as NoFixes | tests/acceptance/test_rework.py:294 |
| tests/acceptance/test_rework.py:295 | rework.py missing-ticket message drops the path | tests/acceptance/test_rework.py:295 |
| tests/acceptance/test_rework.py:297 | rework.py ignores the lint result | tests/acceptance/test_rework.py:301 |
| claim tests/acceptance/test_rework.py:297 | lint errors exit 4: rework.py ignores the lint result | tests/acceptance/test_rework.py:301 |
| claim tests/acceptance/test_rework.py:297 | lint output on stderr: rework.py LintError(n, '') | tests/acceptance/test_rework.py:302 |
| claim tests/acceptance/test_rework.py:297 | section stays in the file: rework.py restores the original body before raising | tests/acceptance/test_rework.py:303 |
| claim tests/acceptance/test_rework.py:297 | row unchanged: rework.py sets status=rework before raising | tests/acceptance/test_rework.py:304 |
| tests/acceptance/test_rework.py:301 | rework.py ignores the lint result | tests/acceptance/test_rework.py:301 |
| tests/acceptance/test_rework.py:302 | rework.py LintError(n, '') | tests/acceptance/test_rework.py:302 |
| tests/acceptance/test_rework.py:303 | rework.py restores the original body before raising | tests/acceptance/test_rework.py:303 |
| tests/acceptance/test_rework.py:304 | rework.py sets status=rework before raising | tests/acceptance/test_rework.py:304 |
| tests/acceptance/test_run_pass.py:828 | rework.py second _graph_set after the callable; run-pass.py set_row logs twice | tests/acceptance/test_run_pass.py:836 |
| claim tests/acceptance/test_run_pass.py:828 | one graph.sh set of the row: rework.py second _graph_set after the callable | tests/acceptance/test_run_pass.py:836 |
| claim tests/acceptance/test_run_pass.py:828 | one set <id> rework log line: run-pass.py set_row logs the line twice | tests/acceptance/test_run_pass.py:838 |
| tests/acceptance/test_run_pass.py:834 | rework.py lint check if True (driver) | tests/acceptance/test_run_pass.py:834 |
| tests/acceptance/test_run_pass.py:836 | rework.py second _graph_set after the callable | tests/acceptance/test_run_pass.py:836 |
| tests/acceptance/test_run_pass.py:838 | run-pass.py set_row logs the line twice | tests/acceptance/test_run_pass.py:838 |
| tests/acceptance/test_run_pass.py:840 | run-pass.py bounce drops the no-fixes handoff, so the cap handoff fires | tests/acceptance/test_run_pass.py:848 |
| claim tests/acceptance/test_run_pass.py:840 | hands off as no Required fixes before the cap: run-pass.py bounce drops the no-fixes handoff | tests/acceptance/test_run_pass.py:848 |
| tests/acceptance/test_run_pass.py:848 | run-pass.py bounce drops the no-fixes handoff | tests/acceptance/test_run_pass.py:848 |


## Verdict
verdict: needs_review
tip: eb1327be7a03c33d477d34c80efd0c7f208bb4e2
