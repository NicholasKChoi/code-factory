# ENG-295 acceptance-test report 9

Tip checked: 9ba6cfa6df642b3463fbd98a2b0bc5980d1325aa (branch eng-295-port-init-state, task checkout clean).

## Tests written

None. The diff already adds `tests/acceptance/test_init_state_model.py` (with `models/init-state.json`) and edits
`tests/acceptance/test_init_state.py`. Together they cover every criterion observable through the CLI boundary:
- origin, local-branch, and new-clone order and first stdout lines;
- `.gitignore` bytes and exclude-once idempotence, from a linked worktree and with a state dir outside the repo;
- `exists:` config rewrite and the `worktree:` case with its exclude entry;
- no-argument exit 1, no-repo exit 128, and a failed clone passing git's exit status;
- the non-UTF-8 exclude file;
- `.sh` gone, `.py` present with a shebang, and no `init-state.sh` in its text.

Adding tests would duplicate them.

## Run

One `run.sh` command in the task checkout (`commands.acceptanceSetup` is empty):
- `python3 -m unittest discover -s tests/acceptance -p 'test_init_state*.py' -v`: 57 tests, OK. These are the
  model's sh and py impls, `ModelOriginTest`, and `InitStateTest`.
- `python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py`: 20 tests, OK.

The harness ran. Both runs reported no skipped tests.

## Mutation checks

No test, row, or assertion was added or changed by me, so there is nothing to break. No scratch was created and
the task checkout was not edited. Review 8 verified the implementer's mutation record.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 9ba6cfa6df642b3463fbd98a2b0bc5980d1325aa
