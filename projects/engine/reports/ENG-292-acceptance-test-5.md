# ENG-292 acceptance-test 5

Branch `eng-292-port-agent-cap-guard`, tip `41aa0588fef3be66a8bc33f5fd16ef03c8d4f5b8`. Task checkout reused, clean.

## Tests written

None. The diff's own specs (`tests/acceptance/test_agent_cap_guard.py`, `test_agent_cap_guard_model.py` with `models/agent-cap-guard.json`) cover every ticket criterion through the real boundary: the eight agents with and without the prefix, look-alikes allowed, byte parity against the archived `.sh`, fail-open inputs, usage-before-context order, empty stream env, and a plugin dir holding only `pass-context.py`. Writing more would duplicate them. No commit made.

## Run

- Full suite, `python3 scripts/test-parallel.py -j 8` through `run.sh` in the task checkout: 119/119 modules passed in 271s. That includes `test_drive_loop` (271s), `test_agent_cap_guard_model`, `test_load_budget`, and `test_agent_foreground_guard`.
- `test_agent_cap_guard*.py` alone: 369 tests, OK, no skips.
- `commands.acceptanceSetup` is empty, so there was no setup to run.
- `commands.lint` was not rerun. Review 4 ran it and it passed, and the diff is unchanged since.

## Skipped tests

None in the cap-guard run. The full-suite output was tail-only, so I did not list skips elsewhere. The suite's known `hypothesis` skips are a permitted condition under REPO.md Tooling gaps.

## Mutation checks

None required: I added no tests, rows, or assertions, and I changed no existing ones. No scratch was created. The task checkout's `git status --short` was empty after the runs.

## Failures

None.

## Criteria not expressible

None. Criterion 8 (no `agent-cap-guard.sh` named in prompt or comment text) is a review-checked grep, not a test.

## Verdict
verdict: PASS
tip: 41aa0588fef3be66a8bc33f5fd16ef03c8d4f5b8
