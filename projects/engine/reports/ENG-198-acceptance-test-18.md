# ENG-198 acceptance-test 18

Tip: 3c635bbd5a9752b6904a40c99ceb7839f1327344 (eng-198-standalone-behind-conflict-resolve), not rebased onto the current main.

## Tests written

None. The diff touches only `README.md`, `agents/docs.md`, `agents/implementer.md`, `agents/rebase.md`, `commands/manage.md`, and `docs/guide.md`. It changes no script, so no boundary exists to drive. Every acceptance criterion is prompt prose. CLAUDE.md forbids tests that assert wording in a command, agent, or pipeline file. The ticket's acceptance criteria are review-checked text. Nothing was committed, and the working tree is clean.

## Run

I ran `python3 -m unittest discover -s tests/acceptance -p test_rebase.py -v` through `run.sh` in the task checkout. `commands.acceptanceSetup` is empty. The harness ran: 24 tests, all OK, 0 skipped. This is the existing `test_rebase.py`, which the ticket says must keep passing. It covers the fork-form conflict case.

## Mutation checks

None, because I added no tests. The task checkout was not touched and no scratch was created.

## Criteria not expressible in this harness

All the scenario criteria (A, B, B for a Docs row, E, F, F dedupe, C, D, the rule statements, the docs and README criteria) are prose behavior of the manager and agents. They are left to review.

## Verdict
verdict: PASS
tip: 3c635bbd5a9752b6904a40c99ceb7839f1327344
