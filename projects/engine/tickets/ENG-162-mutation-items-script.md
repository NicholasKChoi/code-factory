# ENG-162: Build the implementer's mutation record from a script, one row per test item

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 150 (new `scripts/mutation-items.sh` about 110; prose edits in `agents/implementer.md`, `agents/review.md`, `docs/guide.md`, `CHANGELOG.md` about 30)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #215

## Context

Review bounces many tickets for test items with no failing break in the implementer's mutation record, because `agents/implementer.md` Report back asks for "one entry per break" while `agents/review.md` Contract checks per item (each test, row, claimed case, assertion); a per-break list hides unmatched items and breaks that fail an earlier assertion. Listing the items from the diff by script, and recording one row per item, makes a gap visible to the implementer before review sees it. No behavior the owner sees changes: this is the format of an internal record.

## Scope

- New `scripts/mutation-items.sh <checkout> <base>` (usage header and exit codes stated in the header, `set -euo pipefail`, the style of `scripts/tree-record.sh`). It reads `git -C <checkout> diff -U0 <merge-base of <base> and HEAD>` (rework 1: the range review reads, so a base that moved after the fork adds no items) restricted to test files and prints one line per item the diff adds or changes, in the form `file:line kind text`, where `line` is the new-side line, `kind` is `test`, `row`, or `assertion`, and `text` is the added source line trimmed. It prints nothing and exits 0 when the diff adds no item. Exit 2 on usage; exit 1 when `<checkout>` is not a git work tree or `<base>` does not resolve.
- Test files and item recognition cover the languages this and the factory's target repos use: at least the JS/TS form (`*.test.*`, `*.spec.*`: `it(`, `test(`, `.each` table rows, `expect(`), Python (`test_*.py`, `*_test.py`: `def test_` methods, `assert`/`self.assert*` lines, `parametrize` and `subTest` rows) and Go (`*_test.go`: `func Test`, table rows, `t.Error`/`t.Fatal`/`require`/`assert` calls). The implementer picks exact patterns from the code; a file of an unlisted kind under a `tests/` or `test/` directory is read as Python or shell by extension where it can be, and otherwise reported on stderr as skipped, never silently dropped.
- The script sees untracked new test files too: a test file the task checkout has not added to the index (the implementer's work is uncommitted) is read in full, every recognized line an added line. A plain `git diff <base>` misses such files.
- A line the diff only moves or re-indents is not an item: an added line whose trimmed text equals a removed line of the same file is dropped only as far as the removed lines can pair with it, one removed line to one added line. A new assertion that merely repeats the text of a removed one elsewhere in the file still counts when no removed line is left to pair with it (the unpaired copy is an item); a pure move or reformat adds none. A changed line counts as added.
- `scripts/allow.sh`: add the rule `Bash(bash $scripts/mutation-items.sh *)` to its rule list and add the script to the script list in its header comment. `tests/acceptance/test_allow_coverage.py` requires an allow rule for every script `agents/`, `commands/`, `pipelines/` or `references/` call, so without it `commands.acceptance` fails once the implementer and review prompts call the script.
- `agents/implementer.md` Report back, Mutation checks bullet: the record is a table with one row per item the new script prints for the task (checkout against the base), plus a row for each case a test's name claims. Each row carries the item `file:line`, the break (`file:line` and the change), the `file:line` of the assertion that failed, and for a stated choice the alternative run. The failing line must be the item's own; a break that fails an earlier assertion leaves the item's row empty, and an empty row is rewritten or deleted before reporting. Keep the existing requirements of that bullet (scratch name, `tree-record.sh` before and after, provisioning commands). Also update the Unit tests section's sentence that defines the checked unit if it now disagrees with the table.
- `agents/review.md` Contract (the "Every item of the checked unit" paragraph): review runs the new script on the task checkout against the same base range it reviews (the delta range in delta mode) and checks the implementer's table against that output instead of walking the diff; a printed item with no row, an empty row, or a row whose failing line is not the item's own is the blocking `test` finding the paragraph already names. The paragraph's rules on which reports count, acceptance-test's own tests, and changed code stay. Review still runs no mutation.
- `docs/guide.md` GATES row of the component table: names the new script beside `tree-record.sh` with what it prints.
- `CHANGELOG.md` `## Unreleased`: one bullet for the script and the new record format, saying `allow.sh` adds a rule for it and owners re-run `allow.sh`.
- New acceptance spec `tests/acceptance/test_mutation_items.py` on `fixture.py` (scratch code repo, script run as a subprocess; style of `test_tree_record.py`).
- Docs and rule sites found by searching `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` for "one entry per break" and the mutation record: `agents/implementer.md` (Report back; Unit tests), `agents/review.md` (Contract), and `agents/acceptance-test.md` Report back, which carries the same "one entry per break" wording for its own tests. Acceptance-test's record is a separate gate's own check (review excludes it), so it stays unchanged here; `references/common.md` Tests step 4 ("For each break") is edited by a sibling ticket. No other site states the record format.
- Existing tests: `tests/acceptance/test_allow_coverage.py` depends on this change (it fails until `allow.sh` carries the rule); any other test that pins `allow.sh`'s rule list or its header list is an example of the same kind (search `tests/acceptance/test_allow*.py`), and gets the new rule as an expected value. No test depends on the record format, and no test asserts wording in an agent file.

**Out of scope:** changing `agents/acceptance-test.md` or `references/common.md`; mutating code from the script (it only lists items); running or judging breaks; a schema library (no structured input crosses a trust boundary).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Given a scratch repo whose diff against the base adds a test, a table row, and an assertion in a JS/TS test file, a Python test file, and a Go test file, the script prints one line per item with the new-side `file:line` and the right kind; a test fails if a kind or a language is missing, or if a printed line number is the old-side or hunk-start line. (respec 1) The spec has a case for every recognition pattern Scope lists (each of `it(`, `test(`, `.each` rows, `expect(`, `def test_`, `assert`/`self.assert*`, `parametrize`, `subTest`, `func Test`, Go table rows, `t.Error`/`t.Fatal`/`require`/`assert`), so a pattern dropped from the script fails a test.
- [ ] (respec 1) A new test file that is untracked in the checkout (never added or committed) has its items printed; a test fails if only tracked changes are read.
- [ ] (respec 1) A new assertion whose text equals a removed assertion elsewhere in the same file is still printed when no removed line is left to pair with it, while a pure move prints none; a test covers both and fails if text equality alone drops the new assertion.
- [ ] (respec 1) `scripts/allow.sh` writes the rule for the new script, and `tests/acceptance/test_allow_coverage.py` passes with the implementer and review prompts calling it.
- [ ] (rework 1) When the base branch changed a test line after the fork, the script run with that base on the branch prints nothing for that line; a test asserts the base tip differs from the merge-base first, and fails if the two-dot diff is used.
- [ ] (rework 1) Lines inside a Python triple-quoted string or a JS template literal are not items; a test with an untracked `tests/test_s.py` holding `X = """\nassert 1\n"""` expects `[]`.
- [ ] A changed (not only added) assertion line is printed; a test fails if only wholly new lines count.
- [ ] A diff that only moves or re-indents a test prints no item for it; a test fails if the moved lines are listed.
- [ ] A diff touching only non-test files, or no files, prints nothing and exits 0; a diff that changes test files and non-test files lists items from the test files only.
- [ ] A test file of an unrecognized kind is named on stderr as skipped and the exit stays 0; a test fails if it is dropped without a message.
- [ ] Exit codes: 2 on wrong argument count or empty arguments; 1 when `<checkout>` is not a git work tree and when `<base>` does not resolve, with nothing on stdout in either case.
- [ ] The Mutation checks bullet of `agents/implementer.md` asks for one row per printed item (plus rows for claimed cases) naming the item, the break, the failing assertion's `file:line`, and the alternative for a stated choice, and says a break that fails an earlier assertion leaves the item's row empty; no sentence in `agents/implementer.md` still asks for one entry per break.
- [ ] `agents/review.md` Contract has review compare the table with `mutation-items.sh` output for the range under review and files the existing `test` finding for an unmatched, empty, or mismatched row; the statements of the rule in `agents/implementer.md` and `agents/review.md` agree on the unit (each test, row, claimed case, assertion).
- [ ] The `docs/guide.md` GATES row names `mutation-items.sh`.
- [ ] `bash -n` and `shellcheck -S warning` pass on the script, and `commands.lint` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-27

- Scope omitted `scripts/allow.sh`, so `test_allow_coverage.py` would fail, and the "no existing test depends" line was false; the diff source missed untracked files, and the move rule could drop a new assertion equal to a removed one.
- Added the allow.sh rule, CHANGELOG re-run wording, untracked-file reading, one-to-one pairing for the move rule, and criteria for each (recognition patterns all covered).
- No branch work exists yet.

## Rework 1 - 2026-11-27 (review)

### Findings

- `scripts/mutation-items.sh:152-153`: diffs `git diff -U0 <base>` (base tree against work tree), not the merge-base range review reads. When the base moves after the fork, the base's changed test lines show as added items, and a base-added line can pair away a real item. Probe: `feature` changes no test file, `main` later changes `a.test.ts` line 2; `mutation-items.sh . main` prints `a.test.ts:2 assertion expect(1).toBe(1);`, the merge-base form prints nothing.
- `scripts/mutation-items.sh:114-130`: `classify` has no multi-line string state, so lines inside a Python triple-quoted string (and a JS template literal) are reported as items. On this branch's spec it prints `tests/acceptance/test_mutation_items.py:26`, `:27`, `:28`, `:29`, `:32`, `:33`, `:34`, `:36`, and `:56 assertion assert.True(t, true)`. Probe: untracked `tests/test_s.py` with `X = """\nassert 1\n"""` prints `tests/test_s.py:2 assertion assert 1`.
- `tests/acceptance/test_mutation_items.py` (`:100`, `:126`, `:127`, `:172`, `:173`, `:177`, `:181`, `:186`, `:191`): items of the checked unit have no failing break in the implementer's record (`ENG-162-implementer-5.md` Mutation checks). The record also does not use the table format this branch writes into `agents/implementer.md`.

### Required fixes

- [x] `scripts/mutation-items.sh` after line 25: resolve the merge-base, `sha=$(git -C "$top" merge-base "$sha" HEAD) || { echo "mutation-items.sh: no merge-base of $2 and HEAD" >&2; exit 1; }`; update the header (line 10) to "`git diff -U0` against the merge-base of `<base>` and HEAD"; add an acceptance case: commit a test file, branch, advance the base branch with a change to a line of that file, check out the branch, assert the base tip differs from the merge-base, then assert `items(<base branch>) == []` (fails on current line 152).
- [x] `scripts/mutation-items.sh:114-130`: in `classify`, track whether a line opens or stays inside a `"""`/`'''` string (Python) or a backtick template literal (JS) and skip classification inside it; add a recognition case with the probe file above, expected `[]`.
- [x] `tests/acceptance/test_mutation_items.py:100` (helper `assertEqual(done.returncode, 0, ...)`): record break `sys.exit(1)` after the print at script line 181 (returncode 0 -> 1).
- [x] `tests/acceptance/test_mutation_items.py:126`: assert the whole list, `self.assertEqual(self.items(base), ["a.test.ts:1 test it('a', () => {", "a.test.ts:2 assertion expect(1).toBe(1);", "a.test.ts:4 test it('b', () => {", "a.test.ts:5 assertion expect(2).toBe(2);"])`, so the recorded break (diff against HEAD) fails the comparison rather than `IndexError` on `[0]`.
- [x] `tests/acceptance/test_mutation_items.py:127` (`items("HEAD") == []`): record break script line 154 `ls-files --others` -> `ls-files` (value goes from `[]` to the four `a.test.ts` items).
- [x] `tests/acceptance/test_mutation_items.py:172`, `:173`: record breaks: for 173, script line 170 writes the skip message to stdout; for 172, `sys.exit(1)` after the skip message (returncode 0 -> 1).
- [x] `tests/acceptance/test_mutation_items.py:177` row `()`: record a break that fails it: line 22 `$# -eq 2` -> `$# -le 2` (zero args reach `-n $1` under `set -u` and exit 1 instead of 2); the recorded `$# -ge 1` break still exits 2.
- [x] `tests/acceptance/test_mutation_items.py:181` (usage stdout `""`): record break: drop `>&2` on line 22.
- [x] `tests/acceptance/test_mutation_items.py:186` (not-a-worktree row): run and record break: line 24 `exit 1` -> `exit 0` (returncode 1 -> 0).
- [x] `tests/acceptance/test_mutation_items.py:191` (stdout `""` on exit 1): record break: drop `>&2` on line 25 (stdout goes from `""` to the `does not resolve` message for the `no-such-ref` row).
- [x] Rewrite the implementer's Mutation checks record in the table format (item `file:line`, break `file:line` and change, failing assertion `file:line`) against the script's output, after the first two fixes land.

## Rework 2 - 2026-11-27 (review)

Gate bounced: review (report ENG-162-review-8), tip 9e5d0c5992604c33545962bf8a5903b3ccba2e06. Earlier gates passed that tip's ancestors only; none passed this tip beyond review.

Findings:
- `scripts/mutation-items.sh:42` (used at `:123`): `ESCAPED` omits the backtick, so `\`` inside a JS/TS template literal closes it early; later items are dropped and lines inside the literal are reported (probe: `a \` b` literal drops a real `expect(2);`).

Required fixes:
- [x] Replace `ESCAPED` with a per-language escape set (js: backtick, `"`, `'`; py: triple quotes, `"`, `'`; go: `"`, `'`; sh: `"`, `'`, backtick) and test the quote against it at `:123`.
- [x] Add a `RECOGNIZED` row `("js escaped backtick in template literal", "s.test.ts", "const s = `a \\` b\nexpect(1);\n`;\nexpect(2);\n", [(4, "assertion")])`; it must fail when the backtick is removed from the JS escape set.
- [x] Record that break in the implementer's mutation table against the new row.
