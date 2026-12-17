# ENG-240: Check the mutation record against mutation-items.sh before review sees it

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 110 (`scripts/mutation-items.sh` check mode ~70; prose in `agents/implementer.md`, `commands/manage.md`, `agents/review.md`, `docs/guide.md` ~40)
- **Depends on**: ENG-238, ENG-228, ENG-225, ENG-227, ENG-226, ENG-233, ENG-236, ENG-237, ENG-239
- **On merge**: none
- **Source**: GitHub issue #289

## Context

Review currently compares the implementer's `## Mutation checks` table against `mutation-items.sh` output by reading, and five of twelve rework sections were mutation-record findings (a missing item row, a row not on its own line, an empty or `none` failing-line cell, a stale hash). That comparison is mechanical, so it moves into a script the implementer runs before handoff, the manager runs before launching review, and review runs instead of reading.

## Scope

Chore: no behavior the owner sees changes beyond a new script mode; `mutation-items.sh <checkout> <base>` output and exit codes are unchanged, and no pre-existing test assertion is edited.

- `scripts/mutation-items.sh`: add a mode `mutation-items.sh check <checkout> <base> <report> [--skip-hash]`, dispatched on a literal first argument `check`. It reads the `## Mutation checks` section of `<report>` (to the next `##` heading), runs the existing item listing for `<checkout>` and `<base>`, and compares. It prints one line per problem and exits 1, or prints nothing and exits 0. Problems:
  - the section is missing or quotes no `at <sha> <hash>` line;
  - the quoted hash differs from the current one (the record is stale), unless `--skip-hash` is given (review's mode after an acceptance-test report exists);
  - an item has no row: a row is a table line of its own that carries the item's `file:line` token (several items sharing a line of the report, or one row naming two items, leaves the others without a row);
  - a row's last cell is empty, `none`, or `gap`.
  Claim rows (the extra rows per `test` item, which carry the item's `file:line` too) are not checked by the script; only item rows are. The header comment states the mode, its output, and its exit codes (0 clean, 1 problems or an unreadable report or the existing failures, 2 usage). Existing usage rules for the two-argument form stay, including the exit 2 for three arguments whose first is not `check`.
- `agents/implementer.md` (Mutation checks bullet and the step that builds the table): run `check` on the final tip before reporting and fix every line it prints; the report cannot be handed off with a problem standing.
- `commands/manage.md` (the implementer row of Gate order or the section that routes an implementer's `needs_review`): before launching review on an implementer's `needs_review`, run `check` against the newest implementer report (a Plugin script call, alone in its Bash call). A nonzero exit continues the implementer once to fix only the record (the Rules section's resume mechanism, not a rerun), and review runs whatever the second result is, since review repeats the check. This file is at its size cap; keep the added text short and edit only after ENG-238 lands.
- `agents/review.md` (the paragraph that checks the records against `mutation-items.sh` output): replace the by-eye comparison with `check` on the full ticket range against the newest implementer report, adding `--skip-hash` exactly when an earlier acceptance-test report of the ticket exists (the existing skip rule). Each line it prints is a blocking `test` finding, a stale hash being the "stale record" finding. Claim-row checking stays by reading.
- `docs/guide.md` (the GATES row naming `mutation-items.sh`): add the check mode.
- Docs and comments searched (`agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, tests, `scripts/allow.sh`): `scripts/allow.sh` already allows `mutation-items.sh *`, so the new mode needs no rule. `tests/acceptance/test_mutation_items.py` `test_usage_errors` pins the exit 2 for a three-argument call and must keep passing unedited; new cases go in a new test file.

**Out of scope:** checking claim rows; checking that a failing-line cell names the item's own assertion; changing the item listing or hash; `agents/acceptance-test.md`'s own mutation record.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A test for `check` passes a report with one row per item and the current hash, and exits 0 with empty output.
- [ ] A test fails when an item has no row: dropping any one item's row from an otherwise valid report exits 1 and the output names that item's `file:line`; a test fails if only the first item is checked.
- [ ] Two items whose `file:line` tokens appear on one report line count as one row: the other item is reported missing.
- [ ] A row whose last cell is empty, `none`, or `gap` is reported; a row with a real failing `file:line` is not.
- [ ] A report whose quoted hash differs from the current one exits 1 with a stale-record line; with `--skip-hash` the same report exits 0 when rows are complete. A report with no `## Mutation checks` section or no `at` line exits 1.
- [ ] The two-argument listing mode and the usage exit 2 cases (including the pre-existing three-argument case) behave as before; pre-existing tests keep their assertions.
- [ ] `agents/implementer.md`, `commands/manage.md`, and `agents/review.md` each call `check` as Scope says, and review treats its output lines as blocking `test` findings (review-checked prose); `docs/guide.md` mentions the mode.
- [ ] `commands/manage.md` stays within `MANAGE_LIMIT` (`test_load_budget` passes).
- [ ] No INVARIANTS.md regressions

## Open questions

none
