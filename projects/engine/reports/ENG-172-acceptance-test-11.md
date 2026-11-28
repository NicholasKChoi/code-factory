# ENG-172 acceptance-test 11

Tip: 4df4fd02a5ebdd7b99fe4d07ad015a8e317b3791 (no commit made; no tests added).

## Tests written

None. `tests/acceptance/test_retro_gather.py` (25 tests, added by the implementer) already covers every criterion that can be observed through the script boundary: record after a later commit and the no-manifest refusal, the pin taken before collectors, the table of pinned reads, since-sha ranges and edge cases, checkpoint window forms and overrides (manifest and stdout), the merged-PR union, concurrency, failure isolation, usage and non-git exits, INT/TERM cleanup, the reap ordering, labels and `Retire when:` LESSONS, and the allow rule. Writing more would duplicate them.

## Run

- Harness ran: `python3 -m unittest discover -s tests/acceptance` through `run.sh`, 890 tests, OK (535 s), at 4df4fd0.
- `test_retro_gather.py`: 25 tests OK. `test_allow*.py`: 23 OK. `test_pass_context.py`: 16 OK.
- `test_allow_coverage.py` passes in the full run.
- Task checkout stayed clean (`git status` empty).

## Mutation checks

None run. I added no tests and changed no rows, cases, or assertions. The implementer's records (ENG-172-implementer-7.md and -9.md) cover the existing ones, and review-10 checked them. I did not rerun them.

## Failures

None.

## Not expressible in this harness

- The `agents/retro.md`, `pipelines/retro.md`, `commands/init.md`, `commands/upgrade.md`, and `docs/guide.md` statements (criterion 14). CLAUDE.md bars tests that assert prompt wording, so review reads them.
- The unverified assumptions about real `gh` behavior (pagination, the `--search` flag, concurrent `gh` processes) and the subagent scratchpad write. The fake `gh` hides them.

## Verdict
verdict: PASS
tip: 4df4fd02a5ebdd7b99fe4d07ad015a8e317b3791
