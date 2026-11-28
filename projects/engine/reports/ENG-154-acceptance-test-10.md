# ENG-154 acceptance-test report

Branch `eng-154-drive-loop-runs-pass-driver`, tip `cc39ba8fb63c7010838ab2dfeabc81bb63c16588` (no commit of mine; the task checkout was clean).

## Tests written

None. The diff already adds specs for every criterion that can be driven through the boundary:

- `tests/acceptance/test_drive_loop.py` `PassDriverTest` (14 tests): driver run and `agent:` ordering and totals; `changed=` from fingerprint; exit 10 same-pass session, and its fingerprint baseline; usage-limit wait, redo, and 3-in-a-row cap; failed pass retried once then stop; env and `CODE_FACTORY_DRIVE_CLAUDE_ARGS`; no lock descriptor; stale cap marker; driver not called for the non-driver cases; field read once.
- `tests/acceptance/test_pass_driver_migration.py` (6 tests): anchors, idempotence, byte identity, missing file or no front matter, argument count, `state-version.sh` listing, headers, template.
- `tests/acceptance/test_allow.py` `RunPassAllowTest`: the no-flag `run-pass.py` rule.

I added nothing because writing more would duplicate these.

## Run

I ran `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`) in the task checkout. `acceptanceSetup` is empty. Result: 884 tests, OK, 549 s. That covers the new specs and the existing `test_drive_loop`, `test_allow`, `test_task_clones_migration` and `test_allow_coverage` specs.

## Mutation checks

I added no tests, rows, or assertions, so there was no unit to check and I created no `mutate-<id>` scratch. The implementer's own mutation record is in `ENG-154-implementer-5.md`; I did not re-run it.

## Criteria not expressible

- "`commands/upgrade.md`'s always-looked-up list and no-flag list, and `commands/init.md`'s base permission group, name `run-pass.py`". This is a wording check on command files, which CLAUDE.md bans. A grep confirms the names are present (`init.md:178`, `upgrade.md:38,47,67`).
- "No INVARIANTS.md regressions" is a review matter, not a boundary test.

## Failures

None.

## Verdict
verdict: PASS
tip: cc39ba8fb63c7010838ab2dfeabc81bb63c16588
