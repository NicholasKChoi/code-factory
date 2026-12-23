# ENG-316 spec-gate report

ticket-lint (`--graph`, `--spec`, origin/main): exit 0, no errors or warnings.

## Notes

- Scope reads check out at origin/main. `scripts/gate.py` `launch_simplify` (line 331), `skipped_trims` and the header brief line (line 67) exist. `batch.py` `Gate.base` (line 430) states the "last bottom-up" rule. `tests/acceptance/test_gate.py` `two()` and the brief assertions (lines 122, 137, 167) exist.
- Doc search agrees with the ticket. The stale statements are `agents/simplify.md` lines 3, 17, 19, 20 and 37, the `scripts/simplify-proof.py` header line 24, and the `gate.py` header line 67. `references/manage/prs.md` line 26 is conditional on the format and is listed.
- `launch_simplify` receives only `(branch, mark)` pairs, so the implementer must pass the member rows or deps in. This is an implementation choice and does not block.
- The relaunch test at test_gate.py line 167 already has a range whose lowest member depends on a member outside the range, so criterion 4 is reachable.

## Spec gaps

- Scope / criteria 1-4 - the brief line's new format is unspecified. The ticket says the line "names" the base branch but not where or how: a fourth field, a `base=<branch>` token, or something else. The tests assert exact brief rows, and `simplify.md` must parse the line. The implementer would pick a format, and the prose and the tests could disagree. - Fix: state the format in Scope as a contract. For example, a member with a base gets one trailing field `base=<branch>` after the mark, and a member with none keeps today's three fields. The `gate.py` header, the `simplify.md` Inputs and the tests then all quote the same rule.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
