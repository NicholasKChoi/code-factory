# ENG-266 review (report 10)

- Ticket: ENG-266 (Feature, risk high), after Re-spec 2. Branch `eng-266-drive-loop-plugin-updated`,
  tip `8786ffd8c9966bc2a3403873c32f5e9009a946c8`, base `origin/main` (`fc5887b`). This is a full review
  of the diff against the corrected ticket. I read the delta since review 6 (`8b8b008..8786ffd`: the
  lease wait and its tests) line by line.
- Scratch: `worktrees/review-eng-266-drive-loop-plugin-updated` (removed after this report).
- Diff: `scripts/drive-loop.sh`, `scripts/drive-end.py`, `bot/run.py` (docstring), `docs/guide.md`,
  `tests/acceptance/test_drive_loop.py`, `tests/acceptance/test_drive_end.py`.

## Blocking findings

- scripts/drive-loop.sh:161-183 - contract / correctness - **The check reads a broken `plugin.py` as
  "nothing missing".**
  - The comment at :161-162 says "a resolver that fails for another reason prints plugin.py".
  - The code does not do that. The inline resolver uses `sys.exit(1)` (:178) to mean "every name
    resolves", and :181 maps `rc == 1` to "none missing". An uncaught Python exception also exits 1, so
    a `plugin.py` that fails to import also passes the check. Examples: a syntax error, or a file
    pull-main has only partly written (git writes checkout files in place).
  - Reproduced: a `plugin.py` holding `def script_cmd(:` under the same `python3 - <dir> lock` heredoc
    exits rc=1.
  - What happens next:
    - The preflight passes and `lock_cmd acquire` fails (`plugin.py exec` raises). `held` is then
      empty.
    - A plain start prints "a manager is already running for <slug>:" and exits 1, which is a false
      message.
    - A `--from-answer` start, which is the bot's restart from a drive request, prints "...it routes
      the answer before it ends" and exits 0. It leaves no log, no request, and no ping. That is the
      silent drop the preflight exists to prevent ("a broken install cannot cycle silently").
    - Mid-run, the iteration-top check passes. Every `lock_cmd` call and `session_settings` then fail,
      so the loop ends `stopped: pass failed` instead of `plugin-updated`.
  - Scope item 1 requires that the resolved names "must resolve". A resolver that cannot load does not
    meet that.
  - Direction: make "every name resolves" an outcome an uncaught exception cannot produce. For example,
    the heredoc exits 0 with no output when all resolve and prints the name when one is missing. Then
    `plugin_missing` returns 1 only on rc 0 with empty output, echoes the output on rc 0 with output,
    and prints `plugin.py` on any non-zero rc. Add a row to
    `test_a_script_missing_at_start_stops_the_loop_loudly` (`test_drive_loop.py:2087`) for a
    `plugin.py` that raises on import:
    - Precondition: the file exists, so the literal-file loop passes it.
    - At the tip: the loop does not stop at the preflight. It exits 1 with the "a manager is already
      running" stderr line, not the install-incomplete line.
    - After the fix: it exits 1 with
      `drive-loop.sh: the plugin install is incomplete: plugin.py is missing from <root>/scripts`, with
      no lock, no session, and no request.
    - The break it fails on: `drive-loop.sh:178`/`:181` restored to the `sys.exit(1)` / `rc == 1`
      mapping.

## Acceptance criteria

1. pass - `test_a_script_missing_at_start_stops_the_loop_loudly` (`:2087`) has 10 rows with a scanner
   due. Each row checks exit 1, the single stderr line, no session, no lock file, no request, and that
   classify gives `stop`/`yes` with the name in `reason`. The preflight (`drive-loop.sh:205-213`) runs
   before `code-repo.sh`, usage-cap, the flock, and `acquire`. The blocking finding is a case this
   criterion does not name (a resolver that fails to load), filed as a new criterion.
2. pass - `:2104`: 7 literal rows, exit 0, one pass, and the updated line followed only by the total and
   `ended`. `:2122`: all 11 names removed during the debounce, no session.
3. pass - `:2136` has sh, py, and neither rows for `lock` and the 3 guards. The F-shonly break fails the
   py rows.
