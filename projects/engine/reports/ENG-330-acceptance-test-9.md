# ENG-330 acceptance-test 9

Tip reviewed: d66c60ecd57ab20dc42676e54c80f0e02228160f (task checkout clean, no commit made).

## Tests written

None. The diff already adds `tests/acceptance/test_trust.py`, `ghstub.py` extensions, and cases in
`test_discovery.py`, `test_brief.py`, `test_start_pass.py`, `test_run_pass.py`, `test_ghapi.py`. I read them
against the acceptance criteria and found no uncovered criterion observable through the boundary:

- C1 rows, fail-closed, cache, deadline: `TrustedTest` (one row per association; permission-call log asserted).
- `open_trusted_issues` order, count, and a failing listing: `OpenTrustedIssuesTest`.
- `trust.py issue` exits 0/1/2/3 and `check`: `CommandTest`.
- `discovery.py uncovered`/`due`, `brief.py`, `start-pass.py`, the `run-pass.py` `item` prompt, `ghapi.pages`:
  their respective test files.
- Not written, so no test of mine needed breaking: the prompt-file agreement criterion (discovery.md, plan.md)
  is a review read, and CLAUDE.md forbids tests on prompt wording.

## Run (harness ran; `commands.acceptanceSetup` is empty)

Run through `run-command.py` in the task checkout, one file per command:

| file | tests | result |
|------|-------|--------|
| test_trust.py | 12 | OK |
| test_ghapi.py | 21 | OK |
| test_discovery.py | 30 | OK |
| test_discovery_model.py | 279 | OK |
| test_brief.py | 11 | OK |
| test_start_pass.py | 16 | OK |
| test_run_pass.py | 219 | OK |
| test_allow.py | 33 | OK |
| test_allow_coverage.py | 20 | OK |
| test_load_budget.py | 9 | OK |

The whole suite was not run (only the files of touched components).

## Skipped tests

None reported in any run (no `skipped=` in any summary).

## Mutation checks

No test, row, claimed case, or assertion was added or changed by me, so there is nothing to break and no
`mutate-ENG-330` scratch was created. The task checkout was not edited (`git status` clean before and after).
The implementer's own mutation record is the review's concern (rework 1).

## Failures

None.

## Criteria not expressible in this harness

- The cross-file agreement of `agents/discovery.md`, `commands/plan.md`, and `run-pass.py` (review reads it).

## Verdict

verdict: PASS
tip: d66c60ecd57ab20dc42676e54c80f0e02228160f
