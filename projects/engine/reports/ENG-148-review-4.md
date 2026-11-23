# ENG-148 review 4

- Branch eng-148-drive-loop-lock-fd-not-leaked, tip c759be5, base origin/main (1380d69). Full review (first review of this ticket).
- Verdict: **REQUEST CHANGES**

The fix is correct: `9>&-` on the `"$claude"` command in `run_claude` (scripts/drive-loop.sh:188) closes the loop lock for the discovery session and for every pass, and the `8>&-` at the discovery call site (scripts/drive-loop.sh:383) still works. The remaining problems are in the regression test, its mutation record, and one header sentence the ticket asks for.

## Blocking findings

1. tests/acceptance/test_drive_loop.py:440-455 - test - The row "left by the discovery session" never checks that the lingering process came from the discovery session. It relies on `due=("standalone",)` making step 0 the discover session, but nothing asserts that. If discovery stops being due (a change to `discovery_off`, `discovery.sh due`, or the REPO.md template), step 0 runs as pass 1 and the row turns into a second copy of the pass case. It keeps passing, and the discovery case goes untested without any failure (common.md Tests: a test whose meaning depends on the data first asserts that condition). Implementer mutation 3 shows the row covers the discovery leak today, but nothing keeps it that way. - Direction: add the expected session prompts to each row and assert them after the drive, using the module's existing `prompts(s)`, `DISCOVER`, `PASS` (test_drive_loop.py:873-878):
   `("left by a pass", [...], (), [PASS, PASS])` and `("left by the discovery session", [...], ("standalone",), [DISCOVER, PASS])`, then `self.assertEqual(prompts(s), want)` right after `self.assertEqual(code, 0, lines)`.
   The new assertion fails on this production change: in scripts/drive-loop.sh, `discover_at_start`, treat `discovery.sh due` exit 0 as not due (skip the `run_claude ... discover` call at :383). For the discovery row the value moves from `[DISCOVER, PASS]` to `[PASS]`. Precondition: the scratch factory's REPO.md has `standalone: 24h` and no discovery run is recorded, so discovery is due at the base (as `test_discover_session_env_lock_owner_and_flock_window` already relies on). Record that break in the implementer report.

2. tests/acceptance/test_drive_loop.py:451 (and the record in reports/ENG-148-implementer-3.md "Mutation checks" and "Bug regression at base") - test - The implementer says the test file changed after the mutation scratch and the base-regression scratch were made: the cleanup line went from `os.kill` to `subprocess.run(["kill", ...])` between the two hash readings (2a9282f2 -> d7eb7735). By the review rule, a break no longer counts for an item whose test changed after the break was recorded, so the shipped test has no current failing break for either row, the flock assertion, or the `/proc/<pid>/stat` aliveness assertion. - Direction: after finding 1 is fixed, rerun breaks 1-4 and the base run (both rows must fail at the `fcntl.flock` line at 1380d69) against the final test file. Also run the new `prompts` break from finding 1. Record them in the new implementer report, with the before and after task-checkout hashes matching.

3. scripts/drive-loop.sh:21 - contract (text) - The ticket Scope asks the header to "state that no session inherits the loop's own lock descriptor either". The header says this only in the discovery paragraph (:52-53, "run_claude, which inherits neither this flock's descriptor nor the loop's own lock descriptor"). The paragraph that covers every session (:21, "Every session starts in run_claude: ...") does not mention the descriptor, so the header never says that pass sessions are started without it. - Direction: replace line 21's opening
   `# Every session starts in run_claude: with --plugin-dir when code-factory is not an installed plugin,`
   with
   `# Every session starts in run_claude, without the loop's lock descriptor: with --plugin-dir when code-factory is not an installed plugin,`
   (rewrap the paragraph as needed). Facts to keep: every session starts in run_claude, and the list that follows (--plugin-dir when not installed, --strict-mcp-config with an empty --mcp-config, the other plugins disabled through --settings, the four env vars). Leave lines 52-53 as they are; they are true (`8>&-` at :383, `9>&-` at :188).

## Spec gaps

None.

## Acceptance criteria

- Pass-left lingering process does not hold `drive-<key>.lock`, and the test fails at the base: **pass** in code (`9>&-` at :188). The implementer's base run fails at the flock line (BlockingIOError), but that record predates the final test file (finding 2).
- Same for the discovery session, covered separately: **pass** in code. The test row exists, but it does not prove the process came from the discovery session (finding 1).
- The test proves the process was alive when the lock was checked: **pass**. `/proc/<pid>/stat` is read after the flock and must not be state Z; mutation 4 (kill the lingering process) fails it on that check. Its record is stale (finding 2).
- Pre-existing drive-loop tests keep their assertions: **pass**. No assertion changed. The stub now also records the pid and accepts an optional `linger_s` (default 3, as before), and `start` passes `STUB_LINGER_PID`. That is setup only. `test_discover_session_env_lock_owner_and_flock_window` (:924-937) is unchanged.
- `commands.lint` and `commands.acceptance` pass: lint **pass** (I ran it in the scratch: exit 0, shellcheck present, no output). The acceptance suite is **unverified** by me (review runs no acceptance tests). The implementer reports test_drive_loop.py as 39 OK.
- No INVARIANTS.md regressions: **pass**.

Invariants touched:
- Merging stays gated (Paths scripts/**): holds. No `gh pr` call was added.

spec-checklist: Contracts (no Key-surface names changed), Scope (none of the Out of scope items was implemented; the `"$claude" plugin list` call at :156 still runs with fd 9 open, but it is short-lived and the ticket puts it out of scope), Naming (fine). Engine-invariant items: only the `gh pr` item applies, and it holds.

## Bot reconciliation

REPO.md has no `reviewBot` block, so the review bot was not run.

## Non-blocking notes

- CHANGELOG entry matches the whole branch diff (LESSONS CHANGELOG rule).
- Line 442 of the test is about 118 characters, longer than its neighbours. No linter enforces a length.
- Every `start` call now sets `STUB_LINGER_PID`, so the existing linger user (:927) also writes linger.pid. This is harmless.
- UI inspection: not applicable (`commands.preview` is empty; no UI in the diff).

## Coverage

Reviewed: scripts/drive-loop.sh (header, `run_claude`, the discovery call site, the lock and renewer at :106/:130/:534), tests/acceptance/test_drive_loop.py (stub, `start`, LoopLockTest, the discovery tests at :873-937), CHANGELOG.md. docs/guide.md has no descriptor statement that this change makes untrue.
REPO.md Review checklist: Every diff (no REPO.md, state, or template change; CHANGELOG entry present). Scripts: the usage header and exit codes are unchanged, the diff adds no git command or destructive step, and nothing depends on the login environment. LESSONS entries applied: CHANGELOG, acceptance git-version (the test does not depend on git behavior), state-dir (the lock stays under the state dir). LSP not available; callers of `run_claude` found by grep (:383, :437). REVIEW.md: absent.
