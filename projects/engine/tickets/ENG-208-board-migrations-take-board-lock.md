# ENG-208: Make the board migrations take the board lock

- **Type**: Bug
- **Component**: migrations
- **Milestone**: none
- **Priority**: low
- **Risk**: high
- **Invariants**: No owner answer is lost; State upgrades are never skipped; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 40 (migrations/015-board-followup.sh and migrations/016-board-retro.sh: take the lock around each board's read-modify-write; a shared way to reach `board.locked`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md "(standalone bug) Priority: low [follow-up ENG-195] migrations/016 rewrites QUESTIONS.md without taking board.py's board lock"; reports/ENG-195-review-*.md

## Context

`migrations/015-board-followup.sh` and `migrations/016-board-retro.sh` read each `projects/*/QUESTIONS.md`, insert a line into the preamble, and replace the file, all without the per-board lock `bot/board.py` `locked()` takes. The bot's `update()` writes owner answers under that lock, so an answer written between a migration's read and its `os.replace` is overwritten and lost (INVARIANTS: No owner answer is lost). Cause: the migrations' Python heredoc does `open(path)` ... `os.replace(path + ".tmp", path)` with no `fcntl.flock`; tests run each migration alone, so no test races it with a writer. No other migration rewrites a board (010 and 011 edit `PROJECT.md`).

Docs: `commands/upgrade.md` Writing a migration

## Scope

- In `migrations/015-board-followup.sh` and `migrations/016-board-retro.sh`, hold `bot/board.py` `locked(path)` for each board across its read, the shape-block check, and the replace, so the file is read after the lock is taken. Reach `board.locked` from the plugin copy beside the migration (the repo's `bot/board.py`, found relative to the migration file), not a second lock implementation: the lock file is keyed by the board's real path in the user state dir, so a copy of the key logic could drift from the bot's.
- When the lock cannot be taken (`OSError`), the migration reports it, leaves that board unchanged, and exits non-zero, so the upgrade stops and a re-run applies it (the migrations stay idempotent). Update the header's "Exit 0" statement to match.
- `commands/upgrade.md` Writing a migration: add the rule that a migration which rewrites a file the question bot also writes (a `QUESTIONS.md` board) holds `board.locked` for the read and the replace. The section does not state it today.
- Tests: existing migration tests (examples: `tests/acceptance/test_board_followup_migration.py`, `tests/acceptance/test_board_retro_migration.py`) keep their assertions; each pins `XDG_STATE_HOME` to a temp dir in its setup so the lock file does not land in the real home.
- No new migration and no `stateVersion` bump: the end state of a board a migration produces is unchanged, and migrations 015 and 016 are fixed in place, since a user who has not applied them runs the fixed text.

**Out of scope:** `scripts/retro-gather.sh` `handoff` answered-item check (separate backlog item); changing `bot/board.py`; locking migrations that do not touch a board.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] For each of migrations 015 and 016, with the board lock held by another process, the migration does not change the board until the lock is released, and an answer written to the board while it waited is present, with the item otherwise intact, after the migration finishes. A test fails if the migration reads the board before taking the lock (the written answer would be overwritten).
- [ ] For each of 015 and 016, when the lock cannot be taken, the board is byte-identical afterwards and the migration exits non-zero; a re-run once the lock works applies the change.
- [ ] Each migration's lock is the one `bot/board.py` `locked()` takes for that board path: a test holds it through `board.locked` and the migration blocks on it. A test fails if the migration keys its lock differently.
- [ ] Pre-existing assertions of the 015 and 016 migration tests are unchanged and pass: boards are rewritten as before, and a board that already has the field stays byte-identical.
- [ ] The `commands/upgrade.md` Writing a migration section states that a migration rewriting a board holds the board lock for the read and the replace (review-checked).
- [ ] No INVARIANTS.md regressions

## Open questions

none
