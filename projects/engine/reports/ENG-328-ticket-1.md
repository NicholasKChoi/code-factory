# ENG-328 ticket (new)

Ticket: `/home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-328-document-hubfiles-criticalpaths.md`

**Document hubFiles and criticalPaths in the guide.** Type Docs, component `scripts`, standalone, about 20 prose lines, depends on ENG-327. Only `docs/guide.md` changes. Read at `origin/main` 0199545. Criteria cover: what `hubFiles` does and where its effect stops, what `criticalPaths` does with and without `symbols`, the accepted list forms and rejection of others, and no claim that the scripts match globs. No diagrams. No open questions.

## Notes for the manager

- **Depends on ENG-327.** It changes which list forms the reader accepts, so the ticket describes its end state. ENG-327's row reads `needs_spec`, although its re-spec 1 is written.
- **Risk is `standard`, not `low`.** CONTEXT.md Design docs names `docs/guide.md` authoritative for everything, including state files, and these are `REPO.md` contract fields. Earlier guide-only tickets (such as ENG-326) were `low`.
- **Claim narrowed from the item.** "A shared `hubFiles` file adds no ticket dependency" holds only for the `ticket-deps.py` step of the standalone and docs ticket stage. A ticket agent's own `Depends on` and the `sibling-overlap` warning ignore the field.
- **Lint.** It exits 0 with four `review-only` warnings. They stand because the criteria are about doc text, which no test can run. `State upgrades are never skipped` is listed only because the lint matches `templates/REPO.md`, which Scope reads and does not change.
- No existing statement in the docs, prompts, or templates becomes untrue. No open ticket overlaps on `docs/guide.md` as far as ENG-327's Scope shows.

## Out-of-scope finding

`templates/REPO.md` (comment on `criticalPaths`) allows "a bare glob string", but `scripts/ticket-lint.py` `spec_checks` tests `cp in paths`, an exact string match, so the `critical-path` rule never fires for a glob entry. `hubFiles` in `scripts/ticket-deps.py` `main` is also exact, but its template comment asks for bare paths. Found by reading, not run.

## Verdict
verdict: WRITTEN
ticket: /home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-328-document-hubfiles-criticalpaths.md
risk: standard
questions: 0
