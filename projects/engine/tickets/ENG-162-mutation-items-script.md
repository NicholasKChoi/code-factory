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

- New `scripts/mutation-items.sh <checkout> <base>` (usage header and exit codes stated in the header, `set -euo pipefail`, the style of `scripts/tree-record.sh`). It reads `git -C <checkout> diff -U0 <base>` restricted to test files and prints one line per item the diff adds or changes, in the form `file:line kind text`, where `line` is the new-side line, `kind` is `test`, `row`, or `assertion`, and `text` is the added source line trimmed. It prints nothing and exits 0 when the diff adds no item. Exit 2 on usage; exit 1 when `<checkout>` is not a git work tree or `<base>` does not resolve.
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
