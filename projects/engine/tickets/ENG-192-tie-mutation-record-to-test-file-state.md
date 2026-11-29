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

- `scripts/mutation-items.sh`: print a first stdout line `at <HEAD sha> <hash>` before the item lines, always (also when the diff adds no item). `<hash>` covers the content of the diff against the merge-base restricted to test files (same recognition as `language()`), plus the path and content of every untracked, non-ignored test file; it changes when any test file is edited, amended, or added after the previous run and is equal for two runs over the same test-file state. A non-test-file edit does not change it. Update the header (Output, "Prints nothing" sentence) and keep the exit codes.
- `scripts/verdict.py`: for agent `implementer` only (not `docs`), a `needs_review` report whose `## Mutation checks` section holds a markdown table is Unparsed when a data row (not the header or `|---|` separator) has an empty last cell or one whose text is `none` or `gap` (case-insensitive, after trimming); the failing-line cell is the last cell. A last cell of `n/a` stays allowed. The exit-3 reason names the row. Rows outside that section and reports without a table are unaffected; other verdict words are unaffected. Document the rule in the header's cross-field list.
- `agents/implementer.md` Report, Mutation checks: quote the `at` line of the `mutation-items.sh` run the table was built from; before handoff run it again at the final tip; when the hash differs from the quoted one, rebuild the table and re-run the breaks for every item whose line or text changed. State that a row's failing-line cell is never empty, `none`, or `gap`, and that a stated gap is a rewrite or delete, not a handoff.
- `agents/review.md` (the mutation-record check around `mutation-items.sh`): run `mutation-items.sh` over the ticket's full range (the task base, also in delta mode, since the hash is per range) and compare its `at` hash with the one quoted in the newest implementer report's Mutation checks. A difference is one blocking `test` finding "stale record", and the rows are not checked line by line. Equal hashes keep the current row-by-row check.
- `docs/guide.md` GATES row: the `mutation-items.sh` description says it prints one line per item; it must also name the `at` line.
- Existing tests: `tests/acceptance/test_mutation_items.py` tests of item lines keep their expectations and drop the `at` line in the helper; any test of the no-item output gets the new expected value (only the `at` line). Tests of other scripts or agents that read `mutation-items.sh` output are listed by the implementer (search found none outside this file).

**Out of scope:** detecting staleness from production-code edits; requiring the `at` line in `verdict.py`; changing the `docs` agent; changing item recognition.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `mutation-items.sh` prints `at <sha> <hash>` as its first line, also with no item (a test fails if the line is missing or comes after items); the item lines after it are unchanged.
- [ ] The hash differs after each of: editing a test file, amending a test-file edit into the commit with the same HEAD content otherwise, and adding an untracked test file; it is equal on two runs over the same state and does not change when only a non-test file changes (a test per case; a test fails if the hash covers only HEAD or only the item lines).
- [ ] `verdict.py implementer` exits 3 naming the row for a `needs_review` report whose Mutation checks table has a row with an empty, `none`, or `gap` last cell, and exits 0 for the same report with `n/a` or a file:line there; a row elsewhere in the report, and a non-`needs_review` word with such a row, do not fail (tests cover each, and the docs agent is not affected).
- [ ] `agents/implementer.md` states the quote of the `at` line, the re-run before handoff, the rebuild on a differing hash, and the no-empty-row rule; `agents/review.md` states the "stale record" `test` finding on a differing hash and skips the line-by-line check then (review-checked prose; a scenario: a report quoting hash A while the tip yields hash B must yield one `test` finding and no per-row findings).
- [ ] `docs/guide.md` describes the `at` line; no `agents/` or `docs/` statement still says `mutation-items.sh` prints only item lines.
- [ ] Existing tests keep their assertions on item lines.
- [ ] No INVARIANTS.md regressions

## Open questions

none
