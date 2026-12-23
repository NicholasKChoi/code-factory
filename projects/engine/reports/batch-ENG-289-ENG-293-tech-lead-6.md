# Tech-lead gate: batch ENG-289-ENG-293

## Decision

No blockers and no untested hotspots, so I pushed both branches and opened them as draft PRs. Both are standalone, based on `main`, and new.

1. https://github.com/NicholasKChoi/code-factory/pull/390 - base `main` - new - head 5b8845354e9bb14d805540e57978e75a67c7b8f9 (ENG-289)

   ## Merge risk
   **high** - new concurrency: a second implementation of the manager mutex must exclude `lock.sh` callers still running across the plugin update, and it replaces the `criticalPaths` lock script.

   ## Review focus
   - [`scripts/lock.py:254-263`](https://github.com/NicholasKChoi/code-factory/pull/390/files#diff-055cb4c48fe5aa46c54eba65faada8ebda23721669c8acc32cc6c95f9435fc5c) - if the mutex used any lock that doesn't exclude a flock(1) holder (for example a POSIX `lockf`, or another file), an old `lock.sh` and `lock.py` could both read and write the lock file at once, and two managers would run one project - check it stays `fcntl.flock(LOCK_EX)` on `manager.mutex`, taken before the lock clock is read - pinned by [`tests/acceptance/test_lock.py`: `MixedMutexTest.test_lock_py_waits_while_the_old_lock_sh_is_inside_its_critical_section`, `test_lock_py_waits_while_a_direct_flock_holds_the_mutex`](https://github.com/NicholasKChoi/code-factory/pull/390/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR595-R647)
   - [`scripts/lock.py:162-233`](https://github.com/NicholasKChoi/code-factory/pull/390/files#diff-055cb4c48fe5aa46c54eba65faada8ebda23721669c8acc32cc6c95f9435fc5c) - a signal or exit path that skips the `finally` leaves a fresh yield request behind, and the drive loop then stops before every pass until the lease runs out; retrying inside one process would hold state between attempts - check that a deferred signal exits once its attempt returns, that the yield file is removed on every exit, and that one last attempt runs at the deadline - pinned by [`tests/acceptance/test_lock.py`: `LockWaitTest.test_yield_request_cleared_after_a_signal` and the attempt-count cases](https://github.com/NicholasKChoi/code-factory/pull/390/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR356-R474)
   - [`scripts/lock.py:111-128`](https://github.com/NicholasKChoi/code-factory/pull/390/files#diff-055cb4c48fe5aa46c54eba65faada8ebda23721669c8acc32cc6c95f9435fc5c) - if the yield file name came out different from what the old script computes (for example by hashing the unresolved path), the drive loop would never see an interactive waiter, which then waits for the full timeout - check the realpath and hash match `realpath | sha1sum` - pinned by [`tests/acceptance/test_lock.py`: `OldStateFileTest.test_lock_lane_and_yield_file_names_match_the_old_scripts_for_a_symlinked_project`](https://github.com/NicholasKChoi/code-factory/pull/390/files#diff-49faa7689ba2143b688b862e2ee49b14cd814dcbc5ca8e0c75a9507788f8682fR675-R687)

2. https://github.com/NicholasKChoi/code-factory/pull/391 - base `main` - new - head e2ec5dd5472ccec7fb7c398b423e0c3df3499a83 (ENG-293)

   ## Merge risk
   **medium** - public surface: the script's CLI path changes from `discovery.sh` to `discovery.py` for the prompts and `drive-loop.sh`, which change with it. The change is backward-compatible otherwise, and a revert undoes it.

   ## Review focus
   No hotspots: a line-for-line port of the old heredoc. The model runs every subcommand and error path on both the archived `.sh` and the `.py`, and the drive-loop and `next.py` tests run the new call path from a plugin root that holds only `discovery.py`.

I set each body with `pr.sh body` and then set it a second time to add Preview checks that the first version was missing. Both calls printed `rewritten`.

## Reviewed

- ENG-289: `5351180..5b88453` (merge base with `origin/main` is 5351180), 7 commits, 33 files, +1223/-515. Without tests and models it is +491/-372, of which `lock.sh` accounts for 311 deleted lines.
- ENG-293: `87df98d..e2ec5dd`, 4 commits, 14 files, +2382/-174. Without tests and models it is +228/-161, of which `discovery.sh` accounts for 146 deleted lines.
- Stack check: both are linear and independent. Each diff against `origin/main` holds only its own task.
- Merge checks with `git merge-tree`: ENG-289 merges cleanly onto `origin/main`, and the two branches merge cleanly with each other. In the merged tree, no live caller of `lock.sh` or `discovery.sh` is left outside the intended data and test sites.
- How I checked `lock.py`: I compared it against the deleted `lock.sh` path by path. I looked at the mutex (flock(2) on `manager.mutex`, taken before the clock is read, with the fd kept open), the `--wait` attempt rule, signal deferral and yield cleanup, the `realpath -E` emulation in the yield name, the lease parse, the `code-repo` exit pass-through, and the state dir errors. I found no divergence with production impact. Every Review focus entry is pinned by a test that asserts on that behavior.

## Non-blocking notes

- ENG-289 is based on 5351180, two commits behind `origin/main`. `lock.json` `origin.commit` is 5351180, the branch's own base. The ticket asks for the PR base tip, which is now 87df98d. `lock.sh` is the same at both commits, so the model's behavior holds either way. If review wants it exact, a rebase can update the commit.
- Sessions already running when the plugin updates still have prompts that name `lock.sh`. After the pull, their `release` call fails, and the lease lapses within 60 seconds. This is the expected cost of every M7 port, not a defect.
- Both PRs edit `scripts/drive-loop.sh`, `tests/acceptance/test_drive_loop.py`, `commands/manage.md`, `commands/upgrade.md`, and `test_allow_coverage.py`. They merge cleanly with each other today.

## Verdict
verdict: OPENED
pr: ENG-289 390 5b8845354e9bb14d805540e57978e75a67c7b8f9 new
pr: ENG-293 391 e2ec5dd5472ccec7fb7c398b423e0c3df3499a83 new
