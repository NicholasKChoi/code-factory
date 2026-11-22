# Tech-lead gate: batch ENG-117-ENG-117

## Decision

APPROVED. Draft PR #170 is updated. I found no blockers and no untested hotspots. The batch has one member based on `main`, and its diff holds only ENG-117 commits.

## PRs

### ENG-117 - https://github.com/NicholasKChoi/code-factory/pull/170 - base `main` - update - head dd13315c556e5be18d391ac19f402e45f1858752

- The push fast-forwarded 70da424..dd13315.
- The body was rewritten whole. `pr.sh body` also reset the title from the ticket: `chore: Add lock.sh acquire --wait ...`. The PR is still a draft.

## Merge risk
**high** - new concurrency: a cross-process protocol (the yield file) between a polling waiter and a running drive loop, in `scripts/lock.sh` and the `drive-loop.sh` pass loop (`criticalPaths`). It is additive, and a revert undoes it.

## Review focus
- [`scripts/drive-loop.sh:190-196`](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R190-R196) and [`:266`](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R266-R266) - two ways this breaks. If the yield check moves after `rm -f "$rerun"`, an answer queued during the last pass is deleted. If the restart guard loses `!yielded`, the loop re-execs and takes the lock back from the waiter. Either way the waiting session never gets the lock, or the owner's answer is lost. Check that the check is the first statement of each iteration and that a yield skips the re-exec. Pinned by [`tests/acceptance/test_drive_loop.py`: test_request_raised_during_a_pass_ends_the_loop_after_it](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR291-R315) (the "live request with an answer queued" row asserts one pass, one loop output, the `rerun` file still present, and a free lock)
- [`scripts/lock.sh:113-123`](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-0e787ffb0b8f3d597cef5a303dad362d5f10a98b98055e60453e4459680cdbc1R113-R123) - two ways this breaks. If a child exit other than 0 counts as acquired, the session runs without the lock and two managers work one project. If a drive pass or an interactive holder is waited on, a headless pass hangs or an interactive manager is asked to yield. Check that only child exit 0 prints `ACQUIRED`, any exit but 3 returns at once with the child's code, and waiting needs `DRIVE_PASS` unset and a `HELD drive ` holder. Pinned by [`tests/acceptance/test_lock.py`: test_other_acquire_exit_stops_the_wait](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR458-R465) and [`tests/acceptance/test_lock.py`: test_held_at_once_unless_an_interactive_caller_waits_on_a_drive](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR340-R365)
- [`scripts/lock.sh:124-153`](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-0e787ffb0b8f3d597cef5a303dad362d5f10a98b98055e60453e4459680cdbc1R124-R153) - two ways this breaks. A sleep longer than half the lease lets a live waiter's request lapse, so the loop never yields. A missed cleanup trap leaves a request that ends freshly started loops for up to a lease. Check the nap is `min(poll, time left, lease/2)` and that the EXIT/HUP/INT/TERM traps remove the file. Pinned by [`tests/acceptance/test_lock.py`: test_sleep_is_capped_at_half_the_lease](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR431-R441) and [`tests/acceptance/test_lock.py`: test_yield_request_cleared_after_a_signal](https://github.com/NicholasKChoi/code-factory/pull/170/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR394-R398)

## What I reviewed

- Range: `46aff3a...eng-117-lock-sh-wait`, commits e8e7e4c, 70da424, 797a0ef, 45325cf, 9ab65e1, dd13315.
- Files: scripts/lock.sh +122/-1, scripts/drive-loop.sh +13/-1, commands/manage.md +6/-2, docs/guide.md +8/-3, CHANGELOG.md +13, tests/acceptance/test_lock.py +350/-12, tests/acceptance/test_drive_loop.py +69/-1, tests/acceptance/fixture.py +1. Reviewable +162/-7, tests excluded.
- Invariants:
  - Rules agree across agents: every `$L acquire` and `HELD` mention in agents/, commands/, pipelines/, references/, and docs/ agrees with the script. The Auto-upgrade step defers to Manager lock.
  - Merging stays gated: no `gh pr` step was added.
  - Plugin paths stay portable: manage.md uses `$L`.
  - State upgrades: no change. The yield file is per-user runtime state, not the factory state dir.
- PROJECT.md has no open questions. The no-question wait is the owner's decision Q130.
- I checked that the yield key matches across files. `lock.sh` `yield_file` and `path_for`, and `drive-loop.sh` `key`, all use the first 16 hex digits of the SHA-1 of the project's realpath.
- Each Review focus entry has a pinning test whose assertions I read.
- Issue line: none. The ticket `Source` names no `GitHub issue #<n>`.
- Preview checks: one, from the ticket's single unverified assumption.

## Non-blocking notes

1. A drive loop treats `yield-requested` exit 2 (a bad `CODE_FACTORY_LOCK_LEASE` in its environment) as "no request" and keeps running. That fails open in the safe direction: the waiter times out with `HELD`.
2. When a loop yields with an answer queued, nothing restarts it after the interactive session ends. The answer waits for the next answer or bot start. The ticket specifies this, and the interactive manager routes answers itself.
3. Retry noise to discard: my first `pr.sh body` call passed `owner/repo` without the host. Its PATCH failed (exit 3) and saved `/home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/pr-170-stale-body-1.md`. The retry with `github.com/NicholasKChoi/code-factory` succeeded, so PR #170 already has that body. The stale-body file is obsolete; the manager should delete it rather than retry it. A retry would only rewrite the same body.
4. I put the Claude Code attribution line above the `<!-- cf-stack -->` marker, so the stack footer stays at the end of the body.
