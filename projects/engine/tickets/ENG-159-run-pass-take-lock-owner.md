# ENG-159: run-pass.py takes its lock under its own owner, never the session's

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (`scripts/**`; the change adds no PR step)
- **Unverified assumptions**: none
- **LOC estimate**: 10 (`take_lock` owner choice and the header's Owner sentence in `scripts/run-pass.py`)
- **Depends on**: ENG-152
- **On merge**: none
- **Source**: BACKLOG.md item; ENG-152 tech-lead report (`reports/batch-ENG-151-ENG-152-tech-lead-3.md`, non-blocking notes)

## Context

`take_lock` in `scripts/run-pass.py` (added by ENG-152, not yet on `main`) picks `CODE_FACTORY_LOCK_OWNER`, else `CLAUDE_CODE_SESSION_ID`, else `run-pass-<pid>`. Run by hand inside a managing Claude session, the owner becomes the session id, `lock.sh acquire` succeeds as a re-acquire of the session's own manager lock, and `release_lock` then drops that lock at exit, leaving the session managing without a lock. The existing acceptance tests never hit it because they run with a session id that holds no lock, and nothing calls the driver yet.

Docs: none, `Document the run-pass.py lock owner rule`

## Scope

- `scripts/run-pass.py` (new at the base, added by ENG-152) `take_lock`: stop using `CLAUDE_CODE_SESSION_ID` as the owner. The owner is `CODE_FACTORY_LOCK_OWNER` when set, else a per-run `run-pass-<pid>` id exported as `CODE_FACTORY_LOCK_OWNER` as today. A session that holds the project lock therefore makes the pass refuse with the existing `lock held` exit instead of sharing and later releasing that lock.
- Fix the module header's "Owner:" sentence, which names `CLAUDE_CODE_SESSION_ID` as a fallback and becomes untrue. Search found no other doc, command, agent, or pipeline text that states the owner rule (`grep -rn "run-pass" docs README.md commands agents pipelines references` matches only CHANGELOG.md).
- Tests: add to `LockTest` in `tests/acceptance/test_run_pass.py`. Existing tests there and in other acceptance files keep their expected values; the fixture's default `CLAUDE_CODE_SESSION_ID` holds no lock in them, so none depend on the change.
- `CHANGELOG.md` `## Unreleased`: note the fix.

**Out of scope:** `scripts/lock.sh` (its owner rule is unchanged); an explicit `CODE_FACTORY_LOCK_OWNER` that names an already-held lock (a caller choosing that owner is responsible for it); wiring the driver into `drive-loop.sh`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `CLAUDE_CODE_SESSION_ID` set, `CODE_FACTORY_LOCK_OWNER` unset, and that session already holding the project lock, the driver exits as a refused lock (`lock held`) and the session's lock is still held afterwards. A regression test covers it and fails at the base, where the pass re-acquires and releases that lock.
- [ ] With the same environment and no lock held, a pass takes the lock under an owner that is not the session id, and no lock for the project remains after exit. A test fails if the session id is used as the owner (for example, the lock status during the run names the session id).
- [ ] An explicit `CODE_FACTORY_LOCK_OWNER` is still used as the owner, and `CODE_FACTORY_DRIVE_PASS=1` and `--dry-run` still take no lock; existing tests of those paths keep their assertions.
- [ ] The module header no longer names `CLAUDE_CODE_SESSION_ID` as an owner source.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-27 (review)

### Findings

- `tests/acceptance/test_run_pass.py:947-952` (`test_session_lock_refused`): the test's `returncode == 1`, `"lock held" in reason`, and `calls() == []` assertions have no failing break of their own (the only recorded break, the base owner line, fails the first with `10 != 1`). The criterion's "session's lock is still held afterwards" clause is asserted nowhere, though it is failable: at the base the pass re-acquires then releases the session's lock, so `lock.sh status` is empty afterwards.

### Required fixes

- [ ] `tests/acceptance/test_run_pass.py:947-952`: add back the still-held assertion (`lock.sh status <project>` non-empty, owner is the session id) and record that the base owner line fails it, with the `returncode` assertion not reached first (separate assertion order or a separate test); or
- [ ] `tests/acceptance/test_run_pass.py:947-952`: record a break for the `lock held` assertion that fails only it (for example, change the `LockHeld` reason prefix in `scripts/run-pass.py`); and
- [ ] `tests/acceptance/test_run_pass.py:947-952`: record a break for `calls() == []`, or delete the assertion if none exists, since `returncode == 1` and the refusal reason already pin the refusal.
