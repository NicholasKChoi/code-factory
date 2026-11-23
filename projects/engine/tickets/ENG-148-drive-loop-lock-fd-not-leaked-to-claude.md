# ENG-148: Keep the drive loop's lock descriptor out of every claude session

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated (the change adds no `gh pr` call)
- **Unverified assumptions**: none
- **LOC estimate**: 5 (scripts/drive-loop.sh `run_claude`, one redirection plus the header sentence; business logic only)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md standalone bug, follow-up of ENG-135 (seen in mutation D27)

## Context

`scripts/drive-loop.sh` takes a non-blocking `flock` on `drive-<key>.lock` through descriptor 9 (`exec 9> "$lock"`) and every `claude` session started by `run_claude` inherits it. A process a session leaves running (a background command, a server) then keeps the flock after the loop exits, so the next start, including the queued-answer restart (`--from-answer`, or the `exec bash` re-run at loop end), fails with "loop already running" (or queues a pass nobody runs).

### Cause

`run_claude` runs `"$claude" ...` with fd 9 open; only the lock renewer subshell (`exec 9>&-`) and the discovery call (`8>&-` on the discovery flock descriptor) close an inherited descriptor. The discovery session call goes through the same `run_claude`, so it leaks fd 9 too. The discovery flock (fd 8) is already closed on that call and is released before pass 1 (`exec 8>&-` at the end of `discover_at_start`), so the main passes do not inherit it. The loop's other children (`lock.sh`, `next.sh`, `discovery.sh due`, the `python3` summarizers) are short-lived and exit before the loop ends, so they cannot hold the lock past it. The existing discovery test pins that the session holds no discovery-lock descriptor (`dlock_fds`) and has a `linger` step, but nothing checks the loop lock after the loop ends.

Docs: `docs/guide.md` Manager locks and the footer label

## Scope

- `scripts/drive-loop.sh`: make `run_claude` start the `"$claude"` session with descriptor 9 closed, so both its callers (the discovery session and each pass) get it from the one place. Keep the existing `8>&-` at the discovery call site working.
- `scripts/drive-loop.sh` header comment: the sentence that discovery runs through `run_claude` "which does not inherit the flock's descriptor" names only the discovery flock; make the header state that no session inherits the loop's own lock descriptor either.
- `tests/acceptance/test_drive_loop.py`: add a regression test. The stub `claude` already has a `linger` step (a detached process holding every inherited descriptor); reuse it. Existing tests that use `linger` keep their assertions.
- `docs/guide.md` Manager locks and the footer label: says `drive-loop.sh` holds the lock across its passes; no statement becomes untrue, so no edit unless the implementer finds one.

**Out of scope:** the manager lock (`lock.sh`) and its lease; closing descriptors for the loop's short-lived non-claude children; the discovery flock behavior; any change to `--from-answer` queuing.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] After a loop whose pass session leaves a process running, `drive-<key>.lock` can be taken with a non-blocking flock while that process is still alive, so an immediate second start does not report "loop already running". The regression test covers a lingering process left by a main pass, and fails at the base.
- [ ] The same holds when the lingering process is left by the discovery session (the `due` path), which a test covers separately from the pass case.
- [ ] The test proves the process was alive when the lock was checked, so it cannot pass because the process had already exited.
- [ ] Pre-existing drive-loop tests keep their assertions (the discovery lock stays held during the discovery session and free before pass 1).
- [ ] Each row of the new test asserts the prompts the stub saw (`[PASS, PASS]` for the pass row, `[DISCOVER, PASS]` for the discovery row), so the discovery row cannot degrade into a second pass row; skipping the discover `run_claude` call turns it red. (rework 1)
- [ ] The drive-loop.sh header states that every session starts in `run_claude` without the loop's lock descriptor. (rework 1)
- [ ] `commands.lint` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-22 (review)

Findings (review at tip c759be5, report reports/ENG-148-review-4.md):

- tests/acceptance/test_drive_loop.py:440-455: the discovery row never checks the lingering process came from the discovery session.
- tests/acceptance/test_drive_loop.py:451 and the implementer record: the test changed after the mutation and base runs, so those records no longer count.
- scripts/drive-loop.sh:21: header says no session gets the loop's lock descriptor only in the discovery paragraph (text).

Required fixes:

- [ ] Give each row its expected prompts (`[PASS, PASS]` pass row, `[DISCOVER, PASS]` discovery row) and assert `prompts(s) == want`. Record the new break: skip the discover `run_claude` call at drive-loop.sh:383, which must turn the discovery row red.
- [ ] Rerun the base regression run, mutation breaks 1-4, and the new break against the final test file, and record them in the report.
- [ ] (text) Replace the opening of drive-loop.sh line 21 with: `# Every session starts in run_claude, without the loop's lock descriptor: with --plugin-dir when code-factory is not an installed plugin,`
