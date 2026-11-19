# ENG-109 implementer report 2

Ticket ENG-109, branch eng-109-control-fit-exit4-cap, tip 5ed18166f38bbff3f787c840c6b8dc136b048984, base origin/main 5a7c99b.
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-109-control-fit-exit4-cap

## Files
- scripts/control.py: `waiting(project, head, text)` picks the full tail or a path-free fallback in one place; `fit` adds no `…` to an empty text; both exit-4 callers pass head and text; docstring exit 4 line extended.
- tests/acceptance/test_control.py: `LongPathTest` (boundary test over drive/file x board/no board, direct `fit` test).
- CHANGELOG.md: Unreleased entry.

## Tests
- `test_control` module: 36 pass. bot unit suite: 107 ok (37 skipped, discord.py missing). py_compile ok. shellcheck is lint-only and no .sh changed.
- Invariants encoded: exit-4 reply <= 1900 for any path; request file written; item filed (BACKLOG bullet) for `file`; full commands whole just short of the switch, fallback just past it (binary search on the reply, not a hard-coded length; checks that the full form would exceed 1900 one path char further); fallback names drive-loop.sh and (with a board) question-bot.sh start, and carries no path.
- Docs: re-grepped commands/, docs/, README for the exit-4 wording: none quote it.

## Bug regression at base
Ran `LongPathTest` against `git show HEAD:scripts/control.py` (base): fails, e.g. `AssertionError: 2347 not less than or equal to 1900 : 2000` (drive, no board), `4551 ... 1900` (drive with board), `2338` (file). Run in the task checkout with the base script swapped in and then restored, not a scratch checkout.

## Mutation checks (scripts/control.py, each undone)
- `<= CAP` -> `< CAP` in waiting: fails "1900 not greater than 1900" (drive rows). Not caught by the file rows or the board rows with path growth of 2 (parity); the no-board file row does not catch this one either.
- `<= CAP` -> `<= CAP + 1`: fails "1901 not less than or equal to 1900" (no-board rows).
- `<= CAP * 9` (never fall back): fails the cap assertion, all four rows.
- fit `and text` removed: `test_fit_adds_no_ellipsis_to_an_empty_text` fails.
- fallback returns empty: fails "too long to print" not found, all rows.
- `len("…" if text else "")` -> `0`: fails (file, no board) row.
- fallback drops "drive-loop.sh": fails all rows. Fallback drops "question-bot.sh start": fails the board rows.
- fit cut `- 1` removed: fails (file) rows.
- Not mutated: dropping the request write (existing assertions on the request file would catch it; not run).

## Build/lint
codegen/build empty. Lint: py_compile ran ok; bash -n/shellcheck cover only .sh files, untouched.

## Doc claims
- control.py docstring: "the reply tells how to start the drive, and when the project path is too long for the reply to fit with it, a shorter form without the path says so" - `waiting`.
- CHANGELOG entry: same facts, `waiting`.

## Pinned outputs
None.

## Invariants
Merging stays gated: no gh call added. Unverified assumptions: none added.

## Out-of-scope findings
None.

Status: needs_review