4. pass, partly by reading - The flock and manager lock are free at the write for every row, the
   `plugin.py` row included now (`:2120`), and `source=drive-loop` is set. The `--lean`, no-downgrade,
   and failed-write clauses go through the same `leave_request || exit 1` (`drive-loop.sh:906`) that
   `DeferredDriveTest` covers for a yield. No test runs those three on this end (note 1).
5. pass - `:2158`:
   - For `lock` and `plugin.py`, the end has exit 0, a request, and a free flock.
   - `watched` reads `manager=free` at the moment the request is written. The W-nowait and
     W-afterwrite breaks fail it at `:2174`.
   - Another owner's `acquire` succeeds, and no loop or renewer pid is left.
   - `:2181` checks that only the failed-release end waits: the `plugin.py` row records one lease
     wait and the `next.sh` row none (W-always fails it).
   - Code (`drive-loop.sh:887-900`): the failed release goes on only when `updated` is set.
   - Lease liveness in `lock.sh` is `epoch - renewedEpoch < LEASE`. Waiting `LEASE` seconds after the
     renewer is killed therefore always puts the stale lease past expiry.
6. pass - `test_drive_end.py` adds one row each to classify (`:164`), notify (`:354`), and footer
   (`:498`). `test_drive_loop.py:2117` classifies a log the loop wrote.
7. pass - `:2200` checks the phase, yield-requested, and release calls through the `.py` stub, and that
   the owner is still held after a pause longer than the lease (the renew went through `.py`).
8. pass - `:2219` py rows run the stub with `[--lean] <project>`. The `.sh` restart is covered by
   `:2247` and the pre-existing rerun tests.
9. pass - `:2219` neither rows check exit 1, that the whole stderr is the one line, and the request
   (`lean=yes` for `--lean`).
10. pass - `:2247` starts with `scripts/drive-loop.sh` from cwd = the plugin copy. It runs two passes,
    has no `plugin-updated` line, and prints the restart line. The O-relown and S-base breaks fail it.
11. pass - `:2263` covers a swap between passes and between discovery and pass 1. The unchanged
    `session_hooks` test pins the `.sh`-only value.
12. pass - Pre-existing tests got setup-only edits: STUB step keys, `start` cwd/script parameters, and
    the `plugin_copy` split. The three `test_drive_end.py` changes are added rows. No assertion
    changed.
13. pass - The header (:55-59, :80-103), the `drive-end.py` docstring, the `bot/run.py` docstring, and
    the `docs/guide.md` Stops and Messages bullets state the plugin-updated end, that it sends no ping,
    and that the loop restarts from the request. The header states the new lease wait (:91-94, :101-102),
    and it matches the code. The comment at :161-162 is the blocking finding.
14. pass for lint - `commands.lint` passes in full at the tip: bash -n, py_compile, shellcheck -S warning
    (installed at /usr/bin/shellcheck), allow coverage, load budget, and migration-check. I did not run
    the full suite (review runs no acceptance tests). The implementer records 97/97 modules passing at
    the tip.
15. pass - see Invariants.

Mutation record: I ran `mutation-items.sh check` over `origin/main` with `ENG-266-implementer-5.md` and
`ENG-266-implementer-9.md`. It printed nothing (exit 0), and the hash is current. I read the claim rows
for the renamed and new tests (`:2158`, `:2181`), and each one cites an assertion that checks its claim.
`--skip-hash` was not needed because no acceptance-test report exists.

## Invariants touched

