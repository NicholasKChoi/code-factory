# ENG-117 spec gate 15 (Re-spec 5)

Verdict: READY

Read at origin/main (scripts/lock.sh, scripts/drive-loop.sh, commands/manage.md, docs/guide.md, tests/acceptance/test_drive_loop.py) and origin/eng-117-lock-sh-wait (lock.sh wait branch). ticket-lint (--graph, --spec, origin/main): no errors, no warnings. No scratch checkout made; judged from file reads.

## Gaps from spec-gate-13, all closed

1. Yield check against `rm -f "$rerun"`: Scope 2 now puts the check first in the iteration, before the `rm`. At base the `rm -f "$rerun"` is line 185, the first statement of the loop. Criterion 92 asserts the `rerun` file survives, no second pass runs, and the lock is free. The post-loop block (`status == 0 && n <= max`) is where the re-exec lives; Scope 2 says a yield exit skips it.
2. Yield request location and freshness: `drive-<hash>.yield` in the state dir, same 16-hex SHA-1 of the realpath that `path_for` and `drive-loop.sh`'s `key` both compute (verified identical), mtime freshness, aged with `os.utime`. The name is outside `manager-*.json`.
3. Refresh cadence: sleep is capped at half `CODE_FACTORY_LOCK_LEASE`; criterion 85 (lease shorter than poll override) fails if the cap is missing.

Notes from gate 13 are also folded in: kind is the first word after `HELD ` (summary starts `<kind> manager`, verified), bash 4 clock, the HELD bullet's other-exit clause, the Auto-upgrade line staying, the two-waiter header statement, non-wording log assertion.

## Checks

- Grounded scope: `need`, the top-level `exec 8>` / `flock 8`, `path_for`, the final `usage:` line, drive-loop's `rerun`, `key`, `lock_sh`, release trap and exec block exist as described. The branch's `wait` branch uses `EPOCHREALTIME` (line 62), as the ticket says.
- Criteria: each is observable; none pins a stale count or list; no code-search criterion. Existing tests: the `flock` stub in `test_drive_loop.py` fires only after pass 1 has run and counted. The new check runs only at the top of an iteration, and the stub case ends after one unchanged pass without another iteration, so it is unaffected (the ticket also says it must pass unchanged).
- Open questions: none; Q130 is the owner's answer and the body agrees.
- Invariants, contracts (no design, Milestone none), dependencies (none), size (~140 LOC), diagrams (both present and match Scope), On merge `none`, Risk `high` (criticalPath `scripts/lock.sh`).
- Docs: lock.sh header, drive-loop.sh header, manage.md Manager lock and Fresh-session loop, docs/guide.md lock section and loop prose, CHANGELOG are all in Scope. README has no `lock.sh` mention.
- Input validation: under the 5-field threshold (flags and one integer).
- Throwaway work: no other open ticket in TASK-GRAPH touches `lock.sh` or `drive-loop.sh`.
- Unverified assumptions: flock release on process exit listed and exercised with real flock.
- Hotspots (high): each has a failing test named in the criteria: no takeover of a live holder (78), mutex not held across sleep (86), non-0/3 child exit (87), deadline final attempt (82), drive pass never waits (83), killed or stale waiter's request and cleanup on signal (84), sleep cap (85), no rerun re-exec and rerun file kept (92), current pass not interrupted (91).

## Notes (non-blocking)

- The yield check runs under `set -euo pipefail` in `drive-loop.sh`; the implementer must call it in an `if` so its "absent" exit code does not end the loop. The ticket requires exit codes to be stated in the header, which covers this.
- Under bash 4 no test can run the clock, so the bash-4 requirement rests on using `date`; review can check by reading that `EPOCHREALTIME` is gone.
- The BACKLOG follow-up about docs/guide.md line ~317 (board exception for the wait offer) is moot after this lands; retire it.
