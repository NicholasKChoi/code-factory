# ENG-155 implementer report 13 (Rework 1, review)

- Ticket: ENG-155. Branch: eng-155-manage-driver-handoff-and-guide. Tip: b1932baa0c95c30fca2cda673f9a0dd27d4a8ff6 (previous tip 0fc8d6f).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-155-manage-driver-handoff-and-guide
- Own-commit check skipped: the checkout held no `origin/eng-155-manage-driver-handoff-and-guide` ref before the call (common.md Checkouts, Skips). `checkout.sh task` reused the checkout at the unchanged tip 0fc8d6f.

## Rework fixes applied

- [x] tests/acceptance/test_driver_handoff.py:132 - added `self.assertFalse(os.path.exists(self.path))` after the no-file `done` exit assertion (now :133). Ticket box ticked.

## Files touched

- tests/acceptance/test_driver_handoff.py: one assertion added to `DoneTest.test_absent_key_or_no_file_exits_1_and_changes_nothing`.

## Tests run

- `cd tests/acceptance && timeout 300 python3 -m unittest test_driver_handoff test_allow_coverage`: 35 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK (36 skipped, discord.py absent locally).
- Invariant encoded by the new assertion: a `done` with no handoff file exits 1 and creates no file (criterion 3).

Acceptance spec edited: `tests/acceptance/test_driver_handoff.py`; single-file command `cd tests/acceptance && timeout 300 python3 -m unittest test_driver_handoff`; 16 tests OK. `commands.acceptanceSetup` is empty.

## Pre-existing tests edited

None outside this ticket's own spec file.

## Doc claims

None added or changed.

## Pinned outputs

None.

## Mutation checks

Ran in the `mutate-ENG-155` scratch (created from the branch, the modified test file copied in and committed there). No provisioning beyond that: the tests are stdlib-only, `codegen` and `acceptanceSetup` are empty.

tree-record.sh before: ` M tests/acceptance/test_driver_handoff.py`, `hash fb736970e21473ab40d7d21b1a8c30cda6ce7a98`. After: identical (` M tests/acceptance/test_driver_handoff.py`, `hash fb736970e21473ab40d7d21b1a8c30cda6ce7a98`). Match.

Rows run this pass:

| item | break (file:line, change) | failing assertion |
|------|---------------------------|-------------------|
| tests/acceptance/test_driver_handoff.py:133 (new) | scripts/driver-handoff.py:200 `open(path, "a").close()` before `return 1` | tests/acceptance/test_driver_handoff.py:133 |
| tests/acceptance/test_driver_handoff.py:132 | scripts/driver-handoff.py:200 `return 1` -> `return 0` | tests/acceptance/test_driver_handoff.py:132 |

All other items `mutation-items.sh` prints (65 items) are unchanged from tip 0fc8d6f; their rows are the table in reports/ENG-155-implementer-11.md, with every test-file line number after :132 now one higher (e.g. the rerun test :134 -> :135, route rows :196 -> :197). `scripts/driver-handoff.py` is unchanged, so the break line numbers in that table still hold. I did not rerun those rows in this pass.

## Codegen, build, lint

- codegen, build: not set.
- lint (`commands.lint`, shellcheck present): passes.

## Invariant check

- Rules agree across agents, Merging stays gated, Plugin paths stay portable, State upgrades are never skipped: this change is to the test only; it leaves all four as they were.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: b1932baa0c95c30fca2cda673f9a0dd27d4a8ff6
