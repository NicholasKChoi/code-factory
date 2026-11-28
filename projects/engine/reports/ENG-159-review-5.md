# ENG-159 review 5

Branch eng-159-run-pass-lock-owner, tip e7f6a780a26a46f8476569a9c5d7479fa7aa9e6b, base main. Delta mode against 9938409c (review 3's tip, which I bounced).

Verdict: APPROVE

## Blocking findings
None.

## Required fixes from review 3 (rework 1)
- Still-held assertion: added at tests/acceptance/test_run_pass.py:950-951. It reads `lock.sh status` right after the run and asserts the owner is `acceptance-session`. It sits before the `returncode` assertion. At the base the pass re-acquires and releases the lock, so status is empty and `json.loads` raises. Implementer report 4 break 1 records that failure on this line. Landed.
- `lock held` assertion break: report 4 break 2 changes `lock held` to `lock busy` at run-pass.py:1252. It fails only `assertIn("lock held", ...)`. Landed.
- `calls() == []` is deleted. The delta touches only that test file; nothing else changed.
- The `returncode == 1` assertion is unchanged since review 3. Its failing break (`10 != 1`) is in implementer report 2, mutation 1, and still applies.

## Acceptance criteria
1. Session holds lock, refused, still held: pass. `test_session_lock_refused` asserts the owner stays the session, exit 1, and the `lock held` reason. It fails at the base.
2. No lock held, owner is not the session id, none remains: pass (unchanged, `test_owner_not_session_id`).
3. Explicit owner kept, DRIVE_PASS and dry-run take no lock: pass (`test_explicit_owner_used`; no existing test edited).
4. Header no longer names `CLAUDE_CODE_SESSION_ID`: pass.
5. Invariants: "Merging stays gated" holds; no PR step added.

## Checks
- I ran `python3 -m unittest test_run_pass.LockTest` in the scratch: 8 tests OK. This is a unit-level re-run, not an acceptance suite run.
- Doc claims are unchanged from review 3 and true per take_lock (run-pass.py:1160-1168).
- Review bot: no `reviewBot` block, so skipped. Lint was verified in review 3 (a test-only delta since).

## Non-blocking notes
- The still-held assertion message ("the session's lock is still held") reads oddly next to a JSON parse error at the base. This is harmless.

## Coverage
Delta diff, test_session_lock_refused, take_lock, and the implementer reports 2 and 4. No UI. The scratch is review-eng-159-run-pass-lock-owner (removed after this report).
