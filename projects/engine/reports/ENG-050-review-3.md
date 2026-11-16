# ENG-050 review 3 (delta aef02b3, tests/acceptance/test_discovery.py only)

Verdict: APPROVE

- Deterministic: the test no longer depends on the pre-auto-gc hook or object counts. It sets GIT_TRACE2_EVENT, asserts the trace file exists (so an empty trace cannot pass), and looks for a child_start event whose argv contains "maintenance". Git 2.43 (here) spawns `git maintenance run --auto` on every fetch, so the control (plain `git fetch`) must start one and `due` must not.
- Still fails without the fix: removing `--no-auto-maintenance` at scripts/discovery.sh:18 makes `due` spawn the maintenance child, so the `[] ` assertion fails. The implementer recorded this mutation failing on `[['git','maintenance','run','--auto','--quiet']] != []`. I did not run the tests (gate rule); judged by reading.
- Style: uses `self.s.run(..., env=)` and `self.s.env`, which exist in fixture.py:57 and :37. Helper and naming match the file. Rename of the test matches what it checks. `subprocess` import is used.
- Non-blocking note: git older than 2.31 runs `gc --auto` rather than `maintenance`, so the control would not match there. `--no-auto-maintenance` itself needs a newer git anyway.

No blocking findings. Remainder of the branch unchanged since the earlier approval.
