# ENG-192: Tie the mutation record to the test-file state it was taken at

- **Type**: Bug
- **Component**: engine
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 70 (`scripts/mutation-items.sh` hash line ~25, `scripts/verdict.py` Mutation checks rule ~35, prose in `agents/implementer.md`, `agents/review.md`, `docs/guide.md` ~10; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #260; BACKLOG item "Mutation record goes stale when a test file changes after it is taken" (discovery standalone 2026-11-29)

## Context

The implementer's mutation record cites test lines, but nothing ties it to the test-file state it was taken at, so an edit made after the breaks ran (an amend, or the deletion the mutation rule itself requires) leaves rows pointing at old lines and neither the implementer nor `scripts/verdict.py` notices; review finds it a cycle later. `agents/implementer.md` Report says to build the table from `mutation-items.sh` "run after your last edit", but `scripts/mutation-items.sh` prints only item lines, so the rule has no check. `scripts/verdict.py` `rule_implementer` checks only `tip`/`reason`, so a `needs_review` report with an empty row or a declared "gap" row parses. Neither the existing tests nor the gates cover this: `tests/acceptance/test_mutation_items.py` pins item lines only, `tests/acceptance/test_verdict.py` has no Mutation checks case, and `agents/review.md` walks the rows against the diff by eye. A record stale because of a production-code edit (not a test-file edit) is not detected by this ticket.

### Cause

`scripts/mutation-items.sh` emits no marker of the test-file state, and `scripts/verdict.py` `rule_implementer` does not read the report's `## Mutation checks` table. Three review cycles resulted (SCH-046, SCH-052, SCH-045 in the issue); SCH-045's disabled-row case is only partly addressed here (its disabled rows have their own `row` items, but whether a break fails each on its own line stays the implementer's job).

Docs: `docs/guide.md` GATES row (`mutation-items.sh`)

## Scope

- `scripts/mutation-items.sh`: print a first stdout line `at <HEAD sha> <hash>` before the item lines, always (also when the diff adds no item). `<hash>` is taken over the final test-file state, not diff text: the sorted (path, final content) pairs of every test file (same recognition as `language()`) that differs from the merge-base, counting modified, added (tracked, staged, or untracked and non-ignored), and deleted files (a deleted file contributes its path with a deletion marker). It changes when any test file is edited, amended, added, or deleted after the previous run, and is equal for two runs over the same test-file state, including before and after that state is committed. A non-test-file edit does not change it. Update the header (Output, "Prints nothing" sentence) and keep the exit codes.
- `scripts/verdict.py`: for agent `implementer` only (not `docs`), a `needs_review` report whose `## Mutation checks` section holds a markdown table is Unparsed when a data row (not the header or `|---|` separator) has an empty last cell or one whose text is `none` or `gap` (case-insensitive, after trimming); the failing-line cell is the last cell. A last cell of `n/a` stays allowed; the `none`/`gap` test is whole-cell equality after trimming and a trailing period (`none.` counts, `gap: reason` does not equal `gap` and is read as text). The exit-3 reason names the row. Rows outside that section, a Mutation checks section with no table (for example a `none run (rename only)` line), and a section holding a table plus prose (only the table rows are checked) are unaffected; other verdict words are unaffected. Document the rule in the header's cross-field list.
- `agents/implementer.md` Report, Mutation checks: quote the `at` line of the `mutation-items.sh` run the table was built from; before handoff run it again at the final tip; when the hash differs from the quoted one, rebuild the table and re-run the breaks for every item whose line or text changed. Require the record under a `## Mutation checks` heading, a table whose column order ends with the failing-line cell (the alternative substituted for a stated choice goes before it, or in the break cell). State that a row's failing-line cell is never empty, `none`, or `gap`, and that a stated gap is a rewrite or delete, not a handoff.
- `agents/review.md` (the mutation-record check around `mutation-items.sh`): run `mutation-items.sh` over the ticket's full range (the task base, also in delta mode, since the hash is per range) and compare its `at` hash with the one quoted in the newest implementer report's Mutation checks (one sentence there says why the newest report suffices: each report's hash covers the whole range, so it also vouches for the rows of earlier reports). A difference is one blocking `test` finding "stale record", and the rows are not checked line by line. Equal hashes keep the current row-by-row check. When an earlier acceptance-test report of the ticket exists (`$PROJECT_DIR/reports/<id>-acceptance-test-<n>.md`), its commits changed test files after the implementer's record, so the hash cannot match; review then skips the hash comparison and keeps the row-by-row check of the implementer's rows (the existing rule that excludes the tests that report names as its own), and raises no "stale record" finding from the hash.
- `docs/guide.md` GATES row: the `mutation-items.sh` description says it prints one line per item; it must also name the `at` line.
- Existing tests: `tests/acceptance/test_mutation_items.py` tests of item lines keep their expectations and drop the `at` line in the helper; any test of the no-item output gets the new expected value (only the `at` line). Tests of other scripts or agents that read `mutation-items.sh` output are listed by the implementer (search found none outside this file).

**Out of scope:** detecting staleness from production-code edits; requiring the `at` line in `verdict.py`; changing the `docs` agent; changing item recognition.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `mutation-items.sh` prints `at <sha> <hash>` as its first line, also with no item (a test fails if the line is missing or comes after items); the item lines after it are unchanged.
- [ ] (respec 2) The hash is equal before and after committing the same test-file state: an uncommitted edit, a staged edit, and a new untracked test file each give the same hash once committed (a test per case; a test fails if the hash covers raw diff text or `index` header lines), and a deleted test file is included and changes the hash.
- [ ] (respec 1) The hash differs after each of: editing a test file, a run before and a run after amending a test-file edit into the commit (the hash after the amend differs from the hash before the edit's run at the previous state, and a test fails if the hash covers only HEAD), and adding an untracked test file; it is equal on two runs over the same state and does not change when only a non-test file changes (a test per case; a test fails if the hash covers only HEAD or only the item lines).
- [ ] (respec 1) `verdict.py implementer` exits 3 naming the row for a `needs_review` report whose Mutation checks table has a row with an empty, `none`, or `gap` last cell, and exits 0 for the same report with `n/a` or a file:line there; a `needs_review` report whose Mutation checks section has no table exits 0, a cell `none.` exits 3 and `gap: reason` is not treated as `gap` (a test per case); a row elsewhere in the report, and a non-`needs_review` word with such a row, do not fail (tests cover each, and the docs agent is not affected).
- [ ] (respec 1) `agents/implementer.md` states the quote of the `at` line, the re-run before handoff, the rebuild on a differing hash, and the no-empty-row rule; `agents/review.md` states the "stale record" `test` finding on a differing hash and skips the line-by-line check then (review-checked prose; a scenario: a report quoting hash A while the tip yields hash B must yield one `test` finding and no per-row findings; a second scenario: a ticket with an earlier acceptance-test report that committed test files yields no "stale record" finding and keeps the row-by-row check). `agents/implementer.md` requires the `## Mutation checks` heading and the failing-line cell last (review-checked prose).
- [ ] `docs/guide.md` describes the `at` line; no `agents/` or `docs/` statement still says `mutation-items.sh` prints only item lines.
- [ ] Existing tests keep their assertions on item lines.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: review hash comparison vs later acceptance-test commits, the implementer record heading and column order, and the no-table and `none.`/`gap: reason` cases.
- Changed: Scope for `agents/review.md` and `agents/implementer.md`, `verdict.py` cell rule, criteria 2, 3, 4 (tagged below).
- Stands: no branch work yet.

## Re-spec 2 - 2026-11-29

- Underspecified: the hash was defined over diff text plus untracked content, so the same test-file state hashed differently before and after committing.
- Changed: Scope hash definition (final sorted path and content, deletions included), new criterion for equality across commit, Scope note on newest-vs-all implementer reports in review.md.
- Stands: no branch work yet.

## Rework 1 - 2026-11-29 (review)

Findings: scripts/mutation-items.sh:207-214 `state_hash` opens directory paths (a submodule gitlink or directory symlink under a test dir) and exits 1 where the base script exits 0.
Review passed tip 09637ec6e18db7b120c15a9f7e447db77173c4ff; no other gate had passed it.

### Required fixes

- [x] scripts/mutation-items.sh:207-214 - In `state_hash`, do not `open()` a path that is a directory (a submodule gitlink or a directory symlink under a test dir). Hash it by its state instead, for example the path plus `git -C <path> rev-parse HEAD`, or the path plus a `directory` marker. Keep exit 1 only for an unreadable regular file and list that cause in the header's `Exits:` line. Add a test_mutation_items.py case: a diff that adds a submodule under `tests/` exits 0 with an `at` first line. It fails today with exit 1 and `cannot read tests/<path>`.
