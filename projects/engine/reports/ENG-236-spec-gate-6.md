# ENG-236 spec gate (report 6)

Read at origin/main (fetched). The dependency ENG-234 has no branch; I read its ticket for overlap.
ticket-lint: no errors. The sibling-overlap warnings (ENG-225, 226, 227, 228, 233) are answered by the ticket's Ordering bullet and the no-growth byte rule. The one review-only warning (criterion 108) is on doc and prompt text, which a reviewer may confirm.

## Notes

- Both gaps of report 4 are closed in re-spec 2. Criteria 103 and 104 cover the checkpoint write creating a missing `openPRs` or entry, and a write that fails after the PUT. The `test_next.py` bullet now states how ENG-234's added `checks-failed` rows move.
- Grounding re-checked at origin/main. `declines.py` (`FINAL`, `RETRYABLE`, `prints`, `fires`, header), the `merge.sh` header lines 27 to 30, and manage.md lines 1931 and 1941 match the ticket's quotes. The test sites match: `test_merge.py` 127 and 217, `test_next.py` 559, 587, 590, 594, 747, 771. The `checks-failed` rows without a carried head (559, 590, 594, 747) keep non-firing, as Scope says. `MANAGE_LIMIT` is 175146 and manage.md is 175139 bytes, so the no-growth rule has 7 bytes of slack and needs the cuts Scope names.
- The hotspots all have a test-backed criterion. `expected_head_sha` and the exactly-one PUT are in criterion 98. The failed-at-tip dedupe is in 100. The no-second-PUT and the unmoved-head wait are in 101. The unrecorded-after-push case is in 104. The checkpoint read before any `gh` call is in 105. The row and decline checks before the first `gh` call are in 99.
- Item 17: no new exception clause is added against a rule stated elsewhere. Item 12: the checkpoint read is internal state and the inputs are flat. Item 15: the Unverified assumptions list covers the update-branch, compare, and `gh pr view` behavior.
- The dedupe matches `refresh: #<pr>` lines, so `#12` must not match `#123`. The implementer should match the number exactly.

## Verdict
verdict: READY
