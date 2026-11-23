# ENG-148 implementer report 3

- Ticket ENG-148, branch eng-148-drive-loop-lock-fd-not-leaked, tip c759be5325a4c43a109b8f5da7da1ba92d323a60 (base 1380d69).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-148-drive-loop-lock-fd-not-leaked

## Files touched
- scripts/drive-loop.sh: `run_claude` starts `"$claude"` with `9>&-`; header sentence now says the session inherits neither the discovery flock's descriptor nor the loop's own lock descriptor. The `8>&-` at the discovery call is unchanged.
- tests/acceptance/test_drive_loop.py: stub `linger` step records its pid to `STUB_LINGER_PID` (optional `linger_s` sets the sleep, default 3, so existing users are unchanged); new `LoopLockTest.test_lingering_process_does_not_hold_the_loop_lock` with two rows (left by a pass, left by the discovery session).
- CHANGELOG.md: Unreleased entry.
- docs/guide.md: no edit; nothing there became untrue.

## Tests
- Acceptance file test_drive_loop.py: `timeout 100 python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py` -> 39 tests OK (includes the new one). Single new test: `... -k LoopLockTest` OK.
- `commands.unit` (bot/tests): 113 run, OK, 36 skipped (discord.py not installed locally).
- Whole `commands.acceptance` suite not run (acceptance-test's).
- Invariants encoded: after the loop ends, `drive-<key>.lock` can be taken with a non-blocking flock while the lingering process is still alive, for a pass-left and a discovery-left process. Aliveness check: the pid is read from the file the stub wrote, and `/proc/<pid>/stat` must exist and not be state Z, checked after the flock attempt. The sleep is 8 s so the check is prompt relative to it.
- Pre-existing tests edited: none changed in assertions. The stub gained pid recording and `linger_s`; `start` passes the new env `STUB_LINGER_PID`. `test_discover_session_env_lock_owner_and_flock_window` unchanged and passing (discovery lock held during discovery, free before pass 1).

## Doc claims
- scripts/drive-loop.sh header: "through run_claude, which inherits neither this flock's descriptor nor the loop's own lock descriptor". True: discovery call site passes `8>&-` and `run_claude` passes `9>&-` (the loop lock is `exec 9> "$lock"`).
- CHANGELOG: describes the same behavior; verified by the new test.

## Bug regression at base
- Scratch `regress-ENG-148` at base 1380d69 with the new test copied in: `python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py -k LoopLockTest` -> both rows error at `fcntl.flock(f, LOCK_EX|LOCK_NB)` with `BlockingIOError: [Errno 11] Resource temporarily unavailable`. Scratch removed.

## Mutation checks
All ran in scratch `mutate-ENG-148` (provisioning: none needed, repo has no install/codegen/acceptanceSetup; branch files copied in and committed). Each break reset with `git checkout -- scripts/drive-loop.sh` then `git diff --exit-code` clean.
1. drive-loop.sh `run_claude` (line ~188): drop `9>&-` (the base behavior, the rejected alternative) -> both rows fail at the flock line, BlockingIOError.
2. Drop `9>&-` in `run_claude`, add `8>&- 9>&-` at the discovery call only -> only the "left by a pass" row fails (BlockingIOError at flock).
3. Drop `9>&-` in `run_claude`, add `9>&-` at the pass call only -> only the "left by the discovery session" row fails (BlockingIOError at flock).
4. Keep `9>&-`, add after the claude call `xargs -r kill < $STUB_LINGER_PID || true` -> both rows fail at the `/proc/<pid>/stat` open (FileNotFoundError), proving the aliveness assertion can fail on its own.
- Status listing and tracked-diff hash taken in the task checkout before creating the scratch: ` M scripts/drive-loop.sh`, ` M tests/acceptance/test_drive_loop.py`, hash 2a9282f2. After removal the listing matched; the hash differed (d7eb7735) only because I edited the test's cleanup line (`kill` via subprocess instead of `os.kill`) between the two readings, in the task checkout, not through any mutation. I reran the test and the file after that edit (39 OK).
- Initial slip: I made the first edit in the main checkout and reverted it (`git checkout -- scripts/drive-loop.sh`, status clean) before running checkout.sh; no other main-checkout change.

## Build, lint
- codegen/build: not set. Lint (`commands.lint` equivalent: bash -n, py_compile, shellcheck -S warning): exit 0, zero issues.

## Invariant check
- Merging stays gated: no `gh pr` call added. Upheld.

## Unverified assumptions added
- none.

## Out-of-scope findings
- none.

## Status
needs_review
