# ENG-332 review 4

- Branch `eng-332-board-digest-auto-fields`, tip `7e4086c0fd9dca91771c8fc6909641e8d6c7895a`, base `origin/main` (880eafd5). First review, full diff.
- Scratch: `worktrees/review-eng-332-board-digest-auto-fields`.

## Blocking findings

1. `bot/board.py:43` - contract (text) - The docstring sentence the diff adds says "Two fields belong to the triage digest item: `digest=...` ... and `auto=...`". The code does not tie `auto` to digest items. `check_fields` validates `auto` on any item, and the branch's own test (`bot/tests/test_board.py:246-263`) sets it on `Q7`, a plain decision item. Design C9 also puts the deadline on every auto-accept class, not only digests. The sentence is wrong, and the M8.3 `Sync.autoaccept` implementer will read it. Direction: replace lines 43-45 with exactly:
   "One field belongs to the triage digest item: `digest=<d>=<tag>[/<priority>] ...`, 1 to DIGEST_MAX backlog
   entries (`d` a digest, tag bug, chore, debug, docs, milestone, or drop, priority blocker, high, medium, or
   low and only on bug or chore). `auto=<YYYY-MM-DDTHH:MMZ>` or `auto=off` is an item's auto-accept deadline."
   Facts kept: the digest syntax, the 1 to DIGEST_MAX cap, `d` is a digest, the tag list, the priority list, priority only on bug or chore, both `auto` forms, and "auto-accept deadline". Fact removed (the defect): that `auto` belongs to the digest item.
2. `tests/acceptance/test_board_digest_migration.py:6` - convention - `import shutil` is never used in the file. A human reviewer or linter on the PR will flag it. Nearby sibling: `tests/acceptance/test_answers.py` uses `shutil` because it calls `shutil.copy`. This file copies nothing. Direction: delete the line `import shutil`.

## Acceptance criteria

1. pass: digest accept and refuse, via both `add` and `set_fields`. Evidence: `bot/tests/test_board.py:218-244`. The good table has a six-entry row and the bad table has a seven-entry row, so a cap that is off by one either way fails. The record has cap-7 failing at :237 and cap-5 failing at :225. Every named refusal has a row: unknown tag, unknown priority, priority on docs/debug/milestone/drop, no `=`, an 11- or 13-character `d`, uppercase hex, and a repeated `d` with the same or a different tag.
2. pass: auto. Evidence: `bot/tests/test_board.py:246-263`. It accepts `off` and valid times, and refuses a missing Z, seconds, 02-30, 02-29 in a non-leap year, 24:00, 10:60, month 13, `OFF`, `never`, `off `, a space separator, a one-digit month and a non-ASCII digit.
3. pass: field order. Evidence: `bot/tests/test_board.py:265-275`. It covers two insertion orders, through `add` and through successive `set_fields` calls. `FIELD_ORDER` is at `bot/board.py:64-65`.
4. pass: migration cases. Evidence: `test_board_digest_migration.py` at :69 (both missing, second run), :77 (one present, both rows), :88 (no `thread:`), :97 (no block, CRLF, byte-identical) and :103 (items and `next:`). The board with both fields is checked by the second run at :74-75.
5. pass: lock failure and usage. Evidence: :116, where the lock path is made a directory so `open` raises an OSError. Board b is left unchanged, a and c are migrated, and the run exits 1. :130 covers extra and missing arguments (exit 2).
6. pass: the base-template board parses with the same item renders (:103). The new-template board stays byte-identical (:75), and `test_answers.py` parses a copy of the new template through the board CLI.
7. pass: :61 reads the migration's `FIELDS` and checks they equal the template lines between `criterion:` and `thread:`.
8. pass: `templates/REPO.md` has `stateVersion: 25` and the migration is `025`. I ran `commands.lint` at the tip: py_compile, allow_coverage (20 tests) and load_budget (9 tests) pass, and `migration-check.py` exits 0.
9. pass: I ran `python3 -m unittest discover -s bot/tests`: 165 tests, OK. I did not run the acceptance tests (the gate runs none). The implementer records `test_answers` plus the new file passing (23 tests), and a whole-suite run whose only failures were timing modules outside this diff. That run includes `test_board_followup_cli` and `test_board_links_cli`.
10. pass: no invariant regressions (see below).

## Invariants touched

