# ENG-117 spec gate 13 (Re-spec 4)

Verdict: NEEDS_SPEC

Read at origin/main and the branch tip (eng-117-lock-sh-wait, 70da424). ticket-lint (--graph, --spec, origin/main): no errors, no warnings. No scratch checkout made; judged from file reads.

## Gaps (none needs the owner)

1. **Acceptance criteria / Scope 2 - the queued answer is promised to stay queued, but nothing can fail if it is lost.**
   Scope 2 says a loop that ends for a yield leaves a queued `rerun` file queued. In `drive-loop.sh` the top of the pass loop starts with `rm -f "$rerun"`. A check placed after that line still ends the loop and still passes the "no restart" criterion, and it silently deletes the answer. The ticket says "the top of the pass loop" without ordering the check against that `rm`.
   Fix: state that the yield check runs before `rm -f "$rerun"`. Add to criterion 91: after the loop ends for a yield with a queued rerun file, the file still exists, no second loop started, and the lock is free.

2. **Acceptance criteria 84 and 90 / Scope 1 yield request - a test cannot age or forge a request, because its file name and freshness source are left to the implementer.**
   Criterion 84 ("last refresh older than the lease reports absent") and criterion 90 ("ends on a request whose lease lapsed" must fail) both need a stale request with no live waiter, or a waiter whose request is aged. The test must therefore know where the file is and what freshness reads. The implementer would guess, and the test would be tied to the guess.
   Fix: state the location and name (a state-dir file keyed by the same 16-hex project hash `drive-loop.sh` and `lock.sh` already use, outside `manager-*.json`) and that freshness is the file's mtime, so a test ages it with `os.utime`. Or require the tests to age it only through a small `CODE_FACTORY_LOCK_LEASE` and a real wait. Pick one in the ticket.

3. **Scope 1 yield request and poll - the refresh cadence is not tied to the lease.**
   The request is refreshed once per attempt, and the sleep is `min(poll, remaining)`. The poll override is unbounded and must accept values above the timeout. A poll at or above `CODE_FACTORY_LOCK_LEASE` makes the request lapse while the waiter is alive, so a drive loop would not see it. Criterion 84 also runs with a small lease and would flake.
   Fix: add the rule "the sleep never exceeds half the lease". This is compatible with "min(poll, time remaining)" and with criterion 82. The header states the default poll is below that. Add a criterion or test row: with the lease shorter than the poll override, the request stays live while the waiter blocks.

## Notes (non-blocking)

- **Holder kind (Scope 1, Decision):** the ticket says the wait decides on "the holder's recorded kind" but does not say how the shell gets it. The existing `HELD` summary begins `HELD <kind> manager (owner ...)`. Saying "read the kind from the first word after `HELD `" would remove the guess.
- **Bash version:** the branch's `wait` loop uses bash 5 `EPOCHREALTIME` (BACKLOG follow-up [follow-up ENG-117]: bash 4 exits 1 on the unbound variable). Scope 1 says to reuse that loop. Either tell the implementer to use `date +%s%6N` or add bash 5 to Unverified assumptions.
- **manage.md line 48:** the auto-upgrade step still reads "(`$L acquire`, Manager lock)". Scope 3 touches only the Manager lock section. Say whether line 48 stays; it reads fine as a pointer to that section.
- **Manager lock HELD bullet:** after `--wait` the session can also get a timeout `HELD` or a non-0/3 exit (for example 2). The base `HELD` bullet covers exit 3. Add one clause for any other non-zero exit: report the script's error and stop.
- **Two waiters on one project:** they share one request file. The first to exit removes it until the other's next refresh. Harmless (the second then sees an interactive holder or acquires), but the header could say so.
- **Criterion 90 "its log says why":** assert that the log names the yield or the waiting session, not exact wording.
- **BACKLOG follow-up about docs/guide.md line ~317** (board exception for the wait offer) is moot once the offer is removed. Retire it when this lands.
- **Existing test stub:** `test_drive_loop.py`'s flock stub counts `flock` calls after pass 1. The new check runs only before a pass, and the stub triggers only after pass 1 has run. I found no break, but the implementer should rerun `test_rerun_handoff_releases_output`.

## Checks that passed

- **Grounded scope:** `need`, the top-level `exec 8>` and `flock 8`, the branch's `wait` branch, `Waiter` and `LockWaitTest`, `LockExitCodeTest.test_exit_codes` and `REMOVED_VARS` all exist as described. The branch diff matches the "Branch state" paragraph and the manage.md, guide and CHANGELOG edits Scope 3 to 5 undo.
- **Criteria 78-89:** each has an observable outcome and none pins a stale number.
- **Open questions and Decisions:** none open, nothing contradicted.
- **Invariants:** the three named entries are the right ones.
- **On merge:** `none` is correct.
- **Risk high:** correct (`lock.sh` critical path, concurrency, an invariant-guarded rule).
- **Docs:** the lock.sh header, drive-loop.sh header, manage.md Fresh-session loop and guide prose are in Scope. I found no other stale statement.
- **Input validation:** under the 5-field threshold.
- **Throwaway work:** no other open ticket touches `lock.sh` or `drive-loop.sh`.
- **Unverified assumptions:** the flock-release assumption is listed and exercised with real flock.
- **Hotspots (high risk):** each has a failing test named in the criteria:
  - no takeover of a live holder (78)
  - non-0/3 child exit (86)
  - mutex not held across the sleep (85)
  - final attempt at the deadline (82)
  - a drive pass never waits (83)
  - stale or killed waiter's request (84)
  - no rerun re-exec taking the lock back (91)
  - the pass not interrupted (90)
  Only the ordering in gap 1 is not pinned.
