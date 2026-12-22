# Tech-lead gate: batch ENG-266-ENG-266

## Decision

No blockers. No untested hotspots. I pushed the branch and opened the draft PR.

## Opened and updated PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/354, base `main`, `new`, head `0ecadf3d7803ff43f15796495c556ef0ef0091bf`

### Merge risk
**high** - new cross-process ordering: when its release fails, the loop waits for the lease to lapse before it writes the drive request, so the bot does not drop the request as "a manager is running"; it also rewrites the loop's lock-call, restart, and end paths.

### Review focus
- [`scripts/drive-loop.sh:883-899`](https://github.com/NicholasKChoi/code-factory/pull/354/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R883-R899) - if the end writes the drive request before the stopped renewer's lease lapses, the bot's restart meets `HELD drive` and drops the request without telling the owner, and the drive stalls. If a failed release on a non-plugin-updated end does not exit, the lock check is lost - check that the wait runs only when `release` failed, that it is at least the lease, and that `exit "$release_rc"` still covers every other end - pinned by [`tests/acceptance/test_drive_loop.py`: test_an_end_without_lock_or_plugin_py_writes_its_request_once_the_lease_lapsed, test_only_an_end_whose_release_fails_waits_for_the_lease](https://github.com/NicholasKChoi/code-factory/pull/354/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR2158-R2198)
- [`scripts/drive-loop.sh:163-183`](https://github.com/NicholasKChoi/code-factory/pull/354/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R163-R183) - if the rc and output mapping reads a resolver crash (for example a `plugin.py` that fails to import) as "all present", the loop runs sessions with broken lock and guard calls instead of stopping - check that only rc 0 with empty output means complete - pinned by [`tests/acceptance/test_drive_loop.py`: test_a_script_missing_at_start_stops_the_loop_loudly](https://github.com/NicholasKChoi/code-factory/pull/354/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR2087-R2102)
- [`scripts/drive-loop.sh:905-921`](https://github.com/NicholasKChoi/code-factory/pull/354/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R905-R921) - if the restart argv is wrong or empty, an answer that arrived as the loop ended gets no further pass and no request - check the `mapfile`/`wait $!` failure branch and that flags and project carry through - pinned by [`tests/acceptance/test_drive_loop.py`: test_the_restart_resolves_drive_loop](https://github.com/NicholasKChoi/code-factory/pull/354/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR2219-R2245)

## What I reviewed

- Commit range: `fc5887b...0ecadf3`, 7 commits. The bottom base is the merge-base with `origin/main`. ENG-265's `plugin.py` is already on main.
- Files:
  - `scripts/drive-loop.sh` (+160/-39)
  - `scripts/drive-end.py` (+8/-4)
  - `bot/run.py` (+5/-4, docstring only)
  - `docs/guide.md` (+6/-3)
  - `tests/acceptance/test_drive_loop.py` (+418/-7)
  - `tests/acceptance/test_drive_end.py` (+7/-1)
- Reviewable LoC: +179/-50, tests excluded.
- Context I read:
  - INVARIANTS.md;
  - PROJECT.md Open questions (none);
  - the M7 design's Behavior rules (running drive loop and hooks at a port merge);
  - the ticket;
  - the suite report (PASS at 0ecadf3);
  - `scripts/plugin.py` (`script_cmd`, `printed`, and `exec` exit 127);
  - the lease check in `scripts/lock.sh` (`epoch - renewedEpoch < LEASE`, so waiting the full lease after the renewer stops always lapses it).
- Invariants:
  - "Merging stays gated": no gh calls were added.
  - "No owner answer is lost": `bot/**` changed only in a docstring.
  - The answer queue also holds through the lease wait. The loop flock is held during the wait, so a `--from-answer` start only touches the rerun marker. The yield path leaves the request and keeps the marker.
- Irreversibility, security, open questions, contract breaks: none found.
  - The drive-loop exit-code contract gains two exit-1 cases. The header states both, and the bot starts the loop detached without branching on its exit.
  - The guard `--settings` value is the same as before when only the `.sh` guards exist, which is pinned by test.

## Non-blocking notes

- `kill "$renewer"` kills the renewer subshell, but not a `lock_cmd renew` child that is already running. Such a child can renew once more after the kill. This was already true before this change, and on the lease-wait path the renew fails anyway because `lock` or `plugin.py` is gone.
- The lease wait reads `CODE_FACTORY_LOCK_LEASE` from the loop's environment. The bot's lock check reads it from the bot's environment. These match when the bot started the loop. A hand-started loop with a different lease setting could still race. No such producer exists in production today.
- Preview checks: the PR body lists the ticket's three Unverified assumptions as manual checks. They cover the inode behavior under `pull-main`, the bot restarting from the request, and a non-blocking failing PreToolUse hook.

## Verdict

verdict: OPENED
pr: ENG-266 354 0ecadf3d7803ff43f15796495c556ef0ef0091bf new
