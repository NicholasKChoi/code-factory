# ENG-117 spec gate 4

Verdict: NEEDS_SPEC (one small gap)

ticket-lint printed no errors or warnings. Read at origin/main: scripts/lock.sh, tests/acceptance/test_lock.py, commands/manage.md Manager lock, docs/guide.md lines 292-311, INVARIANTS.md, REPO.md.

## Gaps

1. Scope item 2 (manage.md) - correctness against the code. The ticket says the offer "follows the mode's own question rule (`questionBoard` posts, no `AskUserQuestion` poll)". manage.md (Files section) says every owner question goes on the board "in every mode but `retro`", and retro is the ticket's own example mode, so it asks in session. As written, an implementer would tell retro not to ask in session, which contradicts manage.md. The offer is also made while the lock is not held, and the ticket does not say whether a board post is allowed in that state. Fix: replace the parenthetical with "the offer follows Question board: a board post when `questionBoard` is true, except `retro`, which asks in session. No lock is held at that point". If the owner wants a different answer for the unlocked-board case, mark it `owner`.

## Verified, no gap

- Grounded scope: the `acquire` branch, the top-level `exec 8>`/`flock 8`, the final `usage:` line, the `drive-loop.sh` release and renewer, the `LockCase` helpers, the `LockExitCodeTest` table, and `docs/guide.md` "Manager locks" all exist. README has no `lock.sh` mention. `commands/managers.md` and the guide mention only `--force`, not a subcommand list, so no other stale doc.
- Hotspots (high risk): taking over a live holder, a false `ACQUIRED`, holding the mutex while sleeping, a stale lease clock, and a non-0/3 child exit each have a failing-test criterion.
- Invariants: the three listed cover the matching `Paths:`. `allow.sh` already allows `lock.sh *`, so `wait` needs no new rule.
- Contracts and decisions: no dependencies and no open questions. `On merge: none` is correct.

## Notes (non-blocking)

- State that the sleep before the final attempt is `min(poll interval, time remaining)`. Without it, a poll interval longer than the timeout makes the "release before the deadline" test slow, and the attempt lands after the deadline instead of at it.
- The status/phase responsiveness criterion says "a bound far below the wait's timeout". Name the rule: the calls finish while the waiter is still blocked.
- Say whether the child's stderr (for example the lease-lapse warning) passes through on a successful wait.
- The child-error test needs a setup where the child fails but the `wait` shell does not. An example is `manager.mutex` as a directory, which fails the child's `exec 8>` only if `wait` never opens it. A read-only state dir would fail `wait`'s own `mkdir -p` first and never reach the child path.
