# ENG-008 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-008-document-managers-and-footer-hook.md

Summary: Docs ticket, component `hook`, Milestone none, Risk low, no dependencies, 0 code LOC (about 30 lines of prose). Scope names README.md Quick start, docs/guide.md Quick start, and a new docs/guide.md subsection under "How it works". Each describes `commands/managers.md`, `hooks/register.ts` (`register`, SessionMode `ui.render` handler, `IDLE`/`RUNNING`), and `scripts/lock.sh` (`status`, `renew`, `end`). Claims covered: one manager per project, what the managers table shows, takeover, footer label forms and when it appears, hook renews and ends locks. Also checks `commands/manage.md` for contradictions. 8 criteria, including no code files changed and no lease or poll values quoted.

Diagrams: none (one-line sentence).
Open questions: none.
Overlap with other tickets: none found (ENG-003 to ENG-006 touch checkout scripts and migrations).

Lint: `scripts/ticket-lint.py` prints one error, `type: Type is 'Docs'; must be exactly Feature, Bug, or Chore`. This is a bug in the lint script, not the ticket: the template and pipelines/docs.md define Type Docs, but the script's `TYPES` set (around line 109) omits it. Left unfixed, since it is outside this ticket. Every other check passed. Suggested follow-up: add `Docs` to `TYPES` and update the error text.
