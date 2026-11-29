# ENG-199 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-199-ticket-stage-file-overlap-depends-on.md

Summary: Bug, component scripts, standalone, priority high, risk standard, about 150 LOC, Depends on ENG-194 (not yet integrated; it is `reviewed`). The ticket adds `scripts/ticket-deps.py`, which the standalone and docs ticket stage runs on each new ticket before adding its row. It compares the ticket's Scope paths with every non-integrated row's Scope paths and, for rows with a PR, that PR's file list from `gh pr view`. On a shared file it adds the row to the ticket's `Depends on`. Paths in a new optional `REPO.md` `hubFiles` list (`docs/guide.md`, `commands/manage.md` for this repo, set through On merge) are skipped. It reuses ENG-194's `scope_paths`, `depends_on` and `reaches`, and ENG-194's lint warning stays as the backstop for re-specs. Criteria cover each case with a test: Scope overlap, PR-only overlap (fake `gh`), hub skip, done and self rows, an already-reached dependency, `none` replacement, and a `gh` failure. Another criterion covers the migration. The remaining criterion is prose review of the pipeline, guide and allow-list text.

Diagram: a flowchart of the components (manager, script, graph, REPO.md, gh, ticket file).

Open questions: none.

Overlap: ENG-194 (built on, not duplicated; the script imports its helpers). ENG-197 also adds a migration, so the numbers may collide; the ticket says to number one above the highest at write time. ENG-183 and ENG-198 were not read; the allow-list and `init.md` or `upgrade.md` edits may overlap them.

Lint: ran `ticket-lint.py --graph --spec`. No errors. One `review-only` warning stands on the prose criterion for pipeline, guide and allow-list text, which no test can run.

Assumption to check at implementation: the `hubFiles` migration is needed per CLAUDE.md even though an absent field reads as empty. Say if you would rather ship the field without a migration.

No scratch checkout was made. The report was not run through `verdict.py` (see the verdict block).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-199-ticket-stage-file-overlap-depends-on.md
risk: standard
questions: 0
