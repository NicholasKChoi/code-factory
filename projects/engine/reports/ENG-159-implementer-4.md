# ENG-159 implementer report 4 (rework 1)

- Branch eng-159-run-pass-lock-owner, tip e7f6a780a26a46f8476569a9c5d7479fa7aa9e6b, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-159-run-pass-lock-owner
- Status: needs_review

## Files
- tests/acceptance/test_run_pass.py: `LockTest.test_session_lock_refused` now reads `lock.sh status` right after the run and asserts the owner is `acceptance-session` (the lock is still held), before the `returncode == 1` and `lock held` assertions. The `calls() == []` assertion is deleted (no break can fail it; the refusal reason and returncode already pin the refusal).

## Required fixes
- [x] still-held assertion added, ordered before returncode.
- [x] break recorded for the `lock held` assertion.
- [x] `calls() == []` deleted.

## Tests
`cd tests/acceptance && python3 -m unittest test_run_pass.LockTest`: 8 pass. Full suite not run.

## Mutation checks
Ran in scratch mutate-ENG-159 (stdlib only, no provisioning); the scratch held the changed test committed. tree-record of the task checkout before and after: ` M tests/acceptance/test_run_pass.py`, hash df2043c113c4bc1c22c96442f1919f8d041f1181, identical. Each break was reset (`git checkout`, `git diff --exit-code`).
1. scripts/run-pass.py:1163 owner restored to `CODE_FACTORY_LOCK_OWNER or CLAUDE_CODE_SESSION_ID` (the base behavior and rejected alternative), against test_session_lock_refused: the still-held check fails first (the pass released the lock, `lock.sh status` is empty, so `json.loads` raises JSONDecodeError at that line; reported as an error, not reaching the returncode assertion).
2. scripts/run-pass.py:1252 reason prefix `lock held` changed to `lock busy`: test_session_lock_refused fails on `assertIn("lock held", reason)` alone.

## Doc claims
None added.

## Lint, build
Only a test file changed; run under unittest, all pass. No codegen or build set.

## Invariant check
Merging stays gated: no change to scripts.

## Unverified assumptions
None added.

## Out-of-scope findings
None.
