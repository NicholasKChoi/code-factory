# ENG-072 acceptance-test 1

Verdict: PASS. Tip 35d1a7f18912c66a04e6e6f22654d4f79760dc5e, checkout reused. No commit made (no test files added).

## Harness run
`python3 -m unittest discover -s tests/acceptance` in the task checkout: Ran 337 tests, OK (168 s). Includes the branch's new `test_manage_next_calls.py` and the extended `test_next.py`.

## End-to-end exercise against scripts/next.sh (scratch project dir, scratch script, not committed)
Driven as subprocesses; every check passed:
- No reports: pick continue; `gaps` prints nothing, exit 0.
- `report ENG-9 ticket` prints `...ENG-9-ticket-1.md`, creates no file; ticket-only row: pick `run`, forced yes, `gaps` empty.
- Gate at n=2: pick continue; `gaps` prints that gate path.
- Regression: two re-specs (ticket-3, ticket-4) each taken from `report`, then gate (spec-gate-5, above both): pick continue, `gaps` prints the new gate; a further re-spec (ticket-6) gives pick run forced naming ENG-9. At each step exactly one of "pick names row" / "gaps prints path" held (re-spec 1 -> run, gaps empty).
- Count form `report ENG-9 research 3`: three consecutive distinct paths (7, 8, 9), no file created.
- Numeric ordering (`-review-10` makes the next n 11); `ENG-90-...`, `ENG-9-2-spec-gate-60.md`, and `ENG-9-rca.md` ignored.
- Exit 2 with empty stdout and stderr message: unknown subcommand, `report` with 0/1 args, empty id, empty agent, count 0, -1, abc, extra arg past count, `gaps` with no/empty/extra args, empty-string subcommand. Missing `<PROJECT_DIR>` exits 1; non-directory exits 2.

## Tests written
None. The branch's own tests already cover the criteria and passed; my exercise found no uncovered behavior.

## Mutation checks
Not performed: I wrote no committed tests, and an attempted edit of `scripts/next.sh` (per-kind counting in `report`) was denied by the permission classifier, so I did not mutate production code. The implementer's reports record the mutation checks for the branch tests; I did not re-verify them.

## Failures
None.

## Criteria not expressible
The manage.md prose criteria are covered only by the text-presence test `test_manage_next_calls.py`; no behavioral harness exists for the manager prompt.
