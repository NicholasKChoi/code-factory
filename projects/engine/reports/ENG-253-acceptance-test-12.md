# ENG-253 acceptance-test report

Branch `eng-253-backlog-py-match-tag-tally`, task checkout reused. Tip before: 170ade8d. Tip after: 682f98be393e85d0bcb4c88a4a92e52ab7dfb754.

## Coverage decision

`tests/acceptance/test_backlog.py` (added by the diff) already covers the criteria for `match`, `tag`, `tally`, the missing BACKLOG.md and TASK-GRAPH cases, and the board cases. I did not duplicate or rewrite it. The existing `test_next.py` rows (`test_tag_off_the_first_line_or_bullet_is_not_an_item`, the tag rows) pin the `next.py` half of the criterion that both scripts read tags through the shared function. The `run-pass.py` half had no pin on the leftmost-tag or first-line rule, so I added that.

## Tests written (tests/acceptance/test_run_pass.py, PrescanTest)

- `test_backlog_milestone_tag_later_in_the_first_line_passes`: bullets `- later idea (milestone)` and `- (milestone) tidy (docs)` do not refuse the pass. `run-pass.py` reads the tag through `backlog.tag` and takes the leftmost tag in the first line.
- `test_backlog_milestone_tag_off_the_first_line_or_right_of_another_tag_refuses`, two rows:
  - A bullet whose `(milestone)` is only on a continuation line is refused with the `backlog` reason.
  - `- (docs) tidy (milestone)` is refused, because the leftmost tag wins.

## Results

Run through `run.sh`, with `commands.acceptanceSetup` empty, so there was no setup to run first.

- `test_backlog.py`: 19 tests, OK.
- `test_run_pass.py`: 114 tests, OK. This includes my 2 new tests.
- `test_next.py`: 58 tests, OK.
- `test_allow_coverage.py`: 19 tests, OK.
- `test_load_budget.py`: 4 tests, OK.
- Lint: `bash -n`, `py_compile` and `migration-check.sh` pass. `shellcheck` was not installed (`commands.lint` skips it with a note).
- Harness ran: yes. Commit: 682f98be.

## Skipped tests

None observed in the runs above (unittest printed `OK` with no skip count on any of them).

## Mutation checks

All breaks ran in scratch `mutate-ENG-253` (`checkout.sh scratch`). It needed no provisioning, since the scripts are stdlib only and no dependency install is set. Each break was followed by `git checkout -- scripts` and `git diff --exit-code`, which was clean (printed `reset`). The test file was copied into the scratch and committed there.

| Break | Item | Failure |
|---|---|---|
| A. `scripts/backlog.py:91-92` `tag()` returns the rightmost tag | refuse row "another tag left of milestone" | `'backlog' not found in 'handoff: 1 items'`, so the bullet was not refused |
| B. `scripts/backlog.py:91` `tag()` matches only at the start of the line, not anywhere in the first line | pass test, "later in the first line" | `'pick: run (driver)' not found in ''` |
| C. `scripts/run-pass.py:~655` reads the whole bullet (split on `\n- `), and `scripts/backlog.py:90` `first = line`, so `tag()` searches the whole bullet | refuse row "continuation line only" | `'backlog' not found in 'handoff: 1 items'`, so the continuation tag counted |

Break C's second row also failed, but only as a consequence of the first row (the pass left a handoff file). Its own check is break A.

Two choices are stated: "leftmost tag" and "first line only". The alternatives substituted were the rightmost tag (A) and the whole-bullet read (C). Both are working implementations.

`tree-record.sh` on the task checkout before the scratch and after removing it gave identical output: ` M tests/acceptance/test_run_pass.py`, hash `f5f5144097d29cf645378019075385a640e45dba`.

The scratch was removed with `checkout.sh remove`.

## Failures

None.

## Criteria not expressible in this harness

- The two review-checked prompt-text criteria (manage.md and the pipelines pointing at the script, discovery.md step 2 for both callers). The no-wording-test rule forbids a test, so these are left to review.
- The permission classifier's handling of the quoted finding (the ticket's unverified assumption). Tests run the script as a subprocess.

## Verdict
verdict: PASS
tip: 682f98be393e85d0bcb4c88a4a92e52ab7dfb754
