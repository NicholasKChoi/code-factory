# ENG-227 acceptance-test 11

Branch `eng-227-footer-waiting`, tip `3a6a0654b72e4e2b3cab8a22392fb5f576ad6930`, base `main`.

## Tests written

None. The diff already adds `FooterTest` in `tests/acceptance/test_drive_end.py` (13 cases). It covers every
criterion that is observable through the `drive-end.py footer` boundary:

- empty output, with and without `--disconnected`
- stop, cap, and interrupted logs
- yield, wait, drained, nochange, none, pause, and running logs
- the newest log deciding
- a live lock hiding the part, and a failing `lock.sh` call leaving out only its own project
- the open count excluding queued and answered items, summed across projects
- part order, the ` · ` joiner, and the `disconnected` prefix
- an unreadable board or log, a missing `projects/` directory, and boards unchanged
- usage errors, with `footer` no longer an unknown subcommand

I added no test of my own, so the mutation duty has no item of mine to cover. Review 10 checked the implementer's
mutation record row by row against `mutation-items.sh`.

## Run

`bash run.sh <task checkout> "python3 -m unittest discover -s tests/acceptance -p 'test_drive_end.py' -v"`
(`commands.acceptanceSetup` is empty). The harness ran: 41 tests, all OK, at tip 3a6a065. That includes the
pre-existing `UsageAndApiTest`, whose `footer` row the ticket edits. No test failed.

## Skipped tests

None.

## Mutation checks

None run. I added no test, so there was no item to break. No scratch checkout was created, and the task
checkout was not edited. Its `git status --short` is empty before and after. I did not run `tree-record.sh`.

## Commit

No commit. No test files were changed, and the tip is unchanged.

## Criteria not expressible in this harness

The `hooks/register.ts` wiring is the ticket's hook criterion. It covers when the hook calls `footer`, the
`--disconnected` flag, `timeoutMs: 5000`, the fallback to the resting label, and the lock label. The repo has no
TypeScript test harness, and the ticket assigns that check to review. The `docs/guide.md` paragraph is likewise
review-read.

## Verdict
verdict: PASS
tip: 3a6a0654b72e4e2b3cab8a22392fb5f576ad6930
