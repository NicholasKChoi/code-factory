# ENG-332: Add board fields `digest` and `auto`, document them in the QUESTIONS.md template, and migrate boards

- **Type**: Feature
- **Component**: migrations
- **Milestone**: M8
- **Priority**: medium
- **Risk**: standard
- **Invariants**: State upgrades are never skipped; No owner answer is lost
- **Unverified assumptions**: none
- **LOC estimate**: 180 (`bot/board.py` check_fields, FIELD_ORDER, constants ~40; one migration ~60; template lines ~6; tests are extra)
- **Depends on**: none
- **On merge**: none
- **Source**: M8.6; design/M8.md C6 (Board fields) and Layouts (migration for 026)

## Context

M8's triage digest item and the bot's auto-accept deadline each need a board field: `digest` lists the backlog entries one digest item covers, and `auto` holds the auto-accept deadline or `off`. Until `board.check_fields` validates them and the QUESTIONS.md template documents them, later tickets (`triage.py apply`, `Sync.autoaccept`) cannot write them safely, and boards already in the field never learn the shape.

## Scope

All paths are at `origin/main`.

- `bot/board.py`:
  - Add `digest` and `auto` to `FIELD_ORDER`, directly after `criterion` (before `thread`), so `ordered` writes them there.
  - Add the constant `DIGEST_MAX = 6` and validation in `check_fields`. Validation raises `ValueError` with a message naming the field, as the `followup` and `criterion` checks do. Because `add` and `set_fields` call `check_fields`, every writer gets it.
    - `digest`: space-separated entries, each `<d>=<tag>` or `<d>=<tag>/<priority>`. `d` is a `board.digest` value (12 lowercase hex characters). `tag` is one of `bug`, `chore`, `debug`, `docs`, `milestone`, `drop`. `priority` is one of `blocker`, `high`, `medium`, `low`, and only for tag `bug` or `chore`. 1 to `DIGEST_MAX` entries. An empty value is not validated (an empty field value already means "delete" to `set`). A repeated `d` is refused.
    - `auto`: `off`, or a UTC time `YYYY-MM-DDTHH:MMZ` that is a real date and time (`2027-02-30T10:00Z` and `24:00` are refused).
  - Document both fields in the module docstring's field notes, beside `backlog` and `criterion`.
- `templates/QUESTIONS.md`: add a line for each field to the item-shape block, after the `criterion:` line and before `thread:`, in the block's existing style (name, value form, a short parenthetical saying who sets it: `triage.py apply` for `digest`, the bot only for `auto`).
- New migration, numbered at implementation time as the next after origin/main's highest `migrations/NNN-*` (`025` today, but E's migration may merge first; never a number already taken). Name it `NNN-board-digest-fields.py`. Model it on `migrations/024-board-answer-fields.py`: `required: no`, `unattended: yes`, header with contract, usage `<state-dir>`. For each `projects/*/QUESTIONS.md`, under `board.locked()`, in the preamble's item-shape block, each of the two template lines that is missing goes in before the `thread:` line, else at the block's end. A board with no block, or with both fields documented, is left byte-identical; items and `next:` are never touched. One stdout line per board; exit 1 when a board's lock cannot be taken (that board unchanged), 2 on usage. The migration's lines equal the template's.
- `templates/REPO.md`: bump `stateVersion` to the migration's number; the repo's migration numbering check must pass.
- Tests (examples of where, following the nearest siblings): `bot/tests/test_board.py` for the field cases; new `tests/acceptance/test_board_digest_migration.py` modelled on how `test_answers.py` drives migration 024. The migration test asserts the template's `stateVersion` is at least the migration's own number, never equal to it (LESSONS).
- Existing tests: a test that pins the whole item-shape block or `FIELD_ORDER` gets the new expected value; other tests keep their assertions. Searched at the base: no test in `bot/tests` or `tests/acceptance` pins `FIELD_ORDER`, but `test_answers.py` copies `templates/QUESTIONS.md` as a board and must still pass.
- Docs made untrue: the `board.py` docstring lists the fields only by example, so it is extended above. The search of the prompts and commands for a full board field list found none to edit, so no prompt file changes.

**Out of scope:** writing either field (`triage.py`, `Sync`, `answers.py` digest rule), REPO.md `triage`/`autoAccept` fields and their migration (another ticket), `item_class`, and the Override button.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `board.add` and `board.set_fields` accept a `digest` of 1 to `DIGEST_MAX` entries with and without `/<priority>`, and raise `ValueError` for each of: a seventh entry, an unknown tag, an unknown priority, a priority on a `docs`, `debug`, `milestone`, or `drop` entry, an entry with no `=`, a `d` that is not 12 hex characters, and a repeated `d`. A test fails if the entry cap is off by one.
- [ ] `auto` accepts `off` and a valid `YYYY-MM-DDTHH:MMZ` time, and raises `ValueError` for a missing `Z`, seconds, a non-existent date, an hour of 24, and any other text.
- [ ] A board item written with both fields renders them after `criterion` and before `thread` (an item with `criterion`, `digest`, `auto`, and `thread` set, in any insertion order, renders in that order).
- [ ] The migration, run on a board whose template block lacks both fields, inserts both lines before `thread:`; with one field present it inserts only the other; with no `thread:` line it appends at the block's end. A board whose QUESTIONS.md has no item-shape block, and a board with both fields, stay byte-identical, and a second run changes nothing. Items and `next:` are unchanged.
- [ ] The migration exits 1 and leaves that board unchanged when its lock cannot be taken, with the other boards still migrated, and exits 2 on wrong arguments.
- [ ] After the migration, a board copied from the base template (and one from the new template) parses, and every item's `render` is unchanged.
- [ ] `templates/QUESTIONS.md` documents both fields between `criterion` and `thread`, and the migration's inserted lines equal them.
- [ ] `templates/REPO.md` `stateVersion` equals the new migration's number and the repo's migration numbering check (the `lint` command) passes.
- [ ] `python3 -m unittest discover -s bot/tests` and the existing board and answers acceptance tests pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2027-01-02 (review)
Source: reports/ENG-332-review-4.md; passed tips: none; bounced tip: 7e4086c0fd9dca91771c8fc6909641e8d6c7895a

### Required fixes
- [ ] bot/board.py:43 - (text) Replace the three docstring lines starting "Two fields belong to the triage digest item:" with exactly:
  "One field belongs to the triage digest item: `digest=<d>=<tag>[/<priority>] ...`, 1 to DIGEST_MAX backlog
  entries (`d` a digest, tag bug, chore, debug, docs, milestone, or drop, priority blocker, high, medium, or
  low and only on bug or chore). `auto=<YYYY-MM-DDTHH:MMZ>` or `auto=off` is an item's auto-accept deadline."
- [ ] tests/acceptance/test_board_digest_migration.py:6 - Delete the unused `import shutil` line.
