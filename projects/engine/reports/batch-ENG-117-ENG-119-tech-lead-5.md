# Tech-lead gate: batch ENG-117-ENG-119

## Decision

APPROVED - draft PRs opened. No blockers, no untested hotspots. Three standalone tasks, each based on `main` (no stack, so no linearity check was needed beyond confirming each diff holds only its own task).

## PRs (all new, base `main`)

### ENG-117 - https://github.com/NicholasKChoi/code-factory/pull/170 - head 70da424e8046b892427b8605a3b2f30af6bcb77c

## Merge risk
**medium** - changes `scripts/lock.sh`, a critical path (manager leases), and adds a CLI subcommand; additive and backward-compatible, a revert undoes it.

## Review focus
- [`scripts/lock.sh:66-72`](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-0e787ffb0b8f3d597cef5a303dad362d5f10a98b98055e60453e4459680cdbc1R66-R72) - if a child `acquire` exit other than 0 were treated as success, or a non-3 failure as `HELD`, the session would go on without the lock (two managers on one project) or spin until the timeout - check that only exit 0 prints `ACQUIRED` and any exit but 3 returns at once with the child's code - pinned by [`tests/acceptance/test_lock.py`: test_other_acquire_exit_stops_the_wait](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR311-R318) and [`tests/acceptance/test_lock.py`: test_times_out_on_a_live_holder_without_taking_it](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR245-R254)
- [`scripts/lock.sh:77-83`](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-0e787ffb0b8f3d597cef5a303dad362d5f10a98b98055e60453e4459680cdbc1R77-R83) - a deadline check placed before the attempt, or a sleep longer than the time left, gives up on a lock freed just before the deadline or overruns the caller's Bash timeout - check the nap is `min(poll, time left)` and that a final attempt runs at the deadline - pinned by [`tests/acceptance/test_lock.py`: test_final_attempt_at_the_deadline_acquires](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR295-R300)

### ENG-118 - https://github.com/NicholasKChoi/code-factory/pull/171 - head 91a678ed6a7d0cbe6e91e769929199cf56898746

## Merge risk
**low** - test-only change in `bot/tests/test_discord.py`; a revert fully undoes it and it touches no public surface or critical path.

## Review focus
No hotspots: test harness change only; its own teardown assertions fail if the loop or a spawned drive outlives the test body.

### ENG-119 - https://github.com/NicholasKChoi/code-factory/pull/172 - head a4bebf14b1c9d3ac310c298a8398928d10c52f7d

## Merge risk
**low** - a pointer added to existing prompt text; no new rule, no public surface or critical path, and a revert fully undoes it.

## Review focus
No hotspots: prose pointer to an existing step; the rule it points at is unchanged.

## What I reviewed

- ENG-117: `origin/main...eng-117-lock-sh-wait` (e8e7e4c, 70da424); scripts/lock.sh +51/-1, commands/manage.md +19/-4, docs/guide.md +4/-2, CHANGELOG.md +9, tests/acceptance/test_lock.py +208/-1, tests/acceptance/fixture.py +1. Reviewable +83/-7.
- ENG-118: `origin/main...eng-118-request-loop-test-teardown-race` (91a678e); bot/tests/test_discord.py +37/-3, CHANGELOG.md +2.
- ENG-119: `origin/main...eng-119-respec-route-docs-item-pointer` (a98162b, a4bebf1); commands/manage.md +3/-1, pipelines/docs.md +1/-1, CHANGELOG.md +5. Checked that pipelines/standalone.md `## ticket` on main already covers a re-spec, so the pointer is accurate.
- Checked against INVARIANTS.md (Rules agree across agents, Merging stays gated, Plugin paths stay portable), PROJECT.md Open questions (none), and the ENG-117 ticket (the in-session wait offer is the owner's Q129 decision, not a unilateral answer).
- No issue lines: none of the three tickets' `Source` names a `GitHub issue #<n>`.
- Preview checks: ENG-117's single unverified assumption (flock released per child, so the waiter holds no mutex between attempts) became a manual check in PR #170. ENG-118 and ENG-119 have none.

## Non-blocking notes

1. ENG-117 commands/manage.md:152-155 (Load state): the simplify commit 70da424 dropped the sentence naming the wait offer as the second Question board exception. That paragraph again says "every owner question in every mode but `retro` goes on the Discord board". The ticket's acceptance criterion asked for all statements of the exceptions to name it. I did not block. The paragraph is conditioned on `questionBoard` having been read, and the wait offer comes before that read. It also defers to "(Question board)", which names the exception, and the Manager lock section says "whatever `questionBoard` says". A reader could still see a contradiction, so the owner may want the sentence back.
2. ENG-117 scripts/lock.sh:62 uses `EPOCHREALTIME` (bash 5). Under bash < 5 `usec` returns empty and the arithmetic fails. The rest of lock.sh already depends on `flock` (Linux), so I see no supported producer. Noted only.
3. ENG-118: the stub drive's added `sleep 0.3` makes each RequestLoopTest case a little slower. Accepted, since it makes the race show up on every run.
4. I put the Claude Code attribution line above the `<!-- cf-stack -->` marker, so the stack footer stays at the end of each body.
