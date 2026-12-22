# ENG-291 acceptance-test report

Tip under test: b623b680fdb73981e3641f8f310e2ea4364d218c (task checkout, no commits added by me).

## Tests written

None. The diff already adds `tests/acceptance/test_pass_context_model.py` plus `models/pass-context.json`, and edits `test_pass_context.py` and `test_drive_loop.py`. Together they cover every criterion observable through the script's boundary:
- off rows, including the stream not being read
- the `<` comparison at the cap
- last top-level event only
- boolean and absent usage
- unwritable marker
- unreadable stream
- usage errors, including trailing-newline and non-ASCII caps
- prompt call lines
- the allow rule
- sh/py equivalence through the model

I found no uncovered criterion, so I wrote nothing.

## Run

Harness ran for real, through `run.sh`; `commands.acceptanceSetup` is empty.
- `test_pass_context*.py` (pass_context, pass_context_model): 77 tests, OK.
- `test_agent_cap_guard.py`: 11 tests, OK. The guard denies and writes the marker when over, and allows when under, with the `.sh` deleted.
- `test_allow_coverage.py`: 20 tests, OK.
- `test_load_budget.py`: 8 tests, OK.
- `test_drive_loop.py`: 82 tests, 5 failures, all subtests of `PassDriverTest.test_driver_env_and_claude_args`. The cases are:
  - enabled foreign plugin is disabled
  - no enabled foreign plugin
  - no code-factory install
  - plugin list fails
  - plugin list prints non-JSON

  The assertion is about the claude `--settings` args built from the host's installed plugins. The same 5 subtests fail on a scratch checkout of `origin/main` (c4a1099), so the change did not cause them. They sit outside this ticket (the pass-driver plugin-list handling). The cap test that runs the real check passes.
- Grep for `pass-context.sh` under commands, agents, pipelines, references, scripts, tests, README, docs and templates (migrations excluded): only the model's `origin.path` and the deleted-file assertion remain, both intended.

## Skipped tests

None observed in the pass-context, cap-guard, allow-coverage, and load-budget runs.

## Mutation checks

None required: I added no tests, and changed no rows, cases or assertions. No `mutate-<id>` scratch was created. A scratch checkout of `origin/main` (`base-eng291`) was used only to run the baseline for the drive-loop failures, then removed.

## Criteria not expressible

None.

## Verdict note

The drive-loop failures are pre-existing, environment-dependent, and identical at base. They are out-of-scope findings for the manager: `test_drive_loop.PassDriverTest.test_driver_env_and_claude_args` fails on `origin/main` in this environment.

## Verdict
verdict: PASS
tip: b623b680fdb73981e3641f8f310e2ea4364d218c
