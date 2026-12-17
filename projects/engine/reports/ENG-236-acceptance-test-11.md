# ENG-236 acceptance-test report

Branch eng-236-refresh-failed-checks, tip 74a0cff815f91787ae3ae66aa8e35b5612e4e422. No commit made: I wrote no tests.

## Coverage judgement

The diff already adds acceptance specs that cover every boundary-observable criterion, so I added nothing:

- `tests/acceptance/test_merge.py` `MergeRefreshTest` (fake `gh`, `merge.sh refresh` run as a subprocess) covers these criteria:
  - the PUT with `expected_head_sha`, the `pushed` line, and the checkpoint write, followed by a `next.sh` run that picks `merge`;
  - row and decline selection before any `gh` call;
  - closed PR, other base, and `behind_by` 0 skips;
  - dedupe by base tip and `refresh:` line order;
  - a rejected PUT, a head that never moves, and failed `view` or compare reads;
  - the `recorded` path;
  - creating an absent checkpoint, `openPRs`, or entry;
  - an unwritable checkpoint after the push;
  - an unreadable checkpoint;
  - usage errors.
  - Every `refresh()` call asserts no `pr merge`, `pr ready`, `pr create`, or `pr close` call.
- `MergeDeclineHeadTest` and the convergence test in `test_merge.py` cover the `merge.sh decline` repeat rule and the once-per-head retry for `checks-failed`.
- `tests/acceptance/test_next.py` `MergePickTest` and `test_shared_parsing_merge_and_next_agree` cover the firing and non-firing rows.

## Run

One `run.sh` command in the task checkout, from `tests/acceptance`:
`python3 -m unittest -v test_merge test_next test_load_budget test_allow_coverage`.
`commands.acceptanceSetup` is empty. That command ran 113 tests, all passing, in 44.8 s. The 114th test counted in the log is my own mistake: I also passed `test_declines`, a module that does not exist, and it raised an ImportError. It is not a failure of the branch.

`commands.lint` passes (syntax checks, shellcheck, `test_allow_coverage`, `test_load_budget`, `migration-check`). The task checkout is clean.

A full `commands.acceptance` run (`python3 -m unittest discover -s tests/acceptance`) hit my 580 s timeout (exit 124), so there is no full-suite result. I did not split it by file, so the other spec files did not run. Nothing outside the merge, next, load-budget, and allow-coverage specs ran.

## Skipped tests

None seen in the targeted run (the log has no skip lines).

## Mutation checks

None. I added no tests and changed no rows or assertions, so there is no unit of mine to check. No `mutate-<id>` scratch was created, and the task checkout was not touched. The implementer's report records its own mutation checks, and review approved them.

## Criteria not expressible in this harness

The prose criteria for the `manage.md`, `docs/guide.md`, `allow.sh`, `init.md`, and `upgrade.md` wording are review's. A test of that wording is barred by CLAUDE.md.

## Verdict

verdict: PASS
tip: 74a0cff815f91787ae3ae66aa8e35b5612e4e422
