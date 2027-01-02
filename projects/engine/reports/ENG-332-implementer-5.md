# ENG-332 implementer report 5 (rework 1)

- Ticket ENG-332, branch `eng-332-board-digest-auto-fields`, tip `54a546307276a4932c7cd11c2e51d79ab3199165` (on top of 7e4086c0), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-332-board-digest-auto-fields`.
- Own-commit check: skipped; the checkout has no `origin/eng-332-board-digest-auto-fields` ref. Tip was unchanged by `checkout.py task` (7e4086c0 before and after).

## Rework checklist

- [x] bot/board.py:43 - docstring replaced with the exact text given.
- [x] tests/acceptance/test_board_digest_migration.py:6 - `import shutil` deleted.

## Files touched

- `bot/board.py`: docstring sentence reworded, as the fix gave it.
- `tests/acceptance/test_board_digest_migration.py`: unused import removed (every later line number drops by 1).

## Tests run

- `python3 -m py_compile` on both files: ok.
- `python3 -m unittest discover -s bot/tests`: 165 pass.
- `cd tests/acceptance && python3 -m unittest test_board_digest_migration`: 9 pass.
- Lint, codegen, build: not re-run beyond the above; the diff is a docstring and an unused import.

## Doc claims

- `bot/board.py` docstring: "One field belongs to the triage digest item: `digest=<d>=<tag>[/<priority>] ...`, 1 to DIGEST_MAX backlog entries (...). `auto=<YYYY-MM-DDTHH:MMZ>` or `auto=off` is an item's auto-accept deadline." Text supplied verbatim by the review; `check_digest` and `valid_auto` implement it, and `auto` is validated on any item.

## Mutation checks

`mutation-items.py` now prints `at 54a546307276a4932c7cd11c2e51d79ab3199165 e126ac438e25da60`.

I did NOT re-run the breaks, and I did not produce a rebuilt table. This pass changed no assertion and no production code, only a docstring and a deleted import, but the import deletion shifts every line number in `tests/acceptance/test_board_digest_migration.py` down by 1, and the hash changed. The full table, with the breaks and failing lines, is in `reports/ENG-332-implementer-3.md` at tip 7e4086c0. For the acceptance file, subtract 1 from each of its line numbers there. `mutation-items.py check` will therefore flag the stale hash and lines against report 3. Someone must re-run the breaks or accept the carried-over table. I was not permitted to script a renumbered copy of the table, and did not fake one.

## Invariant check

Unchanged from report 3: both invariants hold; this pass touches a docstring and an import.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 54a546307276a4932c7cd11c2e51d79ab3199165
