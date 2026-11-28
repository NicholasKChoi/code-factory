# ENG-159 implementer report

- Branch eng-159-run-pass-lock-owner, tip 9938409c066e63149378f48ced737186de7702a5 (two commits on e385c63), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-159-run-pass-lock-owner
- Status: needs_review

## Files
- scripts/run-pass.py: take_lock owner is CODE_FACTORY_LOCK_OWNER else run-pass-<pid> (exported); header Owner sentence updated.
- tests/acceptance/test_run_pass.py: LockTest gains test_session_lock_refused, test_owner_not_session_id, test_explicit_owner_used.
- CHANGELOG.md: Unreleased bullet.

## Tests
- `cd tests/acceptance && python3 -m unittest test_run_pass`: 69 pass. bot unit: 113 OK (36 skipped, no discord.py). py_compile of scripts and tests OK. Full acceptance suite not run.
- Invariants encoded: session holding the lock makes the pass refuse (exit 1, `lock held`, no agent calls); lock status during the run names an owner starting `run-pass-`, not the session id, and none remains afterwards; explicit owner is used.
- Existing tests unchanged, none edited.

## Doc claims
- run-pass.py header: "Owner: CODE_FACTORY_LOCK_OWNER, else `run-pass-<pid>` (exported); never the session id, so a managing session's own lock is refused, not shared and released." True per take_lock.
- CHANGELOG bullet states the same rule.

## Bug regression
Base was not run in a regress scratch. Mutation 1 below puts the base owner line back and is the base behavior; it fails test_session_lock_refused on `10 != 1` (the pass ran and did not refuse).

## Mutation checks
Ran in scratch mutate-ENG-159 (no provisioning needed; stdlib only). tree-record of the task checkout before and after: hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f, identical. Each file was reset (`git checkout`, `git diff --exit-code`) after its break.
1. run-pass.py:take_lock owner line restored to `or CLAUDE_CODE_SESSION_ID` (the rejected alternative and base): test_owner_not_session_id failed (owner was acceptance-session, assertTrue startswith run-pass-); test_session_lock_refused failed (`10 != 1`).
2. owner forced to None (explicit owner ignored): test_explicit_owner_used failed (`run-pass-6356 != chosen`).
3. release_lock's `lock.sh release` call removed: test_owner_not_session_id failed on the "no lock remains" assertion (also the existing test_lock_renewed_and_released).
- Deleted assertion: a "session lock still held afterwards" check in test_session_lock_refused. Two breaks (release at refusal; unconditional release) did not fail it, because take_lock exports the run-pass owner before any release, so the refusal path cannot drop the session's lock. Only base behavior fails it, and the `returncode == 1` assertion already catches that. Criterion 1's "still held" clause therefore rests on the refusal assertions.

## Lint, build
- lint command: py_compile passes. The shellcheck part and bash -n were not run; no shell file changed. No build or codegen set.

## Invariant check
Merging stays gated: no PR step added. No other invariant touched.

## Unverified assumptions
None added.

## Out-of-scope findings
None.
