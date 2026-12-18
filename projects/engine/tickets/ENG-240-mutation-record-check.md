# ENG-240: Check the mutation record against mutation-items.sh before review sees it

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 140 (`scripts/mutation-items.sh` check mode ~100: report parsing, item-row matching, newest-report pick, hash compare; prose in `agents/implementer.md`, `commands/manage.md`, `agents/review.md`, `docs/guide.md` ~40)
- **Depends on**: ENG-238, ENG-228, ENG-225, ENG-227, ENG-226, ENG-233, ENG-236, ENG-237, ENG-239
- **On merge**: none
- **Source**: GitHub issue #289

## Context

Review currently compares the implementer's `## Mutation checks` table against `mutation-items.sh` output by reading, and five of twelve rework sections were mutation-record findings (a missing item row, a row not on its own line, an empty or `none` failing-line cell, a stale hash). That comparison is mechanical, so it moves into a script the implementer runs before handoff, the manager runs before launching review, and review runs instead of reading.

## Scope

Standalone Chore by owner decision: this ticket adds factory-internal gate behavior (a new script mode, a manager continue of the implementer, blocking review findings from the script's output), and the owner chose to ship it as a Feature-sized standalone Chore now rather than plan it as a milestone Feature. Outputs that exist today do not change: `mutation-items.sh <checkout> <base>` output and exit codes stay as they are, and no pre-existing test assertion is edited.

- `scripts/mutation-items.sh`: add a mode `mutation-items.sh check [--skip-hash] [--skip-item <file:line>]... <checkout> <base> <report>...`, dispatched when the first argument is literally `check` and at least three arguments are given (a two-argument call whose first argument is `check` stays the listing mode, with `check` as the checkout path). It runs the existing item listing for `<checkout>` and `<base>`, reads the `## Mutation checks` section (to the next `##` heading) of each `<report>`, and compares. It prints one line per problem and exits 1, or prints nothing and exits 0.
  - **Reports**: one or more implementer reports of one ticket, in any order. The newest is the one whose file name ends in the highest `-<n>.md` number (numeric, so `-10` is newer than `-9`); a report name without that ending is a usage error. Only the newest report's `at` line is read; rows are read from every report, since a rework report holds only the rows it re-ran.
  - **Skipped items**: each `--skip-item <file:line>` (repeatable) removes the listed item whose `file:line` equals it exactly from the set that needs a row, so a skipped item with no row is not reported; an item not named still is. A skip that names no listed item is ignored. Review uses it for the items of tests an earlier acceptance-test report names as its own, since acceptance-test keeps their record.
  - **Item row**: a markdown table line in a report's `## Mutation checks` section, not the header line or the `|---|` separator, whose first cell, trimmed and with one pair of surrounding backticks removed, equals the item's `file:line` exactly (whole-cell match: an item at line 1 of a file does not match an item at line 12 of the same file, and a cell naming two items matches neither). A `file:line` in any other cell (break, alternative, failing line) never makes a row for that item.
  - **Claim row**: a table line whose first cell, trimmed and backticks removed, is the word `claim`, whitespace, then the item `file:line`. It is never an item row and the script checks nothing else about it.
  - **Problems**:
    - the newest report has no `## Mutation checks` section, or the section quotes no `at <sha> <hash>` line, when the listing prints at least one item (a listing with no items needs no record);
    - the newest report's quoted hash differs from the listing's hash (a stale record), unless `--skip-hash` is given (review's mode after an acceptance-test report exists);
    - an item not skipped by `--skip-item` has no item row in any report whose last cell is a failing line, the output line naming the item's `file:line`;
    - an item row's last cell is empty, `none`, or `gap` (trimmed, case-insensitive, a trailing period ignored, the rule `scripts/verdict.py` applies to the same cell); this applies to item rows only.
  - The header comment states the mode, the `--skip-item` rule, the item-row and claim-row definitions, the newest-report rule, its output, and its exit codes (0 clean; 1 problems, an unreadable report, or the listing's existing failures; 2 usage, including `check` with no report, an empty argument, or a report name without the `-<n>.md` ending). Existing usage rules for the two-argument form stay, including the exit 2 for three arguments whose first is not `check`.
- `agents/implementer.md` (the Mutation checks report bullet and the paragraph that builds the table): state that each item row's first cell is the item `file:line` alone, and that a claim row's first cell is `claim <file:line>`, the marker the script recognizes. After writing the report and before handing off, run `check` on the final tip against every implementer report of the ticket including the new one, and fix every line it prints; the report is not handed off with a problem standing.
- `commands/manage.md` (the section that routes an implementer's `needs_review`, or the implementer row of Gate order): before launching review on an implementer's `needs_review`, run `check` against every implementer report of the ticket (a Plugin script call, alone in its Bash call). A nonzero exit continues the implementer once to fix only the record (the Rules section's resume mechanism, not a rerun), and review runs whatever the second result is, since review repeats the check. The file is near `MANAGE_LIMIT` in `tests/acceptance/test_load_budget.py` (about 3.5 KB of headroom at the base); keep the added text short.
- `agents/review.md` (the paragraph that checks the records against `mutation-items.sh` output, and the claim-row sentence before it): replace the by-eye comparison of item rows and the hash with `check` on the full ticket range against every implementer report of the ticket, adding `--skip-hash` exactly when an earlier acceptance-test report of the ticket exists (the existing skip rule), and one `--skip-item` for each item the listing prints that belongs to a test such a report names as its own (the existing rule that those tests' record stays acceptance-test's check). The paragraph's current delta-mode instruction (run the listing on the delta range, where the newest implementer report must hold the delta's rows) goes: `check` always runs on the full ticket range against every implementer report, and the prose says so. Each line it prints is a blocking `test` finding, a stale hash being the "stale record" finding. Claim-row checking, and whether a break was run against code that changed after it was recorded, stay by reading; the claim-row sentence names the `claim <file:line>` marker.
- `docs/guide.md` (the GATES row naming `mutation-items.sh`): add the check mode; the row's statement that the implementer's record "matches row for row" becomes a check the script runs.
- Docs and comments searched (`agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, the templates, `scripts/`, tests): the sites above are every prose site naming `mutation-items.sh` or claim rows (`agents/acceptance-test.md` keeps its own record, out of scope). `scripts/allow.sh` already allows `mutation-items.sh *`, so the new mode needs no rule. `scripts/verdict.py` keeps its own last-cell rule unchanged. `tests/acceptance/test_mutation_items.py` `test_usage_errors` pins the exit 2 for a three-argument call and must keep passing unedited; new cases go in a new test file.

**Out of scope:** checking claim rows; checking that a failing-line cell names the item's own assertion; changing the item listing or hash; `agents/acceptance-test.md`'s own mutation record; `scripts/verdict.py`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A test for `check` passes a report with one item row per item and the current hash, and exits 0 with empty output.
- [ ] A test fails when an item has no row: dropping any one item's row from an otherwise valid report exits 1 and the output names that item's `file:line`; a test fails if only the first item is checked.
- [ ] (respec 1) A row whose first cell names two items is a row for neither: both items are reported missing.
- [ ] (respec 1) An item that has only a claim row (`claim <file:line>`) and no item row is reported missing.
- [ ] (respec 1) Item tokens match the whole first cell: when one file has items at line 1 and line 12, a row for either one does not cover the other.
- [ ] (respec 1) An item's `file:line` appearing in another row's break or failing-line cell does not cover that item: it is reported missing.
- [ ] (respec 1) An item row whose last cell is empty, `none`, or `gap` is reported; one with a real failing `file:line` is not; a claim row with such a last cell is not reported.
- [ ] (respec 1) With two reports, an item whose only item row is in the older report is not reported, and the hash compared is the one in the report with the higher `-<n>.md` number, also when it is passed first and when the numbers are `-9` and `-10`.
- [ ] A report whose quoted hash differs from the current one exits 1 with a stale-record line; with `--skip-hash` the same report exits 0 when rows are complete. A newest report with no `## Mutation checks` section or no `at` line exits 1 when the listing has items.
- [ ] (respec 2) With `--skip-item` naming one item, that item with no row is not reported, while another item with no row and not named is still reported; a `--skip-item` for line 1 of a file does not skip an item at line 12 of that file.
- [ ] The two-argument listing mode and the usage exit 2 cases (including the pre-existing three-argument case) behave as before; pre-existing tests keep their assertions.
- [ ] (respec 2) `agents/implementer.md`, `commands/manage.md`, and `agents/review.md` each call `check` against every implementer report of the ticket as Scope says; implementer.md and review.md name the `claim <file:line>` marker and the item row's first-cell rule; review passes `--skip-item` for the items of tests an earlier acceptance-test report names as its own, and runs `check` on the full ticket range also in delta mode; review treats `check` output lines as blocking `test` findings (review-checked prose); `docs/guide.md` mentions the mode.
- [ ] `commands/manage.md` stays within `MANAGE_LIMIT` (`test_load_budget` passes).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-17

- Underspecified: the item row was defined as any line "carrying" the item's `file:line`, which claim rows, break cells, and prefix tokens (line 1 inside line 12) all satisfy; the Type claimed no behavior change while adding gate behavior; and checking only the newest report contradicted review's rule that a rework report holds only the rows it re-ran.
- Changed: an item row is now a whole-cell match on the first cell, a claim row is marked `claim <file:line>` (named in implementer.md and review.md), and the empty/`none`/`gap` check covers item rows only; `check` takes every implementer report, reading the hash from the highest-numbered one; Type stays Chore by owner answer, recorded in Scope; new criteria cover each case.
- Branch work: none; the ticket has no branch yet.

## Re-spec 2 - 2026-12-17

- Underspecified: `check` required a row for every listed item, but on a later review the items of tests an earlier acceptance-test report names as its own have no implementer row, so each would be a false blocking finding; review.md's delta-range instruction was left in place.
- Changed: `check` takes a repeatable `--skip-item <file:line>` (exact match) that review passes for those items, with a criterion for skipped and unskipped items; review.md's prose drops the delta-range instruction for the full-range `check`.
- Branch work: none; the ticket has no branch yet.
