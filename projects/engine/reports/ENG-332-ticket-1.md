# ENG-332 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-332-board-digest-auto-fields.md`

Summary: "Add board fields `digest` and `auto`, document them in the QUESTIONS.md template, and migrate boards". Type Feature, milestone M8, component migrations, about 180 LOC, risk standard, no dependencies. It covers M8.6 and defines the C6 fields:
- `board.check_fields` validation for both fields, with `DIGEST_MAX = 6`.
- `FIELD_ORDER` places both after `criterion`.
- Two lines in `templates/QUESTIONS.md`.
- A new board-fields migration modelled on 024. Its number is taken at implementation time (the next after origin/main's highest, which is 024 today), and it bumps `stateVersion`.
- Tests: `test_board.py` field cases and a new `test_board_digest_migration.py`. The numbering check is `migration-check`.

Diagrams: none (single-component change).

Open questions: none.

Overlap: E's REPO.md migration also takes a free number, and C edits other functions in `bot/board.py`. The Scope and the migration test avoid pinning a number, as LESSONS requires. The ticket lint passed with `--graph` and `--spec`, and raised no `sibling-overlap` warning.

The only input beyond the outline is a repeated-digest-entry refusal. The design does not state it, but it follows from `d` naming one item.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-332-board-digest-auto-fields.md
risk: standard
questions: 0
