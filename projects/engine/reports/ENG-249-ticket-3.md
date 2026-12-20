# ENG-249 ticket report 3 (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-249-manage-drive-next-checkouts-pointers.md`

## Summary

"Point manage.md's Drive, next, and Checkouts sections at their script headers" (Chore, commands, M6, standard). It is prose only in `commands/manage.md`, cutting about 8.6 KB. It has no dependencies. Its 8 criteria cover the byte cut plus load budget, allow coverage plus the acceptance suite, no restatement without a pointer, the kept rules, the only-statement guard, the headings and citations, no diff outside manage.md, and invariants.

I folded in the one `[mechanical]` gap from spec-gate report 2. The ticket had pinned the byte baseline to 178,119 B at `c04359b`, but `origin/main` is now `2489f11`, where `commands/manage.md` is 178,617 B. The changes:
- **Context:** states the shrink relative to the size at the base the implementer branches from.
- **Scope:** names the headings at `origin/main` instead of `c04359b`. A new "Byte baseline" line says the baseline is the byte count at the implementer's base commit, and the about 8.6 KB target is relative to it. The report records the base SHA and the before and after byte counts.
- **Criterion 1:** tagged `(respec 1)`. It reads "at least 8,000 bytes smaller than at the base commit the branch starts from", and the report records that SHA and both counts.
- **History:** appended `## Re-spec 1 - 2026-12-20`.

As a pattern search, I grepped the ticket for `c04359b`, `178,119` and `178119`. Nothing is left.

## Diagrams

None (single component, not a core control loop; the template's one-line sentence stays).

## Open questions

none

## Overlap

ticket-lint printed no errors, only warnings:
- **Sibling-overlap** with ENG-246 to ENG-257. They are on `commands/manage.md`, `docs/guide.md`, `README.md`, and script and test names this ticket cites as pointers or forbids editing. I left them standing for the reason spec-gate report 2 accepted: each sibling owns a different manage.md section, and ENG-258 depends on all of them.
- **Review-only** on criteria 3 to 5. They check prompt prose, which no test can run, so the review-checked form is allowed.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-249-manage-drive-next-checkouts-pointers.md
risk: standard
questions: 0
