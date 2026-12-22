# ENG-280 acceptance-test report

Branch eng-280-port-merge, passed tip 424c6c1, tests committed at 5ac6142ea3698d041abcc6809cbc724bd422bb0c.

## Tests written

The implementer's `test_merge.py`, `test_merge_model.py`, and `test_automerge.py` already cover the argument errors, run order, argv, clean, head-moved, decline, and message criteria. I added only the uncovered hand-off criterion, in `tests/acceptance/test_merge_handoff.py`:

- `test_qualify_returns_automerge_output_for_each_of_its_exits`: `merge.py qualify` equals `automerge.py qualify` in exit, stdout, and stderr for exits 0, 3, and 4.
- `test_open_lists_an_open_decline_as_automerge_does`: `open` parity with `automerge.py open`, exit 0, with a non-empty line.
- `test_refresh_returns_the_skip_line_and_the_failed_exit_as_refresh_does`: `refresh` parity with `refresh.py` for the skip (exit 0, non-empty stderr) and failed (exit 1) cases.

## Results

Harness ran, with `commands.acceptanceSetup` empty. `test_merge`, `test_merge_model`, and `test_automerge` ran 157 tests, all OK. `test_merge_handoff` ran 3 tests, all OK. `py_compile` and `test_load_budget` pass. Skipped tests: none.

## Mutation checks

All breaks ran in the `mutate-ENG-280` scratch. The scratch is removed. No provisioning was needed (stdlib only). `tree-record.py` on the task checkout before and after: listing `?? tests/acceptance/test_merge_handoff.py`, hash b08bd0a69008ed1649ed7b2d3d8a58cc5d111ee3 both times, so they match. Each break was reset with `git checkout` and `git diff --exit-code` returned 0.

- `scripts/merge.py` `hand_off`, subprocess with stderr sent to DEVNULL (the realistic alternative: stdout and exit kept, stderr dropped). It failed the refresh test at its skip-case parity assertion (`test_merge_handoff.py:28`). A first attempt that left stderr inherited passed, so it was not a real break and I replaced it.
- `hand_off`, the child's exit replaced by 0. It failed the qualify test, `[declined]` (0 != 3) and `[nothing qualifies]` (0 != 4) at `test_merge_handoff.py:27`. It also failed the refresh test (0 != 1).
- `hand_off`, `open` called with a wrong project dir. It failed the open test at `test_merge_handoff.py:28`, which compared stdout against the child's.
- The `qualified` row (exit 0) is pinned by the `startswith("qualified #12 ")` assertion, and the exit-0 parity row is covered by the first two breaks.

## Criteria not expressible

None.

## Verdict

verdict: PASS
tip: 5ac6142ea3698d041abcc6809cbc724bd422bb0c