- **State upgrades are never skipped** (templates/**, migrations/**): holds. The template's `QUESTIONS.md` change ships with migration 025 and a `stateVersion` bump to 25. On an old board, 024 runs before 025, so the final order is backlog, criterion, digest, auto, thread, which matches the template.
- **No owner answer is lost** (bot/**): holds. `check_fields` only adds refusals when `digest` or `auto` is non-empty. No answer path or write path changes, and an empty value still means delete (`set_fields`, `bot/board.py:307-311`).
- The other invariants' `Paths:` are not touched.

## Contract checks

- spec-checklist: the Contracts, Scope and Naming items apply, and the template/migration item applies (migration and bump present). The `bot/**` item holds: no answer path changes.
- Design C6: field names, value forms and `DIGEST_MAX = 6` match. The design calls this migration `026-board-digest-fields`, but the ticket and the design's Layouts line say the next free number is taken at build time, so `025` is right.
- Out of scope: nothing writes either field. No `triage.py`, `Sync` or `answers.py` change.
- There are no open questions, and no invented constants. Every value comes from C6 or the ticket.
- Existing test edited: `tests/acceptance/test_answers.py:183`. Only the setup of `current` changed (the new lines are stripped so the 024 case still targets its own two lines), and its assertions are unchanged. This is allowed by the ticket's Existing-tests rule and is needed: 024 inserts before `thread:`, which is now after `auto:`.
- Mutation record: `mutation-items.py check` exits 0 with no findings over the full range with the one implementer report. There is no acceptance-test report, so I used no `--skip-hash`. On reading, each claim row's failing line checks that claim. The :131/:132 call lines fail through the helper's assertion at :52, which is the right check.
- Doc claims: the migration header matches `migrate`/`main`, which are 024's with the field names changed. The template's parentheticals state who sets each field, as the ticket requires. The `board.py` docstring's `digest` part is true: `board.digest` gives 12 lowercase hex characters. The sentence grouping `auto` with the digest item is finding 1.

## Bot reconciliation

No `reviewBot` block in REPO.md, so this section is skipped.

## Non-blocking notes

- `templates/QUESTIONS.md:72` (and the matching migration line): the `digest:` parenthetical starts at column 40, where the other annotated lines start at 38, because the value form is longer. This is cosmetic, and changing it would also change the migration's lines.
- `tests/acceptance/test_board_digest_migration.py:37-40`: `setUp` writes out `ScratchCase`'s two setup lines (`Scratch()` plus cleanup) again. The exemplar `tests/acceptance/test_lock.py` uses `ScratchCase`. The nearest sibling, `test_answers.py:23-26`, does the same thing, so this is not blocking.
- The implementer records one known equivalent mutant: `AUTO.match` in place of `fullmatch` survives because `strptime` also refuses trailing text. Both checks stay, and that is harmless.

## Coverage

- Reviewed: `bot/board.py`, `bot/tests/test_board.py`, `migrations/025-board-digest-fields.py` (compared line by line with `migrations/024-board-answer-fields.py`), `templates/QUESTIONS.md`, `templates/REPO.md`, `tests/acceptance/test_answers.py`, `tests/acceptance/test_board_digest_migration.py`.
- Searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` and `README.md` for board field lists: none found, so no reader was missed. `FIELD_ORDER` has no reader outside `board.ordered`.
- REPO.md Review checklist: I applied Every diff, Scripts (migrations/**: the usage header matches the parsing and exit codes; there is no destructive step beyond the atomic replace, done under the lock as in 024), Bot (board edits go through `board.py`), and Shared code (templates/**).
- UI inspection did not run: `commands.preview` is empty, and the diff has no browser UI.
- The review bot did not run (not configured). The LSP tool is not available.

## Required fixes

- [ ] bot/board.py:43 - (text) Replace the three docstring lines starting "Two fields belong to the triage digest item:" with exactly:
  "One field belongs to the triage digest item: `digest=<d>=<tag>[/<priority>] ...`, 1 to DIGEST_MAX backlog
  entries (`d` a digest, tag bug, chore, debug, docs, milestone, or drop, priority blocker, high, medium, or
  low and only on bug or chore). `auto=<YYYY-MM-DDTHH:MMZ>` or `auto=off` is an item's auto-accept deadline."
- [ ] tests/acceptance/test_board_digest_migration.py:6 - Delete the unused `import shutil` line.

## Verdict

verdict: REQUEST_CHANGES
tip: 7e4086c0fd9dca91771c8fc6909641e8d6c7895a
text-only: no
