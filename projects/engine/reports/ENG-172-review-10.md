# ENG-172 review 10

- Branch `eng-172-retro-gather-script`, tip `4df4fd02a5ebdd7b99fe4d07ad015a8e317b3791`, base `origin/main`. Risk high, Type Bug.
- Mode: delta from the tip review-8 bounced (`b4c24e9`, an ancestor of the tip). The Rework 1 code fix (killpg ordering, concurrency) got a full review. Everything else passed review-8, so I checked only the delta `git diff b4c24e9..HEAD` and what it touches: `scripts/retro-gather.sh` (header and `run_collectors`), `commands/upgrade.md:66-68`, and `tests/acceptance/test_retro_gather.py` (the new `REAP_LOG_HOOK` and `ReapTest`).
- Scratch: `worktrees/review-eng-172-retro-gather-script` (removed after this report).

## Blocking findings

None.

## Rework 1 Required fixes

1. `scripts/retro-gather.sh` `run_collectors` (killpg before reap): **landed**. The normal loop now blocks SIGINT/SIGTERM, calls `kill_group(pid)`, then `os.waitpid`, then `reaped.add(pid)`, then restores the mask. The `except Interrupted` path kills and waits only on `live`, the children not in `reaped`. I traced each interleaving:
   - An interrupt before the mask is blocked, or while `os.read` waits: the child is unreaped, so its pid and pgid cannot be reused. The interrupt path kills its group and reaps it, which is safe.
   - An interrupt while the mask is blocked: it is held until `SIG_SETMASK`. By then the pid is in `reaped`, so the interrupt path skips it.
   - The kill comes after pipe EOF, and `collector_child` closes the source file before it writes the status. So the SIGKILL cannot cut off a result. On the crash path (no status JSON), EOF comes only when the child exits, so `wstatus` is still the child's own exit status.
   - Grandchildren in the collector's group are still killed before the reap, so criterion 9 still holds.
   - Fork-loop masking is unchanged.
2. `commands/upgrade.md:66`: **landed verbatim** (re-wrapped across lines 67-68). It now agrees with the drive-cost clause just before it and with `pipelines/retro.md`, which is interactive only.
3. `scripts/retro-gather.sh:51`: **landed verbatim**. It matches `agents/retro.md:35` ("write no retro and report the exit and the stderr reason").
4. `scripts/retro-gather.sh:69`: **landed verbatim**. It matches `pipelines/retro.md:49`.

Beyond the Required fixes, the delta also edits header lines 58-59: "killed after the source exits" became "killed after the source has written its result (before it is reaped)". The code change made the old sentence untrue, so the edit was needed. See note 1 for its crash-path wording.

## Acceptance criteria

The delta re-touches criteria 9 and 15 and the prose part of criterion 14. The other criteria passed at review-8 on code this delta does not change (`git diff b4c24e9..HEAD` touches only `run_collectors`, header comments, upgrade.md and test additions).

