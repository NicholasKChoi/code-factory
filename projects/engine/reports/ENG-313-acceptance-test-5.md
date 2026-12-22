# ENG-313 acceptance-test report

Tip: cc924c4343a8f601aac890c49c7d2aa41dbaf395 (branch eng-313-merge-trailer-cr). No tests added: the
implementer's model rows already cover every criterion through the real boundary.

## Tests written

None. Existing diff rows cover the ticket:
- `usage-trailer-cr` (tests/acceptance/models/merge.json): `merge.py run` with a trailer holding `\r` exits 2, prints the trailer usage error and usage text, writes no stdout, and the model state (gh calls logged by the stub, project files) is unchanged. This pins no gh call and no `declined` line.
- `usage-detail-cr`: `merge.py decline` with a detail holding `\r` exits 2 with the detail usage error, with state (files) unchanged, so no file is written.
- The `\n` rows (`usage-trailer-newline`, `usage-detail-newline`) are unchanged and pass.

## Run

The harness ran. `python3 -m unittest discover -s tests/acceptance -p 'test_merge*.py'` ran 212 tests: OK, 0 failures. Commit SHA: none (no tests committed); tip cc924c4343a8f601aac890c49c7d2aa41dbaf395.

## Skipped tests

None.

## Mutation checks

All run in scratch `mutate-ENG-313`, one `run.sh` command per break (`commands.acceptanceSetup` is empty). No dependency install was needed (stdlib only).
- scripts/merge.py `check_run` (`\r` check on trailer dropped, the base's `\n`-only alternative): `test_py_usage_trailer_cr` failed (state='idle'), the only failure. Reset with `git checkout`, `git diff --exit-code` clean.
- scripts/merge.py `check_decline` (`\r` check on detail dropped, the base alternative): `test_py_usage_detail_cr` failed, the only failure. Reset the same way.
- `tree-record.py` on the task checkout before and after: status listing empty both times, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times, identical.
- Scratch removed with `checkout.sh remove`.

Note: the `sh` impl's `\r` rows are deleted from the model class (the historical merge.sh accepts `\r`), so those rows cover the py impl only. This is a stated, justified exclusion.

## Lint

I ran `py_compile` on the changed files only; I did not run the full `commands.lint`. I wrote no files.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: cc924c4343a8f601aac890c49c7d2aa41dbaf395
