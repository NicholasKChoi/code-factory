# ENG-148 implementer 5 (Rework 1)

- Branch eng-148-drive-loop-lock-fd-not-leaked, tip 1e93a39609bcb72d29056728a63c83de4f119ac7 (previous tip c759be5; two new commits 004e9c9, 1e93a39), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-148-drive-loop-lock-fd-not-leaked.
- checkout.sh task: reused. The checkout had no `origin/<branch>` ref, so no own-commit check applied.

## Files touched
- scripts/drive-loop.sh: header line 21 now opens "Every session starts in run_claude, without the loop's lock descriptor: with --plugin-dir when code-factory is not an installed plugin, ..." (rewrapped, the required text; the facts that follow are kept).
- tests/acceptance/test_drive_loop.py: `LoopLockTest.test_lingering_process_does_not_hold_the_loop_lock` rows carry the expected prompts (`[PASS, PASS]`, `[DISCOVER, PASS]`); `self.assertEqual(prompts(s), want)` right after the exit-code assertion. The discovery row's first stub step is now `{**CHANGED, "linger": True, "linger_s": 8}` (see mutation 5).

## Required-fixes checklist
- [x] Rows have expected prompts and `assertEqual(prompts(s), want)`; the skip-discovery break is recorded below.
- [x] Base run and mutation breaks 1-4 plus new breaks rerun against the final test file.
- [x] Header line 21 replaced as given.

## Tests
- test_drive_loop.py whole file: 39 tests OK (run after the final edit). The new test encodes: a process left by a pass, or by the discovery session, does not hold `drive-<key>.lock`; the process is alive (not state Z) when the lock is taken; the stub saw the expected prompts, so the discovery row really ran a discovery session.
- No acceptance spec beyond this file was edited. Single-file command: `python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py` (`-k LoopLockTest` for the one test).
- No pre-existing test edited. Pinned outputs: none.

## Doc claims
- scripts/drive-loop.sh:21, "Every session starts in run_claude, without the loop's lock descriptor": true by `9>&-` on the `"$claude"` command in `run_claude` (:188), whose two callers are :383 and :437.

## Bug regression at base
- Base 1380d69f8528213aabbd4b2b5d9e4d15af95663d (`regress-ENG-148` scratch, final test file copied in, removed afterwards). Command: `python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py -k LoopLockTest`. Both rows fail at `fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)` with BlockingIOError (errors=2).

## Mutation checks
All in scratch `mutate-ENG-148` (created from the final committed branch, so no copy-in was needed; provisioning none: the repo has no install, codegen, or acceptanceSetup). Run against the final test file (tip 1e93a39). Each break reset with `git checkout -- scripts/drive-loop.sh` and `git diff --exit-code` clean. The command was the single-file command with `-k LoopLockTest`.
1. drive-loop.sh:188 drop `9>&-` (base behavior, the rejected alternative): both rows fail at the flock line, BlockingIOError.
2. Drop `9>&-` at :188, add `8>&- 9>&-` at the discovery call (:383) only: only "left by a pass" fails at the flock line.
3. Drop `9>&-` at :188, add `9>&-` at the pass call (:437) only: only "left by the discovery session" fails at the flock line.
4. Keep `9>&-`, kill the lingering pid after the claude call: both rows fail at the `/proc/<pid>/stat` open (FileNotFoundError), the aliveness assertion.
5. (new) `discover_at_start` (:375) `if (( due_rc == 1 ))` -> `if (( due_rc == 1 || due_rc == 0 ))`, so a due discovery is treated as not due: "left by the discovery session" fails on `assertEqual(prompts(s), want)` (`[PASS, PASS] != [DISCOVER, PASS]`). The pass row stays green. A first attempt that removed the `run_claude` discover call crashed the loop (the `summarize` read of a missing stream) and failed inside `drive()` with an IndexError before reaching the prompts assertion; that is why the discovery row's step 0 became `{**CHANGED, ...}`, so a skipped discovery now reaches the prompts assertion with the pass running instead of ending the loop early. After that change the row still passes at tip.
6. (new) `if (( due_rc == 1 ))` -> `if false` and `elif (( due_rc != 0 ))` -> `elif false` (discovery runs although not due): "left by a pass" fails on `prompts(s)` (`[DISCOVER, PASS] != [PASS, PASS]`); the pass row's prompts assertion is therefore failable.
- Task checkout record before creating the scratch and after removing it: status empty both times, tracked-diff hash e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 both times (identical).
- A helper script used to apply breaks was written at the worktrees directory (outside both checkouts) and deleted.

## Build, lint
- codegen, build: not set. Lint (`commands.lint`: bash -n, py_compile, shellcheck -S warning): rc 0, no issues. `commands.unit` (bot tests) not run: the diff touches no bot code.

## Invariant check
- Merging stays gated: no `gh pr` call added. Upheld.

## Unverified assumptions added
- none.

## Out-of-scope findings
- none.

## Status
needs_review
