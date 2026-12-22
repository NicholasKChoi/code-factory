# ENG-266 acceptance-test (report 13)

Branch `eng-266-drive-loop-plugin-updated`, tested at `4b44447f9f98656976c180d20a32102bb7d8b110`, now at `1d3b08078e6ae6eae695f668380f8c875ef37bd1` (one test commit on top).

## Coverage of the existing spec

The diff already adds `PluginUpdateTest` (10 tests) and rows in `test_drive_end.py`. I read them against the criteria and wrote nothing for what they cover: preflight stop, mid-run and debounce removal, lock and guard in either form, lease wait, per-call lock resolution, restart resolution and its failure branch, relative-path start, per-session hooks, broken `plugin.py`, and the classification of `plugin-updated`.

## Tests written

All are in `tests/acceptance/test_drive_loop.py`, class `PluginUpdateRequestTest`. It reuses `PluginUpdateTest`'s scratch setup and the `DriveLoopTest.start` harness. Criterion 4 was covered only for yield stops, so these pin it for the `plugin-updated` end.

- `test_a_lean_loop_leaves_a_lean_request`: a plugin-updated end leaves `lean=yes` only for a `--lean` loop (two rows: no flags, `--lean`).
- `test_a_full_request_is_not_downgraded`: a `--lean` loop that ends with `plugin-updated` leaves an existing full request (`source=Discord`) unchanged.
- `test_a_failed_request_write_exits_1_naming_the_path`: when the request write fails, the loop exits 1 and the stderr line names the request path. No request exists afterwards.

## Results

- New tests: 3/3 pass.
- Before my commit, `test_drive_loop.py` ran 79 tests OK and `test_drive_end.py` ran 45 tests OK. The harness ran: `run.sh` with no `acceptanceSetup` (empty in REPO.md).
- `commands.lint` passed (bash -n, py_compile, shellcheck, allow coverage 19 OK, load budget 8 OK, migration-check).
- Commit: `1d3b08078e6ae6eae695f668380f8c875ef37bd1`, test file only.

## Skipped tests

None in the runs above.

## Mutation checks

These ran in the `mutate-ENG-266a` scratch of the task branch (my commit included). The scratch needed no provisioning because the tests use only the stdlib. Each break was reset with `git checkout -- scripts/drive-loop.sh`, then `git diff --exit-code`. The scratch was removed afterwards.

| Item | Break (`scripts/drive-loop.sh`, `leave_request`) | Failing assertion |
|------|------|------|
| lean row `--lean` | :255 printf drops the `lean=yes` field | request regex expects `lean=yes\n`, found no lean line |
| lean row no flags | :255 always writes `lean=yes` (the realistic wrong alternative) | regex expects no `lean=yes`, found it |
| full request not downgraded | :260 `ln "$tmp" "$request"` replaced by `mv -f "$tmp" "$request"` (a lean request overwrites) | request content `source=drive-loop lean=yes` is not the full request |
| failed write exits 1 naming the path | :264 `return 1` changed to `return 0` | exit code 0, expected 1 |

`tree-record.sh` of the task checkout, taken after my commit and before the scratch: clean listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. After the scratch was removed: identical.

I mutation-checked only the tests I added. The implementer's reports 5, 9 and 11 hold the checks for the existing rows.

## Criteria not expressible

None. The "failing PreToolUse hook is non-blocking" assumption is declared unverifiable in the ticket.

## Verdict

verdict: PASS
tip: 1d3b08078e6ae6eae695f668380f8c875ef37bd1
