# ENG-205 acceptance-test report 7

## Tests written

None. The diff's own spec, `test_review_only_message_says_data_in_a_source_file_is_runnable` in `tests/acceptance/test_ticket_lint_spec.py`, already covers criterion 1 through the CLI boundary. Criterion 3 (the trigger set is unchanged) is covered by the unmodified `test_review_only_criteria_warn_per_phrasing` and its siblings. No test commit; the branch is unchanged.

## Run

- Command: `python3 -m unittest discover -s tests/acceptance -p 'test_ticket_lint*.py'`. This is the touched component's four lint specs: spec, args, invariants, siblings.
- Result: 48 tests, all OK, on tip 119cd2d0841df708970bd06c724b4c87b3fce7b2. The harness ran. `acceptanceSetup` is empty.
- Lint (`commands.lint`) was not run, because I wrote no files.

## Mutation checks

The checks ran in scratch `mutate-ENG-205`. Python needs no dependency install and `acceptanceSetup` is empty, so I ran no provisioning commands. Both breaks were in `scripts/ticket-lint.py`, in the `review-only` message in `spec_checks`, and each was run against `test_review_only_message_says_data_in_a_source_file_is_runnable`.

- Break 1 replaced "is runnable and needs a test that loads it" with "is data and may be reviewed by reading it that loads it". This is a working wrong statement, the rejected alternative that says a reviewer can read the data. The first assertion failed: `'data held in a source file (a list, a table, a set) is runnable and needs a test' not found`. The scratch file was reset (`git checkout`, then `git diff --exit-code` clean).
- Break 2 replaced "Scope fix the set's size and boundary cases" with "Scope list the set's entries". The second assertion failed: `"Scope fix the set's size and boundary cases" not found`. The scratch file was reset and the diff was clean.
- Each of the test's two assertions has a break that failed it on its own check.
- The test fails at the base. The base message has neither phrase, so both `assertIn` calls fail there.

`tree-record.sh` on the task checkout before and after: the status listing was empty both times and the hash was `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The two match. The scratch was removed with `checkout.sh remove`.

## Criteria not expressible in this harness

Criterion 2, the prose sites (`agents/ticket.md`, `agents/spec-gate.md`, and the docstring paragraph). CLAUDE.md forbids tests that assert wording in agent files, so review checks these sites. The docstring and the printed message carry the same statement, but I wrote no test for that.

## Failures

None.

## Verdict

verdict: PASS
tip: 119cd2d0841df708970bd06c724b4c87b3fce7b2