- Merging stays gated (scripts/**): holds. No gh call was added.
- No owner answer is lost (bot/**; the change there is docstring only): holds for every case the
  ticket names. The failed-release end now waits out the lease, so the bot's restart no longer meets
  `HELD drive` and drops the request.
  - The blocking finding is a remaining path that drops a drive request silently: the `--from-answer`
    acquire on a broken `plugin.py`.
  - It loses a request, not an answer. QUESTIONS.md is untouched.

## Bot reconciliation

REPO.md has no `reviewBot` block, so no bot ran.

## Non-blocking notes

1. Criterion 4's `--lean`, no-downgrade, and failed-write clauses have no test on the plugin-updated
   end. They are covered by reading, through the shared `leave_request`. A `plugin-updated` row in
   `DeferredDriveTest` would cover them, and that is left to acceptance-test.
2. During the failed-release wait (up to 60 s) the loop still holds its flock after its log reads
   `ended`. A `--from-answer` start in that window only touches the rerun marker and exits 0. The
   request written next restarts the loop, and that loop then sees the marker, so nothing is lost.
3. The wait uses the loop's own `CODE_FACTORY_LOCK_LEASE`, while `lock.sh` judges liveness by each
   caller's own value. They agree when the bot and the loop share one environment, which is the normal
   case.
4. `drive-loop.sh:380-385`: if a guard disappears between the iteration-top check and
   `session_settings`, the pass is recorded as `error`. A second failure in a row then stops the loop
   with `stopped: pass failed` instead of `plugin-updated`. The window is narrow.
5. A `lock` that vanishes between the preflight and `acquire` in a `--from-answer` start takes the
   existing "a manager is already running" exit 0. The spec accepts this ("each existing exit-status
   branch applies"), and the window is narrow.
6. `docs/guide.md:348`: "it stops between passes" also covers the stop before pass 1. The wording is
   loose but not wrong.
7. Line wrapping: `drive-loop.sh:59`, `bot/run.py:26` (about 170 columns), and `docs/guide.md:347-349`
   are wrapped unevenly compared with the roughly 100-column text around them.
8. `PluginUpdateTest.kill_loops` kills by pid and does not assert the processes are gone (CLAUDE.md
   teardown rule). The tests start the loop in the foreground. The lease test asserts
   `loop_pids == []`.

## Coverage

- I read the full diff of all six files. At the tip I read `drive-loop.sh` (header, preflight, lock
  block, `run_claude`, plugin_updated, end path) and `scripts/plugin.py` (`script_cmd`, `printed`,
  `exec`). In `lock.sh` I read the lease liveness (`LEASE`, `positive_int`) and the `release` path.
- The delta `8b8b008..8786ffd` was reviewed in full.
- UI inspection: not applicable (`commands.preview` is empty and there is no browser UI).
- REPO.md Review checklist:
  - Every diff: no REPO.md field or state format change, no migration needed, no prompt file touched.
  - Scripts: usage header against parsing and exit codes, `cd`/repo tracing, and no destructive step
    added. LESSONS fail-closed applies by analogy to the check, which is the blocking finding.
  - Bot: docstring only.
  - Engine prompts: not touched.
- No LSP tool was available. I checked callers of `lock_cmd`, `session_settings`, and `plugin_missing`
  by grep.

## Required fixes

- [ ] scripts/drive-loop.sh:161-183 - make the inline resolver's "every name resolves" outcome one an uncaught exception cannot produce (for example: exit 0 with no output when all resolve, print the name when one is missing; `plugin_missing` returns 1 only on rc 0 with empty output, echoes the output on rc 0 with output, and prints `plugin.py` on any non-zero rc), so a `plugin.py` that fails to import stops the preflight and ends a running loop with `plugin-updated`, as the comment at :161-162 states. Add a row to `test_a_script_missing_at_start_stops_the_loop_loudly` (`tests/acceptance/test_drive_loop.py:2087`) where `plugin.py` exists but raises on import. Before the fix the loop exits 1 with "a manager is already running" on stderr. After it, the loop exits 1 with the install-incomplete line naming `plugin.py`, with no lock, no session, and no request. The test fails when `:178`/`:181` go back to the `sys.exit(1)` / `rc == 1` mapping.
  criterion: new: A `plugin.py` that is present but fails to import (for example a syntax error) counts as missing: before the loop starts it stops the loop at the preflight like Acceptance criterion 1's `plugin.py` row (exit 1, a stderr line naming `plugin.py`, no session, no manager lock, no drive request, a log classified `stop`/`notify: yes`); a test fails if the check reads that failure as every script present.

## Verdict
verdict: REQUEST_CHANGES
tip: 8786ffd8c9966bc2a3403873c32f5e9009a946c8
text-only: no
