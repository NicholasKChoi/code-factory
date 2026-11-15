# ENG-017: Make graph.sh list work without column arguments

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 3 (scripts/graph.sh argument packing; tests and CHANGELOG excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item from the ENG-002 tech-lead review; `test_list_without_columns_prints_ids` in tests/acceptance/test_graph.py, an expected failure

## Context

The usage header of `scripts/graph.sh` says `list [col ...]` prints the id plus any named columns, so the columns are optional. `graph.sh <file> list` instead exits 1 with `unknown column: `.

### Cause

In `scripts/graph.sh`, `args=$(printf '%s\037' "$@")` runs with no positional arguments for a bare `list`. `printf` with a format and no arguments still runs the format once with an empty string, so `args` is a single `\037`. The awk `BEGIN` block computes `na = split(args, a, "\037") - 1`, which is 1 instead of 0, and `a[1]` is the empty string. The `list` branch then rejects that empty name as an unknown column. The other commands always have at least one argument, so only `list` reaches this. The acceptance case was recorded as an expected failure instead of being fixed, so no gate flagged it.

## Scope

- `scripts/graph.sh`: pack `args` so that zero arguments yield zero entries in awk (for example, build the string only when `$#` is greater than 0). Keep the packing for one or more arguments unchanged.
- `tests/acceptance/test_graph.py`: remove the `@unittest.expectedFailure` decorator and its comment from `test_list_without_columns_prints_ids`, so it runs as a normal test.
- `tests/acceptance/test_graph.py` `test_rejected_inputs_leave_graph_unchanged`: for the `"unknown column on list"` case, also assert that stderr names the rejected column. Every other case keeps its current assertions.
- `CHANGELOG.md` `## Unreleased`: the `tests/acceptance/` entry says one case is an expected failure (`graph.sh list` with no columns exits 1); that sentence becomes untrue, so drop it. Add an Unreleased entry for the fix: `graph.sh list` with no columns prints the ids and exits 0.
- Check that the `graph.sh` usage header and any other doc that describes `list` still match the behavior (the header already says `[col ...]`).

**Out of scope:** other graph.sh commands, changes to the output format of `list`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `graph.sh <file> list` with no columns exits 0 and prints one line per row holding only its id; `test_list_without_columns_prints_ids` runs as a normal test and passes, and fails at the base.
- [ ] `list` with one or more column names prints the same output as before; the existing cases keep passing.
- [ ] (respec 1) `list` with an unknown column exits non-zero, leaves the graph unchanged, and its stderr names the column; the `"unknown column on list"` case asserts the stderr, and fails if the column name is dropped from the message.
- [ ] (respec 1) `CHANGELOG.md` `## Unreleased` no longer says any acceptance case is an expected failure, and has an entry saying `graph.sh list` with no columns prints the ids and exits 0.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: Scope said no doc change was expected, missing the CHANGELOG expected-failure sentence and the required Unreleased entry; criterion 2 claimed an existing case checks the column is named, but none does.
- Changed: Scope adds the CHANGELOG edit and a stderr assertion on the `"unknown column on list"` case; criterion 2 split into output-unchanged and unknown-column criteria, plus a CHANGELOG criterion.
- No branch work exists yet; nothing to keep or discard.
