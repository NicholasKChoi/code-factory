# ENG-159 review 3

Branch eng-159-run-pass-lock-owner, tip 9938409c066e63149378f48ced737186de7702a5, base main (e385c63). Full review (first review of this ticket).

Verdict: REQUEST CHANGES

## Blocking findings

1. tests/acceptance/test_run_pass.py:947-952 (`test_session_lock_refused`) - test - The test adds three assertions: `returncode == 1`, `"lock held" in reason`, and `calls() == []`. The implementer's only break that touches it (the base owner line) fails on the first, `10 != 1`, so the other two have no failing break of their own. The record's Mutation checks list no other break for it. Under the checked-unit rule an assertion with no failing break of its own is blocking. The criterion's "session's lock is still held afterwards" clause is asserted nowhere; the implementer deleted that assertion as unfailable. It is not unfailable: at the base the pass re-acquires then releases the session's lock, so `lock.sh status` is empty afterwards. Direction: (a) add back the still-held assertion (`lock.sh status <project>` non-empty, owner is the session id) and record that the base owner line fails it, with the `returncode` assertion not reached first (run it as its own assertion order or a separate test). (b) Record a break for the `lock held` assertion, for example changing the `LockHeld` reason prefix in `scripts/run-pass.py`, that fails only it. (c) Record a break for `calls() == []`, or delete the assertion if none exists, since `returncode == 1` and the refusal reason already pin the refusal.

## Spec gaps
None.

## Acceptance criteria
1. Session holds lock, refused: partial. Refusal (exit 1, `lock held`) is tested and fails at the base; "still held afterwards" is not asserted (finding 1).
2. No lock held, owner not the session id, nothing left after exit: pass. `test_owner_not_session_id` reads the lock status during the run (owner starts `run-pass-`) and asserts empty status afterwards; implementer breaks 1 and 3 fail it on those assertions.
3. Explicit owner still used, DRIVE_PASS and dry-run take no lock: pass. `test_explicit_owner_used` fails under break 2; existing tests are unedited (diff only adds tests).
4. Header no longer names `CLAUDE_CODE_SESSION_ID` as an owner source: pass (diff at run-pass.py:24).
5. No INVARIANTS.md regressions: pass; "Merging stays gated" holds, since no PR step was added.

## Checks
- Doc claims: header sentence and CHANGELOG bullet match `take_lock` (run-pass.py:1160-1168): owner is `CODE_FACTORY_LOCK_OWNER`, else `run-pass-<pid>` exported. The release at exit runs only when `lock_taken`, so a refused pass never releases. True.
- Bug record: the base behavior is reproduced by break 1 (failing on the refusal assertion). No separate base run, which the implementer states. The fix is at the cause (`take_lock`).
- Existing-test rule: no pre-existing test edited.
- Lint: `bash -n` over scripts and migrations and `py_compile` over bot, scripts and tests pass. shellcheck was not run, since no shell file changed.
- I ran `python3 -m unittest test_run_pass.LockTest`: 8 tests OK. This is a unit-level re-run of the added tests, not an acceptance suite run.
- Review bot: no `reviewBot` block in REPO.md, so skipped. No REVIEW.md exists.
- Conventions: the new tests follow the sibling `LockTest` style (`self.reply`, `self.calls()`, `lock.sh status`). Two near-identical tests (`test_owner_not_session_id`, `test_explicit_owner_used`) share setup but number two, below the three-block threshold.
- Out-of-scope observation: because `lock.sh` marks a lock `kind=drive` whenever `CODE_FACTORY_LOCK_OWNER` is set (lock.sh:54-56), the exported run-pass owner makes the pass lock a drive lock, as before this change. Not a regression.

## Non-blocking notes
- lock.sh:38 comment still says the owner falls back to the session id; that is lock.sh's own rule, which the ticket keeps.

## Coverage
Reviewed CHANGELOG.md, scripts/run-pass.py (header and take_lock/release_lock), tests/acceptance/test_run_pass.py (added tests), the implementer report, and lock.sh owner handling. No UI. The scratch is review-eng-159-run-pass-lock-owner.
