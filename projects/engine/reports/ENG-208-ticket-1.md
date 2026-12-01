# ENG-208 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-208-board-migrations-take-board-lock.md

Bug, standalone, component migrations, Risk high (concurrency trigger), about 40 LOC, no dependencies. Migrations 015 and 016 are the only ones that rewrite a QUESTIONS.md board (010 and 011 edit PROJECT.md). They rewrite it without `bot/board.py` `locked()`, so a Discord answer written during an upgrade can be overwritten. The fix holds that same lock across each board's read, check, and replace. If the lock fails, the board is left unchanged and the migration exits non-zero. The fix goes in place with no new migration and no stateVersion bump. `commands/upgrade.md` Writing a migration gets a rule for it.

Criteria cover: blocking on a lock held through `board.locked`, an answer written while the migration waited surviving, a lock failure leaving the board byte-identical, the same lock key as the bot, and existing assertions unchanged.

Diagrams: none (single component). Open questions: none. Overlap with ENG-209: none. Docs line points at `commands/upgrade.md` Writing a migration. Lint passes (`ticket-lint.py --graph --spec`, no warnings). No scratch checkout made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-208-board-migrations-take-board-lock.md
risk: high
questions: 0
