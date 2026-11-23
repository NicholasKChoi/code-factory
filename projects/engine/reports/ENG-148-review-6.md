# ENG-148 review 6

- Branch eng-148-drive-loop-lock-fd-not-leaked, tip 1e93a39, base origin/main (1380d69). Full review after Rework 1 (previous review: reports/ENG-148-review-4.md, REQUEST CHANGES at c759be5).
- Verdict: **APPROVE**

All three Rework 1 fixes landed. The fix itself is unchanged since c759be5: `9>&-` on the `"$claude"` command in `run_claude` (scripts/drive-loop.sh:188), which both callers use (:383 discovery, :437 pass). The `8>&-` at :383 still works.

## Blocking findings

None.

## Rework 1 required fixes

1. Each row now has its expected prompts, and the test asserts `self.assertEqual(prompts(s), want)` (tests/acceptance/test_drive_loop.py:439-451): `[PASS, PASS]` for the pass row and `[DISCOVER, PASS]` for the discovery row. **Landed.** The implementer's break 5 is the production change my review-4 direction named: `discover_at_start` treats `due` exit 0 as not due (:375). It turns the discovery row red on the prompts assertion (`[PASS, PASS] != [DISCOVER, PASS]`). The implementer first tried deleting the `run_claude` call, but that crashed `summarize`. So the discovery row's step 0 became `{**CHANGED, ...}`, which lets a skipped discovery reach the prompts assertion. This is setup in the new test only. A discovery session that changes TASK-GRAPH is realistic, and at the tip pass 1 (UNCHANGED) still ends the loop. Break 6 (discovery runs although not due) shows the pass row's prompts assertion can fail.
2. The base run and breaks 1-4 were rerun, with breaks 5 and 6 added, all against the final committed test file at 1e93a39. The scratch was built from the committed branch, and the task-checkout record is identical before and after (status empty, hash e69de29). **Landed.** The base run at 1380d69 fails both rows at the `fcntl.flock` line (BlockingIOError).
3. (text) Header line 21 now opens `# Every session starts in run_claude, without the loop's lock descriptor: with --plugin-dir when` and continues `code-factory is not an installed plugin, ...` on the next line. **Landed.** Every fact in the original paragraph survives: --plugin-dir when the plugin is not installed, --strict-mcp-config with an empty --mcp-config, other plugins disabled through --settings, and the four env vars. Lines 52-53 are unchanged and still true.

## Spec gaps

None.

## Acceptance criteria

- A lingering process left by a pass does not hold `drive-<key>.lock`, and the test fails at the base: **pass**. The code is `9>&-` at :188. Break 1 (dropping it) fails the row at the flock line, and so does the base run.
- Same for the discovery session, covered separately: **pass**. Break 3 (closing fd 9 only on the pass call) fails only the discovery row. The prompts assertion now pins that step 0 is the discovery session.
- The test proves the process was alive when the lock was checked: **pass**. It reads `/proc/<pid>/stat` after the flock and asserts the state is not Z. Break 4 (kill the lingering pid) fails it.
- Pre-existing drive-loop tests keep their assertions: **pass**. The delta c759be5..1e93a39 touches only the new LoopLockTest, and no pre-existing assertion changed over the whole branch.
- Each row asserts the prompts the stub saw, and skipping the discovery turns the discovery row red (rework 1): **pass**. Break 5 shows it.
- The drive-loop.sh header says every session starts in `run_claude` without the loop's lock descriptor (rework 1): **pass**, at :21. The code makes it true (:188, whose only callers are :383 and :437).
- `commands.lint` and `commands.acceptance` pass: lint **pass** (I ran it in the scratch: rc 0, shellcheck present, no output). Acceptance is **unverified** by me, since review runs no acceptance tests. The implementer reports test_drive_loop.py at 39 OK after the final edit.
- No INVARIANTS.md regressions: **pass**.

Invariants touched:
- Merging stays gated (scripts/**): holds. The diff adds no `gh pr` call.

Mutation record against the checked unit (the new test, its two rows, the prompts, flock, and aliveness assertions):
- pass row: breaks 1, 2, 6
- discovery row: breaks 1, 3, 5
- flock assertion: breaks 1, 2, 3
- aliveness assertion: break 4
- prompts assertion: breaks 5 and 6

Every item has a failing break recorded against the final test file.

Bug type: the regression test fails at the base on the assertion that names the bug (the flock line). The fix sits at the cause the Context names (`run_claude`), not at the call sites.

spec-checklist: Contracts (no Key-surface names changed), Scope (no out-of-scope item was implemented), Naming (fine). Of the engine-invariant items only the `gh pr` item applies, and it holds.

## Bot reconciliation

REPO.md has no `reviewBot` block, so the review bot was not run.

## Non-blocking notes

- scripts/drive-loop.sh:23 is now 131 characters after the partial rewrap, the longest line in the header (its neighbours run about 100). No linter enforces a length. Moving `CODE_FACTORY_DRIVE_STREAM (the stream file),` to line 24 would match the rest.
- `self.assertEqual(code, 0, lines)` (test:450) and the single-pid unpack (test:453) are guards on the setup, not claims of the test, and no break in the record targets them. Both fail on obvious changes (a non-zero loop exit, a second linger).
- The aliveness check (break 4) fails on the `/proc` open (FileNotFoundError), because the reparented sleep is reaped at once. The `!= "Z"` comparison covers the case where it has not been reaped yet. Together they are one aliveness check.
- UI inspection: not applicable (`commands.preview` is empty and the diff has no UI).

## Coverage

Reviewed:
- the whole branch diff (origin/main...HEAD) and the rework delta (c759be5..1e93a39)
- scripts/drive-loop.sh: the header at :21-23 and :49-53, `run_claude` at :175-189, `discover_at_start` at :363-403, and the lock at :106, :130, and :534
- tests/acceptance/test_drive_loop.py: the stub, `drive` and `start`, LoopLockTest, and `prompts`, `DISCOVER`, `PASS`
- CHANGELOG.md

REPO.md Review checklist:
- Every diff: no change to REPO.md, state, or templates; CHANGELOG entry present.
- Scripts: the usage header and exit codes are unchanged; the diff adds no git command or destructive step; nothing depends on the login environment.

Also: LESSONS entries were applied as in review 4. LSP was not available, so I found the callers of `run_claude` with grep (:383, :437). There is no REVIEW.md. I could not review the acceptance-suite run myself, since review does not run it.
