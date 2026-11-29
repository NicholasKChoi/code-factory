# ENG-178 acceptance-test 15

Branch eng-178-drive-resume-after-interactive, tip f0b868748277c25202642c313cac1d9ff5e579c2, base main.

## Tests written

None. The diff already adds `DeferredDriveTest` in `tests/acceptance/test_drive_loop.py` (7 cases) and five cases in `RequestLoopTest` in `bot/tests/test_discord.py`. Between them they cover every criterion observable through the loop and bot boundaries:

- held interactive and `drive` holders
- both yield stops, with the release-ordering observation and the yield-window sweep
- no request on a normal end
- atomic replace on a second deferral
- lean carry, with the lean create never downgrading a full request
- the failed-write stderr line
- bot hold and resume, a failed lock read, and the full request landing during the take
- the two halves joined at the request path

Writing more would duplicate them. No commit was made and the tip is unchanged.

## Runs

- `python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py`: 61 tests, OK.
- `test_control.py`: 38 tests, OK.
- `test_lock.py`: 36 tests, OK.
- `bot/tests/test_discord.py`: all 41 cases skip here because `discord.py` is not installed, and pip and venv are unavailable in this environment, so it could not be provisioned.
  - I ran `RequestLoopTest` alone (14 tests) with `PYTHONPATH` pointing at a throwaway stub `discord` package outside the repo (`/tmp/acc-eng178/stub`). `RequestLoopTest` never calls discord. Result: 14 tests, OK.
  - Treat that as a partial run. CI, which installs `discord.py`, runs the real thing.

## Mutation checks

None. I added no test, table row, claimed case or assertion, so nothing falls in the checked unit. No `mutate-<id>` scratch was created and no `tree-record.sh` record was taken. The task checkout is clean (`git status --short` is empty).

## Failures

None.

## Criteria not expressible in this harness

- A single test that joins the real loop and the real bot sweep. The tickets's two-halves design covers this.
- The `docs/guide.md` and header wording criterion is a review read.

## Verdict

verdict: PASS
tip: f0b868748277c25202642c313cac1d9ff5e579c2
