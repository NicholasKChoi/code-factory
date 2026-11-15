ENG-011 acceptance-test 1, tip 1a9a3f5

No new tests written: no criterion calls for one. Migration 006 is a doc-only migration (required: no, no state rewrite), so there is no script boundary to drive.

Ran `python3 -m unittest discover -s tests/acceptance` in the task checkout: 234 tests, OK (1 expected failure, pre-existing). This includes test_task_clones_migration's check that templates/REPO.md stateVersion equals the highest migration number. Template is 6 and migrations/006-pr-head-sha.md exists, so it passes.

Mutation checks: none (no tests written). Commit: none. No failures. Criteria not expressible in harness: none.
