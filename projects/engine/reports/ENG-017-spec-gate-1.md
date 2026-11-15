# ENG-017 spec gate 1

**Verdict: NEEDS_SPEC** (one small gap, no owner gap)

Checked at origin/main.

## Gaps

1. Docs / Scope - CHANGELOG.md still says (Unreleased, lines ~58-61) "One case is an expected failure: `graph.sh list` with no columns exits 1 although its header says the columns are optional." The ticket makes that sentence untrue, and CLAUDE.md requires each change to add an entry to `## Unreleased`. Scope only says "no doc change is expected". An implementer would leave the stale sentence or guess. Fix: add to Scope: "`CHANGELOG.md`: drop the expected-failure sentence from the acceptance-harness entry and add an Unreleased entry saying `graph.sh list` with no columns prints the ids and exits 0."

2. Acceptance criterion 2 - "`list` with an unknown column still exits non-zero and names the column; the existing cases for both keep passing." The existing case (`"unknown column on list"` in `test_rejected_inputs_leave_graph_unchanged`) asserts only a non-zero exit and an unchanged graph, so nothing existing checks that the column is named. Fix: either drop "and names the column", or have Scope add an assertion that stderr contains the column name (for example `unknown column: nope`) to that test.

## Verified (no gap)

- Grounding: `scripts/graph.sh` `args=$(printf '%s\037' "$@")` and the awk `BEGIN { na = split(args, a, "\037") - 1 }` exist as the Cause describes. The bare `list` fails with `unknown column: ` as stated. The usage header says `list [col ...]`. `test_list_without_columns_prints_ids` exists with the `@unittest.expectedFailure` decorator and comment at line 115.
- Other commands (`get`, `archive`, `set`, `add`) require at least one argument, so the fix affects only `list`.
- Callers: `checkout.sh clean` calls `list branch status` with columns, so it is unaffected.
- Contracts, Invariants, On merge, Risk (low; `graph.sh` is not in `criticalPaths`), Diagrams, Depends-on, Open questions, throwaway work, and Unverified assumptions (none: no external service) are fine. Size is about 3 lines.
- No other test depends on the bare-`list` behavior.

## Notes

- The `Source` line cites a BACKLOG.md item, but BACKLOG.md no longer has one. This is harmless.
