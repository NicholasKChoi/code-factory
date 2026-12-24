# ENG-319 acceptance-test report

## Tests written

None. The diff already adds `ServePortTest` in `tests/acceptance/test_serve.py`. It covers every criterion observable through the CLI:

- `test_bad_port_exits_2_naming_it_for_every_subcommand`: start, stop, and status each exit 2 and name the value on stderr, for path, empty, non-numeric, signed, padded, zero, over-range, leading-zero, and non-ASCII-digit ports.
- `test_traversal_port_touches_nothing_outside_the_state_dir`: a live process group's pid file planted at the `../x` path survives `stop` and `status`, and `start` creates no `.pid` or `.log` outside the state dir.
- `test_range_ends_are_accepted_and_just_past_them_are_not`: ports 1 and 65535 report `stopped`; 0 and 65536 exit 2.
- `test_start_argument_count_is_checked_before_the_port`: a wrong argument count keeps the usage message.

Nothing is left uncovered. The `references/common.md` criterion is a docs check that review made. The lint and load-budget criteria are not a harness surface.

## Run

Command: `python3 -m unittest discover -v -s tests/acceptance -p test_serve.py`, through `run-command.py` in the task checkout. `commands.acceptanceSetup` is empty.

Result: 14 tests, all OK, at tip f2228576ba6f545107475aa3a1193cbb4cc10a63. These are the 4 new tests plus the 10 existing serve tests. The harness ran.

Skipped tests: none.

Commit SHA: none. I added no tests and committed nothing.

## Mutation checks

None run. I added no tests, rows, or assertions, so no unit of mine needs a break. The implementer recorded breaks for the existing spec tests, and review verified the record with `mutation-items.py check`.

`tree-record.py` of the task checkout, taken once: the status listing was empty and the hash was `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. I made no edits there.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: f2228576ba6f545107475aa3a1193cbb4cc10a63
