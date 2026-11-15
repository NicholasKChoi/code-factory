# ENG-014 implementer report 1

- Branch eng-014-discovery-early-due-standalone-only, tip 2096f53e2d65d4e9a2601db4a29b9b8f884551e1
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-014-discovery-early-due-standalone-only

## Files
- tests/acceptance/test_discovery.py: new `test_only_standalone_is_due_early_for_a_newer_issue` (subTest rows milestone, docs, standalone; gh stubbed to 7, each row records `issue=5`; docs row pushes an advance to origin/main after its record).
- CHANGELOG.md: Unreleased entry (CLAUDE.md asks for one per change).

## Tests
- Acceptance: 235 run, OK (1 expected failure, pre-existing). Unit: 71 run, OK (18 skipped, discord.py). Lint: bash -n and py_compile OK; shellcheck not run locally (not installed; lint step skips it).
- Invariant encoded: early-due for a newer issue applies to standalone only; docs row has an advanced base so its sha check passes.
- Pre-existing tests edited: none. discovery.sh unchanged.
- Note: `only()` does not restore a blanked interval, so the case sets each row's intervals with `set_interval` explicitly.

## Mutation checks (scripts/discovery.sh:66, undone via git checkout)
- `scanner in ("standalone","milestone") and new_issue(last)`: milestone subTest fails ((0,['milestone']) vs (1,[])).
- `scanner in ("standalone","docs") and new_issue(last)`: docs subTest fails the same way.
- Standalone control passes unmutated, showing the stub has an effect.

## Doc claims
- CHANGELOG: "An acceptance case pins that only `standalone` is due early for a newer open issue; `docs` and `milestone` stay not due." True per the test above.

Codegen/build: none configured. Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