1. Regression record: **pass** (review-8; `record` unchanged).
2. Pin before collectors: **pass** (review-8; unchanged).
3. Every state source reads at the pin: **pass** (review-8; unchanged).
4. since-sha ranges and edge cases: **pass** (review-8; unchanged).
5. Window start from the checkpoint: **pass** (review-8; unchanged).
6. PR union: **pass** (review-8; unchanged).
7. Concurrency: **pass**. `run_collectors` still forks every collector before it reads any of them. The implementer re-ran the T:453 sequential break against the changed code, and it fails at T:458.
8. Failure isolation and a pin that cannot be taken: **pass** (review-8; unchanged).
9. No process left alive on the failure path or after TERM: **pass**. Per the trace above, groups are killed before the reap on the normal path and for every live child on the interrupt path. The implementer re-ran the T:484 test, T:495, T:519/T:544 (rejected alternative: kill the pid, not the group) and T:539 against the changed code. The new `ReapTest` adds the guarantee that no killpg targets a reaped pid.
10. Effective window: **pass** (review-8; unchanged).
11. Cost argv: **pass** (review-8; unchanged).
12. LESSONS filter and slug labels: **pass** (review-8; unchanged).
13. allow.sh rule and `test_allow_coverage`: **pass** for the rule test (review-8). `test_allow_coverage` is **unverified** by review, because review runs no acceptance tests. Implementer-9 records 19 tests OK at this tip's prompt files.
14. Prose against the header: **pass**. Review-8's findings 2 and 3 are fixed verbatim, and the agent, pipeline, upgrade.md, init.md and guide.md statements agree with the header (grep of `agents/ commands/ pipelines/ references/ docs/ README.md` for `retro-gather` and `non-zero`).
15. Pre-existing tests keep their assertions; lint and acceptance pass. Pre-existing tests: **pass**. The only test file on the branch is the new one, and the delta adds to it without removing anything. Lint: **pass** (`commands.lint` exit 0 with shellcheck present, no output). `commands.acceptance`: **unverified** (it is acceptance-test's run). Implementer-9 records the spec file passing (25 tests OK).
16. No INVARIANTS.md regressions: **pass**. Review-8's failure on "Rules agree across agents" is fixed (finding 2 landed).

## Invariants touched

- Rules agree across agents: **holds**. The upgrade.md clause now says "stop for the owner's approval", matching the clause before it and common.md Shell commands. The header's caller rules for gather and record match `agents/retro.md:35` and `pipelines/retro.md:49`.
- Merging stays gated: holds (no change).
- Plugin paths stay portable: holds (no change).

## Mutation record check

`mutation-items.sh <scratch> b4c24e9` (the delta range) printed 8 items: T:573, T:576, T:577, T:578, T:580, T:597, T:600, T:601. Each has a row in `ENG-172-implementer-9.md`, and each row's failing line is the item's own:
- T:573 / T:578: the rejected alternative, reap then kill (the old order).
- T:576: drop a source; fails 6 != 7.
- T:577: no kill in the normal loop.
- T:580 / T:601: the interrupt path kills every child (the old code).
- T:597: reverse reap order, so the precondition fails.
- T:600: `die(0)`.

No row is empty, and none fails on setup or on another item. Rows from earlier passes keep their implementer-7 records, shifted +32 lines. Their code is unchanged, except `run_collectors`, whose dependent items (T:453/458, T:484/495, T:519/539/544) were re-run in implementer-9.

`ReapTest` can fail for a real reason:
- `test_each_collector_group_is_killed_before_its_reap` fails under the old order.
- `test_term_kills_no_reaped_collector` first asserts that at least one collector was reaped before TERM (T:597), then fails under the old kill-every-child interrupt path.
- The hook logs only in the script's own process, and it pops `RG_REAP_LOG` so children inherit nothing. If the hook did not load, the log would be empty and T:576 would fail loudly.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

1. `scripts/retro-gather.sh:58-59`: "killed after the source has written its result (before it is reaped)". The kill actually follows EOF on the status pipe. On the crash path (an exception escapes `collector_child` before the status write), the source is killed after it exits without having written a result. Possible wording: "killed once its status pipe closes (before it is reaped) and on an interrupt". I did not block on it: the rare path still kills before the reap, which is what the sentence is there to say.
2. `tests/acceptance/test_retro_gather.py:586-588`: if `test_term_kills_no_reaped_collector` fails before the TERM, the cleanup kills only the script's session. The collectors are in their own groups, so the blocked `sleep` and fake cost (`3 * TIMEOUT`) outlive the failed test. `InterruptTest` avoids this by recording the collector pids and registering a kill for each. This affects only the failure path.
3. Review-8's notes 2 to 7 (`diff.noprefix`, the `--limit 1000` cap, the order dependence in `ConcurrencyTest`, the manifest/stdout interrupt window, the same-day bundle name, no collector timeout) still stand. This delta does not touch them.

## Coverage

- Read: the full delta (`git diff b4c24e9..HEAD`), `run_collectors`, `kill_group`, `collector_child`, `main` and the header of `scripts/retro-gather.sh`, plus the new `REAP_LOG_HOOK` and `ReapTest` next to `InterruptTest` and `FailureTest` in the test file.
- Checked against: `agents/retro.md:35`, `pipelines/retro.md:46-49`, and `commands/upgrade.md:38-68`. I also grepped for `retro-gather` across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` and `README.md`.
- Lint: run, clean.
- Not run (by design): acceptance tests and the spec file. No UI (`commands.preview` is empty). No LSP tool was available.
- REPO.md Review checklist:
  - Every diff: no REPO.md field or format change, no migration needed, plugin paths ok, rule consistency checked.
  - Scripts: header against exit codes; no new git commands or destructive steps in the delta.
  - Engine prompts: only the upgrade.md sentence changed, and it agrees with the pipeline.
  - Bot and Hook: not touched.

## Verdict
verdict: APPROVE
tip: 4df4fd02a5ebdd7b99fe4d07ad015a8e317b3791
