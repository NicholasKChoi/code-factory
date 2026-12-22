# ENG-306 acceptance-test 9

Tip: 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9 (no commit made by me).

## Tests written

None. The diff already adds `tests/acceptance/models/retro-gather.json`, `test_retro_gather_model.py`, and edits `test_retro_gather.py`. Together they cover every criterion observable through the CLI:
window start forms and rejections, pin reads, SIGTERM/reap, open stdin pipe, cwd independence, `pr-comments.py` resolver, `record`/`due`/`trigger`/`handoff`, usage text naming `.py`, and `AllowRuleTest`. I added nothing to avoid duplicating them.

## Run

In the task checkout:
- `python3 -m unittest discover -s tests/acceptance -p 'test_retro_gather*.py'`: 229 tests, OK (about 42 s). Two ResourceWarnings about unclosed files appear in test cleanup; they do not fail anything.
- `test_allow_coverage.py`: 20 tests, OK.
- `test_load_budget.py`: 8 tests, OK.
- `scripts/retro-gather.py bogus` prints the `retro-gather.py:` prefixed usage.
- `grep retro-gather.sh` over `agents commands pipelines references templates tests scripts` finds only the model's `origin.path`, which is correct. `origin.commit` f04bd5d equals the merge-base with origin/main.

The harness ran. I did not run the full acceptance suite.

## Skipped tests

None skipped in the runs above.

## Mutation checks

None required, since I added no tests, rows, or assertions. I did not create a `mutate-` scratch. The task checkout was only read and tested, and git status was clean.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9
