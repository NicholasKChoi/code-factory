# ENG-289 acceptance-test report

Branch eng-289-port-lock, reviewed tip 82e191a, new tip 758999ff9f466b3c69732ec33bc51f3c77e6243c.

## Tests written

- `tests/acceptance/test_lock.py` `BadLeaseTest.test_a_non_integer_lease_gives_each_subcommand_the_old_exit_code_and_stdout`: with `CODE_FACTORY_LOCK_LEASE=soon`, `acquire`, `phase`, `release`, `status`, `renew`, and `end` each give `lock.py` the same exit code and stdout as the archived `lock.sh`. stderr names the variable. This covers the criterion that only the `status` model row and the `yield-requested` case touched.

Everything else the criteria name was already covered by the diff's own spec files, so I wrote nothing for it:
- `test_lock.py`: the wait attempt counts, signals, mixed-mutex cases (archived `lock.sh` and direct flock), symlinked-name and state-file compatibility, the `code-repo.py` stub, and the broken mutex.
- `test_lock_model.py`: the model run against both implementations.

## Run

Harness ran. `commands.acceptanceSetup` is empty. `python3 -m unittest discover -s tests/acceptance -p 'test_lock*.py'` ran 281 tests, all OK, and the new test passes. `commands.lint` passes, including `test_allow_coverage` and `test_load_budget`. No skipped tests were reported.

## Mutation checks

Ran in the `mutate-eng-289` scratch. No provisioning was needed (stdlib only); I copied the new test file in. `tree-record.py` on the task checkout before and after: ` M tests/acceptance/test_lock.py`, hash `928d346389fe53c5108bc037eda75b72837311b8`. The two outputs match. I reset the scratch file and removed the scratch.

1. `scripts/lock.py:278`: replaced the `fail(...)` on a non-integer lease with `self.lease = 60` (a tolerant parse). All six subTests (acquire, phase, release, status, renew, end) failed on the exit and stdout tuple, for example `(0, 'ACQUIRED\n') != (1, '')`.
2. `scripts/lock.py:278`: changed the message from `CODE_FACTORY_LOCK_LEASE must` to `lease must`. All six subTests failed on `assertIn('CODE_FACTORY_LOCK_LEASE', stderr)`.

I did not break the `assertNotEqual(old.returncode, 0)` guard. It is a precondition on the archived script, not on production code.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 758999ff9f466b3c69732ec33bc51f3c77e6243c
