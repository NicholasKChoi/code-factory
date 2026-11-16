# ENG-061 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main (fetched): scripts/checks-evidence.sh, tests/acceptance/test_checks_evidence.py, commands/manage.md lines 835-838 and 1125.

## Gaps

1. Scope / criteria 1 and 2 - "extracted the way manage.md's Head pin reads it" names no extraction rule.
   - manage.md (lines 838, 1125) says only "the SHA after `qualified at`". It does not anchor the match.
   - The script's not-qualified lines (`#12: not qualified at <sha> (...)`, lines 51, 59, 60) contain the substring `qualified at <sha>`.
   - A faithful bare-substring extraction therefore matches them, so criterion 2 ("not read as qualified by the pin extraction") cannot hold under the rule the ticket cites. The implementer must invent the rule.
   - Proposed fix: state the rule in Scope. The test helper treats a line as qualified only when it matches the anchored form `^#<pr>: qualified at (\S+)`, which is the script's contract of "the one output line on exit 0".
     - Each exit-0 case asserts the capture group equals the stub's head, in both the logged-GREEN and checks-passed paths.
     - Each non-zero case asserts the anchored pattern does not match and the line contains `not qualified at <head>`.
   - Optionally add a note that manage.md's wording is looser than the test's rule (see Notes).
   - Not owner-only; the ticket author can close it.

## Checked and fine

- Files and the `test_decisions` table exist. Both exit-0 paths (cases 2 and 6) and the exit 3 and exit 1 (ci-wait failure) cases are in the table.
- Exit 124 is NOT in `test_decisions`. It is the separate `test_7_checks_pending_at_the_bound_exit_124_and_leave_no_process`, and Scope says "extend the table ... cases it already has cover ... the non-zero ones". Name test_7 explicitly (it is slow and uses a HANG stub) so the implementer does not guess.
- Scope names no existing test that depends on changed behavior; no code change, so no stale docs. Risk low is right, On merge `none` is right, Unverified assumptions `none` is right (stub gh is a local fake of an already-owned script contract), and there is no overlap with other open tickets.
- The mutation criterion can fail: the script's wording at lines 45 and 58 is as described.

## Notes

- manage.md's unanchored "after `qualified at`" would also take a SHA from a declined PR's line if read literally. Consider a BACKLOG item to anchor it in manage.md (out of scope here).
- The ticket Context says the line is printed "in two places"; it is accurate (lines 45 and 58), but the script also has three not-qualified lines (51, 59, 60). The Scope's "exit 3, 124, ci-wait failure" covers all three.
