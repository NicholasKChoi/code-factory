# ENG-311 acceptance-test 9

Tip e69e4a6b09775aff62b39d105bdc72ec47407aec (unchanged; I committed nothing).

## Tests written

None. The diff already adds `tests/acceptance/test_code_repo.py` (7 tests), which covers every criterion through the real boundary, so I added no duplicates:
- outside-repo and nonexistent path: empty stdout, `fatal:` on stderr, non-zero exit
- header `Exit <n>:` equals the failing run's exit code
- config wins over the common-dir parent
- main checkout, linked worktree and subdirectory print the main checkout
- `locate.sh`, `allow.sh`, `link.code_repo` and `reconcile.fetch_tip` fail for a path outside a repo

## Run (harness ran, in the task checkout via run.sh)

- `test_code_repo.py`: 7 tests, OK
- `test_drive_end*.py`: 68 tests, OK
- `test_take_request.py`: 16 tests, OK
- `test_checkout.py`: 169 tests, OK
- `test_plugin_callers.py`: 3 tests, OK

`commands.acceptanceSetup` is empty. No failures.

## Skipped tests

None reported by any run.

## Mutation checks

No test, row, or assertion was added by me, so there is nothing for me to break. The implementer's own mutation record covers `test_code_repo.py` (see reports/ENG-311-implementer-7.md). No scratch checkout was created, and the task checkout is untouched (`git status` clean).

## Criteria not expressible in this harness

The `hooks/register.ts` caller has no test harness in the repo, and the ticket excludes it.

## Verdict
verdict: PASS
tip: e69e4a6b09775aff62b39d105bdc72ec47407aec
