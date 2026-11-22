# ENG-117 ticket 14 (Re-spec 5)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-117-lock-sh-wait.md

## Summary

"Add `lock.sh acquire --wait` so an interactive session can wait for a running drive to hand over the manager lock". Chore, scripts, high risk, about 140 LOC (up from 130), Depends on none. I re-specced it in place to close the three blocking gaps in ENG-117-spec-gate-13, using the fixes that report proposed:

1. **Yield check order.** Scope 2 now says the yield check is the first thing in each pass-loop iteration of `drive-loop.sh`, before `rm -f "$rerun"`. Criterion 91 now asserts four things after a yield ends the loop with a queued answer: the `rerun` file still exists, no further pass ran, and the lock is free (a second owner's plain `acquire` succeeds). It also fails if the check runs after the `rerun` file is removed.
2. **Yield request name and freshness.** The request is now a fixed file, `drive-<hash>.yield`, in the state dir. `<hash>` is the same 16-hex SHA-1 key of the project's real path that `manager-<hash>.json` (`path_for`) and `drive-loop.sh`'s `drive-<key>.*` files use, so the name is outside the `manager-*.json` glob. Freshness is the file's mtime, so a test ages a request with `os.utime`. Criterion 84 now covers an aged file (absent) and a fresh file with no live waiter (present). The header says that two waiters on one project share the file.
3. **Sleep capped by the lease.** The sleep is now the smallest of three values: the poll interval, the time remaining, and half of `CODE_FACTORY_LOCK_LEASE`. The default poll is below half the default lease, and the header states the cap. A new criterion sets the lease shorter than the poll override and holds a live, renewed drive holder for more than one lease. The request must still be reported present.

Non-blocking notes folded in:
- **Holder kind.** The shell reads it as the first word after `HELD ` in the child's stdout. Any other word, including a lock with no recorded kind, counts as not `drive`.
- **manage.md HELD bullet.** It gains a clause: any other non-zero exit (for example 2) means report the script's error and stop.
- **manage.md line 48.** The Auto-upgrade step (`$L acquire`, Manager lock) stays as it is at the base, because it points at the Manager lock section.
- **Bash 4 clock.** The wait's clock must run under bash 4. The branch's `EPOCHREALTIME` makes the script exit 1 under `set -u` on bash 4. This covers the BACKLOG item "[follow-up ENG-117] ... EPOCHREALTIME".
- **Criterion 90.** It now asserts only that the log names the yield or the waiting session, not exact wording.
- **Scope 6.** It notes that the `flock` stub case `test_rerun_handoff_releases_output` must still pass unchanged.

I added a `## Re-spec 5 - 2026-11-21` section, and there are no notes sections. Changed criteria are tagged `(respec 5)`.

## Diagrams

The two existing Mermaid diagrams are kept and updated:
- The `acquire --wait` flowchart: the sleep node now reads `min(poll, time remaining, lease / 2)`.
- The drive-loop read/act/record loop: the yield check is placed before the `rerun` removal.

## Lint

`python3 scripts/ticket-lint.py --graph .../TASK-GRAPH.md --spec <code repo> origin/main <ticket>` returned exit 0 with no errors and no warnings. The ticket is `high` risk, so I did not walk through the spec-gate checklist; spec-gate runs on it.

## Open questions

None, for both owner and designer.

## Overlap

No other open ticket touches `lock.sh` or `drive-loop.sh`. Once this lands, two BACKLOG items can be retired:
- the `EPOCHREALTIME` follow-up, which this ticket now fixes;
- the docs/guide.md line ~317 follow-up about board exceptions for the wait offer, which no longer applies because this ticket removes the offer.

No scratch checkout was made; I worked from file reads of origin/main and origin/eng-117-lock-sh-wait.
