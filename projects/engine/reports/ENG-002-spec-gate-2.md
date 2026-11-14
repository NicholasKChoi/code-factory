# ENG-002 spec-gate report 2

Ticket: tickets/ENG-002-acceptance-cases-lock-graph-discovery.md (Re-spec 1). Base: origin/main (d0b15a2). ENG-001 has no branch yet, so its fixture contract was read from design/M1.md "Harness" and the ENG-001 ticket.

**Verdict: READY**

## Gate 1 gaps, now closed

1. `docs` discovery case: Scope item 3 and the criterion now say to backdate `at` past the interval, assert `docs` is absent while the base SHA equals the recorded `sha`, then advance origin and assert `docs` is present. Each case checks only its own scanner. This matches `discovery.sh`: `due` fetches origin (line 18), and the interval check at line 66 runs before the `docs`/`sha` check at line 68.
2. `run(env=...)`: ENG-001's ticket says a per-call env is merged over `Scratch.env`, so `{**s.env, ...}` is harmless either way. The lock-file-under-`XDG_STATE_HOME` criterion makes isolation observable. The no-owner case blanks `CODE_FACTORY_LOCK_OWNER` and `CLAUDE_CODE_SESSION_ID`. `lock.sh` takes `owner=${CODE_FACTORY_LOCK_OWNER:-${CLAUDE_CODE_SESSION_ID:-}}`, so an empty string gives the exit 2 path in `need(..., who=True)`.

## Other checks (all pass)

- Grounded scope: `lock.sh`, `graph.sh` and `discovery.sh` exist and behave as stated. Lock exit codes are 0, 2 and 3. `release` under `CODE_FACTORY_DRIVE_PASS=1` keeps the lock only when the caller holds it. `status` filters on `live`.
- Testable criteria: each has an observable outcome. None pins a stale count, line number or closed list. Quoted names (`ACQUIRED`, `HELD`, `ARCHIVE.md`) are header behavior. `tests/` does not exist at the base, so no existing test depends on the change.
- Invariants `none`, Contracts (`add_row`, `stub_gh`, `ScratchCase`), Dependencies (ENG-001; ~350 lines of tests) and Diagrams are fine.
- On merge: the exemplars item matches design/M1.md.
- Risk `standard` is right: tests only.
- Docs: none made untrue. Scope item 5 tells the implementer to grep.
- Input validation: not applicable.
- Unverified assumptions `none` is right: `gh` is the local stub and `origin` is a local bare repo.
- No throwaway overlap with ENG-003 to ENG-006.
- Open questions: none.

## Notes (non-blocking)

- The renew case needs a backdated `renewedEpoch` in the lock file, or `CODE_FACTORY_LOCK_LEASE` set per call, to show `renew` extends a lease. One-second epoch resolution means the implementer cannot observe it otherwise. The ticket leaves the method open, which is fine.
- `CODE_FACTORY_LOCK_LEASE=0` per call makes any lock lapsed, because `live` tests `epoch - renewedEpoch < LEASE`. It is the simplest lapsed-lease setup.
- ENG-001 is still `needs_spec`. This ticket stays blocked until ENG-001's fixture lands or is stacked as a harness-only ticket, which design M1.2 allows.
