# ENG-207 acceptance-test 9

Branch eng-207-taken-leftover-pid-reuse, base tip 6aa682f5, new tip 437f4679b89afe31ee98da488b73bdb888a93726.

## Tests written (tests/acceptance/test_take_request.py, TakeRequestCase)

- test_a_bot_killed_mid_take_leaves_a_taken_file_named_with_its_pid_and_identity: criterion 3, a take by a bot that can read its identity is named `<request>.<pid>.<hex identity>.taken`.
- test_a_malformed_identity_part_is_skipped_while_another_projects_well_formed_one_is_recovered: criterion 4, rows `ab.cd` and empty identity are left in place and logged while another project's well-formed leftover of a dead pid starts one drive and is removed.

Already covered by the implementer's spec tests, not duplicated: criteria 1, 5 (a, b share that setup: reused pid, own identity left alone), 6 (real lookup on /proc and ps, odd comm name, time zone), 7 (live sleep with other vs own identity). Criterion 2 pid-only-while-running is covered by the existing running-process test; criterion 8 by the existing cases.

## Results

- `python3 -m unittest discover -s tests/acceptance -p test_take_request.py`: 16 tests, all OK, 0 skipped (run through run.sh; harness ran).
- Full `commands.acceptance` run exceeded the 580 s timeout (exit 124), so it did not complete. Not a failure of any test seen; only test_take_request.py was run to completion.
- Lint (bash -n, py_compile) ok; shellcheck step not rerun, no scripts changed.

## Mutation checks (scratch mutate-ENG-207, provisioned by copying the test file and committing; no dependency install needed)

- bot/run.py take_request, name built with `''` in place of `'.' + own`: named_with_its_pid test failed, regex did not match `...request.86138.taken`. Reset ok.
- bot/run.py leftovers shape check `dot and not IDENTITY.fullmatch(identity)` replaced by `dot and "." in identity` (accepts empty identity): malformed test failed (extra start of the malformed project). Reset ok. A first attempt, `dot and not identity`, made a syntax error from a bad edit; it was redone as follows.
- Same line replaced by `dot and not identity` (accepts `ab.cd`): malformed test failed, extra start. Reset ok.
- Same line replaced by `dot` (the base behavior, every identity name skipped): malformed test failed, the well-formed project's start list was empty. Reset ok.
- Skip branch with `os.remove(...)` added: malformed test failed on the files(bad) assertion. Reset ok.
- Skip log changed from warning to debug: malformed test failed on assertIn("skipping"). Reset ok.
- Choice "identity read from the parsed name part, not any substring" is the `"." in identity` / `dot` rejected alternatives above.
- tree-record.sh of the task checkout before and after: `M tests/acceptance/test_take_request.py`, hash 254626f2dc42460fb4b2dee2832487b5f75aa33f, identical.
- The implementer-added tests were mutation-checked in reports 5 and 7 (review 8 confirmed); not rerun.

## Skipped tests

None.

## Failures

None.

## Not expressible in this harness

The ps source on macOS/BSD (ticket's unverified assumption). Unreadable identity for a running pid (criterion 2) cannot be forced with the real lookup; the unit tests in bot/tests/test_discord.py cover it with a fake.

## Verdict

verdict: PASS
tip: 437f4679b89afe31ee98da488b73bdb888a93726
