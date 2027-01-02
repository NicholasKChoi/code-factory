# ENG-332 review 7

- Branch `eng-332-board-digest-auto-fields`, tip `54a546307276a4932c7cd11c2e51d79ab3199165`, base `origin/main`. This is a rerun of the gate I bounced (review 4 at tip `7e4086c0`). The rework was text only, so this review checks that each Required fix landed verbatim and that the change touches nothing else. It also checks the mutation record over implementer reports 3, 5 and 6.
- Scratch: `worktrees/review-eng-332-board-digest-auto-fields`.

## Blocking findings

None.

## Required-fix check (delta `7e4086c0..54a54630`, one commit)

1. `bot/board.py:43-45`: landed verbatim. The diff replaces exactly the three docstring lines with the given text. Every listed fact survived: the digest syntax, 1 to DIGEST_MAX, `d` a digest, the tag list, the priority list, priority only on bug or chore, both `auto` forms, and "auto-accept deadline". No other line in the file changed.
2. `tests/acceptance/test_board_digest_migration.py:6`: `import shutil` is deleted, and nothing else changed. Every import left in the file is used.

The delta touches no other file.

## Acceptance criteria

All 10 still pass, with the evidence given in review 4. The delta changes no production code and no assertion, so no verdict moves. Criterion 8 (lint) and criterion 9 (unit tests) were re-run at this tip: `commands.lint` exits 0 (py_compile, allow_coverage, load_budget, migration-check), and `bot/tests` runs 165 tests, OK.

## Invariants touched

- State upgrades are never skipped: holds (unchanged).
- No owner answer is lost: holds (unchanged).

## Mutation record

- `mutation-items.py check <scratch> origin/main` over implementer reports 3, 5 and 6 exits 0 with no output. No acceptance-test report exists, so I used no `--skip-hash` and no `--skip-item`. The newest report's hash (report 6, `e126ac438e25da60` at 54a5463) is current.
- Report 6 carries over report 3's breaks, with the acceptance-file line numbers moved up by one. I read it against the file at the tip and the renumbered lines land on the right assertions: :51 is the helper's returncode assertion, :62/:65/:66 are the field-lines checks, :72/:74 are the insertion and second-run equality checks, :80/:85 are the one-field checks, :93/:94, :99/:100, :111-:113, :123-:127, and :136 is the stateVersion check. Since report 3 was recorded, no production code and no assertion changed, and neither did `bot/tests/test_board.py`. The carried-over breaks therefore still apply.

## Bot reconciliation

No `reviewBot` block in REPO.md, so this section is skipped.

## Non-blocking notes

- The notes from review 4 still stand: the `digest:` parenthetical column in `templates/QUESTIONS.md:72`, `setUp` not using `ScratchCase`, and the `AUTO.match` equivalent mutant.

## Coverage

- Reviewed: the delta diff (`bot/board.py`, `tests/acceptance/test_board_digest_migration.py`), the full acceptance test file at the tip, and implementer reports 5 and 6.
- The rest of the branch was reviewed in full in review 4 and is unchanged since.
- UI inspection did not run: `commands.preview` is empty, and there is no browser UI.
- The LSP tool is not available.

## Verdict

verdict: APPROVE
tip: 54a546307276a4932c7cd11c2e51d79ab3199165
