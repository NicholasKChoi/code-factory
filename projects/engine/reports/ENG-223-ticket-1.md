# ENG-223 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-223-board-links-field.md`

Summary: "Board items carry a links= field the renderer never cuts". Feature, M5, component bot, standard risk, about 120 lines of business logic, no dependencies. It adds `links` to `bot/board.py` (field order after `research`, an https-only check capped at 5 URLs, dedupe, empty value deletes on `set`). It changes `render()` in `bot/discord_transport.py` to keep header, links, options, and footer whole and drop whole body lines from the end with `… (cut; see research)`. It adds the `links:` line to `templates/QUESTIONS.md`, and a migration plus `stateVersion` bump, with the number left to implementation time. The plan's Design question 4 defaults are folded in: the same check on `set`, empty deletes, dedupe keeps first-occurrence order. Criteria cover each of those, plus the cut rule cases and the migration cases. The migration test asserts `stateVersion` is at least the migration's number, per LESSONS.

Diagrams: none (single-component).

Open questions: none.

Overlap: none. No open ticket touches these files. The filer-prose ticket (outline C) will depend on this one.

Notes for the manager:
- The design and plan say `board.py add` "exits 2" on a bad `links` value. At the base, `board.py main` returns 1 for every `ValueError` (the existing `followup` check does the same). The ticket keeps the existing field-check path, which is a non-zero exit with the board unchanged, and does not pin 2.
- The render tests cannot live in `bot/tests/test_discord.py`, because it skips without discord.py. The ticket directs them to an acceptance case with the stand-in `discord` module, as `test_take_request.py` does.
- Lint (`ticket-lint.py --graph --spec` against origin/main) exits 0 with no warnings.
- Risk is standard (not low): the ticket changes a state file format and is adjacent to two invariants. The self-check of items 1-15 and 17 is not required, since this is not a `low` ticket.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-223-board-links-field.md
risk: standard
questions: 0
