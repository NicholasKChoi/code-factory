# ENG-117 spec gate (report 2)

**Verdict: NEEDS_SPEC**

ticket-lint printed no errors or warnings. I read `origin/main` `scripts/lock.sh`, `tests/acceptance/test_lock.py`, `commands/manage.md` Manager lock, `docs/guide.md` "Manager locks and the footer label", INVARIANTS.md and TASK-GRAPH.md. I ran no tests and made no scratch checkout.

## Gaps

1. **Invariants (item 4)** - The `Invariants` field lists only "Rules agree across agents". Two more entries in INVARIANTS.md match the ticket's paths.
   - "Merging stays gated" has `Paths: ... commands/manage.md, ... scripts/**`, and the ticket touches `scripts/lock.sh` and `commands/manage.md`.
   - "Plugin paths stay portable" has `Paths: commands/**`, and the manage.md edit adds a `$L wait` example.
   - An implementer cannot tell whether these were considered. Fix: list both entries, and add to the manage.md scope that the new example uses `$L` or `${CLAUDE_PLUGIN_ROOT}`, never an absolute path. The wait script adds no `gh pr` step, so the criteria do not contradict "Merging stays gated".

2. **Mutex-hold timing in the wait loop, Scope 1 (item 13, correctness)** - Scope says the loop lives "outside the `flock 8` section". Today `exec 8>` and `flock 8` run at the top level, before the `python3` body, so the whole script is inside the mutex. The implementer must restructure the shell to branch on `wait` before line `exec 8>`, and the ticket does not say how each attempt runs.
   - The natural reading is that each attempt re-invokes `lock.sh acquire` as a subprocess (the Unverified assumption says "re-runs `acquire` per poll"). That is a design choice the ticket should state.
   - It matters because the `repo` resolution (`code-repo.sh`) and the `epoch` in the python body are computed per process. Each attempt must be a fresh process, or `epoch` goes stale and the lapse case (criterion 3) never fires.
   - Fix: add "each attempt is a separate `lock.sh acquire` process (fresh lease clock, same owner/kind env), never an in-process loop inside the python body".

3. **Testable criteria, item 2 (timeout semantics)** - The timeout is wall-clock seconds, but the ticket does not say whether one last attempt is made at the deadline. Criterion 3 and a timeout of 0 depend on it. Decimal values such as `1.5` are also unspecified. Fix: state "a final attempt is made when the deadline is reached before exit 3", and either accept only integers or define decimals.

4. **Untested hotspots (item 16, risk high)** - The hotspots are covered by criteria 1 (no takeover of a live holder), 5 (mutex not held across the sleep) and 3 (lease lapse), plus 8 for drive kind. One is not covered.
   - Hotspot: `wait` returns `ACQUIRED` and exits 0 only after its own acquire actually wrote the lock. A wait that mis-parses the child's output, for example treating a child `HELD` (exit 3) as success or swallowing a non-0/3 exit, would run two managers.
   - Fix: add a criterion that a child exit other than 0 or 3 (for example an unwritable state dir) makes `wait` exit non-zero without printing `ACQUIRED` and without retrying until timeout. Name a test that fails on that.
   - Related: criterion 2 has the waiter signal "running" only via the first-refusal stderr line. State that the test synchronizes on that line, so it is not timing-based.

## Notes (non-blocking)

- The default timeout and poll-interval env var are left to the implementer. That is acceptable. The manage.md text should say which timeout the session passes: either omit the argument and use the default, or state a value.
- Criterion "No README or `docs/guide.md` subcommand list omits `wait`" is a doc-wording search, which is allowed. `README.md` has no `lock.sh` mention at `origin/main`, so only `docs/guide.md` line ~294 matters.
- `LockExitCodeTest` has no usage-line assertion, so changing the `usage:` line breaks no existing test.
- No other open ticket touches `lock.sh`. ENG-116 only shares the CHANGELOG, which the ticket handles.
