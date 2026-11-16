# ENG-050 acceptance-test 2 (delta mode)

Tip aef02b3. git version 2.43.0.

- Full `python3 -m unittest discover -s tests/acceptance`: 311 tests, OK (includes test_due_fetches_without_starting_auto_maintenance).
- Mutation: removed `--no-auto-maintenance` from the fetch at scripts/discovery.sh:18. The test failed on the assertion naming the behavior: expected [] of maintenance invocations, got `['git', 'maintenance', 'run', '--auto', '--quiet']`. Restored with `git checkout -- scripts/discovery.sh`; `git diff --exit-code` clean; test passes again.
- No new tests or commits by me. No failures.
