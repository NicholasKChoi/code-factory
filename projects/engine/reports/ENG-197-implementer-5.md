# ENG-197 implementer report 5 (rework 1)

- Ticket ENG-197, branch eng-197-migration-number-check, tip efac2806ad8ca7d6ad7ef92b0f3a7b52ca245f74 (unchanged, no new commit), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-197-migration-number-check.
- The Rework 1 fixes were three missing mutation rows. No code or test change was needed, so I made no commit. I ticked the three Required-fixes boxes in the ticket.

## Files touched
- None in the branch. The ticket file has the Rework 1 boxes ticked.

## Tests run
- Acceptance file `tests/acceptance/test_migration_check.py`, single-file command `python3 -m unittest discover -s tests/acceptance -p test_migration_check.py` (in the scratch): 7 tests. Unbroken, the earlier run passed (see implementer-3). Each break below fails only the named item.

## Mutation checks (in `mutate-197` scratch, removed after)
Each break was reset with `git checkout -- scripts` and `git diff --exit-code` before the next.

| Item | Break | Failing assertion |
|---|---|---|
| test_migration_check.py:55 (both rows, `002-x.sh`/`002-y.sh` and `002-x.sh`/`002-y.md`) | scripts/migration-check.sh:24 prints one `duplicate migration number 002: <file>` line per file | :55 `AssertionError: 2 != 1`, both rows |
| test_migration_check.py:74 (`stateVersion: 4` row) | scripts/migration-check.sh:26 loop bound raised to max(highest, version), mismatch violation kept | :74 `2 != 1: ['missing migration number 004', 'stateVersion 4 ... does not match ... 3']` |
| test_migration_check.py:75 (`stateVersion: 4` row, rejected alternative: a version above the highest reported as missing migrations) | loop bound raised to max(highest, version) and mismatch violation reduced to `version < highest` | :75 `'stateVersion' not found in 'missing migration number 004'`. The `stateVersion: 2` row still passes under this break, so the failure is the row's own. |

The first break of the second item run also failed :82 as a side effect of my sed (stderr and rc 2 with no template). The final break used a Python edit that left the missing-template test unaffected, and only the :75 row failed.

- Tree-record before and after the scratch (status listing empty): hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, both match.
- Provisioning in the scratch: none (bash and python3 only).

## Doc claims
- None added.

## Build, lint, codegen
- No code changed since the prior pass (tip efac280); lint and the script run against the repo tree passed there. Not rerun.

## Invariant check
- Unchanged from the prior pass: upheld.

## Unverified assumptions
- None added.

## Out-of-scope findings
- None.

## Verdict
verdict: needs_review
tip: efac2806ad8ca7d6ad7ef92b0f3a7b52ca245f74
