# ENG-014 acceptance-test 1

Verdict: PASS. No new commit; the implementer's test already covers the ticket. Tip 2096f53e2d65d4e9a2601db4a29b9b8f884551e1.

## Tests
- `test_discovery.py::DiscoveryTest.test_only_standalone_is_due_early_for_a_newer_issue` (subTests milestone, docs, standalone): milestone and docs not due with a recorded run in interval and watermark below the stubbed issue; docs base advanced after record (asserted sha differs); standalone control due. Passes.

## Harness
tests/acceptance/test_discovery.py: 10 tests OK. Full `commands.acceptance`: 235 tests OK (1 expected failure, pre-existing). `py_compile` lint ok. No test changes by me.

## Mutation checks (scripts/discovery.sh early-due condition, line 66; all undone with `git checkout --`, `git diff --exit-code` clean)
- Allow milestone early: subTest [milestone] fails, `(0, ['milestone']) != (1, [])`.
- Allow docs early: subTest [docs] fails, `(0, ['docs']) != (1, [])`.
- Never early for standalone: subTest [standalone] fails, `(1, []) != (0, ['standalone'])` (plus two existing standalone tests).

## Failures
None. Criteria not expressible: none.
