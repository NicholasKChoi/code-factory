# ENG-001 implementer 2 (rework 1)

- Branch eng-001-acceptance-harness-fixture, worktree $FACTORY_DIR/worktrees/eng-001-acceptance-harness-fixture.
- Status: needs_review

## Required fixes (all ticked)
- [x] `tests/acceptance/test_fixture.py` add_row test: `id="T-1"`, `branch="t-1-x"`, and the matching `get`/`assertIn` lines. No `ENG-001`/`eng-001` remains in tests/ or CHANGELOG.md.
- [x] `CHANGELOG.md` entry replaced with the review's exact text (names the four unset variables).
- [x] Deleted the vacuous `assertNotEqual(LEAKED["CODE_FACTORY_DIR"], "")`; the real check below it stays.

## Tests
`python3 -m unittest discover -s tests/acceptance`: Ran 28, OK (exit 0), the same count as before (the deleted line was an assertion, not a test).

Mutation checks: none new. Edits were an id rename and a deleted literal-only assertion. The leak test's real check is unchanged.

## Other
- Doc claims: the CHANGELOG sentence now lists only the four variables `fixture.py` unsets (per review).
- Only CHANGELOG.md and test_fixture.py changed. No pre-existing tests edited beyond the harness's own test_fixture.py.
- Codegen/build: n/a. py_compile of tests/acceptance passes implicitly through the unittest import.
- Unverified assumptions added: none. Out-of-scope findings: none new.
