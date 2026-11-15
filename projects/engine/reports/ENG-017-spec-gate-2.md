# ENG-017 spec gate 2

**Verdict: READY**

Checked at origin/main (after `git fetch origin`).

## Prior gaps, now closed

1. CHANGELOG: Scope now drops the expected-failure sentence and adds an Unreleased entry. The sentence exists at CHANGELOG.md lines 60-61 and is quoted accurately.
2. Unknown-column criterion: Scope now adds a stderr assertion to the `"unknown column on list"` case. At the base, `graph.sh list nope` writes `unknown column: nope` to stderr through `fail()`, so the assertion can pass after the change and fails if the name is dropped.

## Verified

- Cause matches the code: `args=$(printf '%s\037' "$@")` at graph.sh line 30, awk `BEGIN { na = split(args, a, "\037") - 1 }` at line 55, and the `list` unknown-column check at line 71.
- `test_list_without_columns_prints_ids` carries `@unittest.expectedFailure` at line 115, so the criterion that it fails at the base holds.
- Other commands require at least one argument, so the fix touches only `list`. No other test depends on bare `list`.
- Risk low, Invariants none, On merge none, Unverified assumptions none (no external service), no diagram needed, no overlapping open ticket, and size is about 3 lines.

## Notes

- The Source line cites a BACKLOG.md item that no longer exists. This is harmless.
