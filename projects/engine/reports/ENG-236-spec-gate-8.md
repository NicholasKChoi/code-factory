# ENG-236 spec gate (report 8)

Read at origin/main (fetched). Both dependencies are integrated (ENG-234, ENG-238), so I read the base directly.
ticket-lint: no errors. The sibling-overlap warnings (ENG-225, 226, 227, 228, 233, 239) are answered by the Ordering bullet and the headroom rule. The review-only warning on criterion 108 is on doc and prompt text, which a reviewer may confirm.

## Notes

- ENG-238 is in: `MANAGE_LIMIT` is 180000 and manage.md is 175132 bytes at origin/main, so there is 4868 bytes of headroom. The headroom rule in criterion 109 can hold.
- Grounding re-checked. The `declines.py` header and the `FINAL` and `RETRYABLE` sets match. The `merge.sh` decline header sentence names `checks-failed` among the head-blind classes. The manage.md `next` step 2 bullet (line 1149), the Repeat rule (line 1939), Accepted cost (line 1316), and step 0.5 Behind PRs (line 1242) all exist as described. The test sites exist: `test_next.py` lines 589 and 773, `test_merge.py` line 265. The permission text sites exist in `allow.sh` line 14, `init.md` line 186, `upgrade.md` line 54, and the guide lines 496 and 151.
- The hotspots all have a test-backed criterion: expected_head_sha and one PUT (98), dedupe at the base tip (100), no repeat PUT and the unmoved head (101), the write failing after the push (104), the checkpoint read before any `gh` call (105), and the row and decline checks before the first `gh` call (99).
- Item 17: the ticket adds no exception clause against a rule stated elsewhere. Item 12: the checkpoint is internal state with flat fields. Item 15: Unverified assumptions covers update-branch, compare, and `gh pr view`.
- The dedupe must match `refresh: #<pr>` exactly, so `#12` does not match `#123`.

## Verdict
verdict: READY
