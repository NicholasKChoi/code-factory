# Backlog

  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
  in passing). Source: M1 plan 2026-11-14.
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- (standalone chore) Priority: standard. Bot: start a drive pass for each project when the service starts (GitHub #99). bot/run.py starts a loop at boot only when a scanner is due. Recommend standalone chore, Priority standard. Source: discovery standalone 2026-11-16, standard confidence; report discovery/standalone-2026-11-16-1.md.
- (standalone bug) Priority: standard. Batch gate step 4 re-check stops (replay guard, exit 4) on a stacked update branch that simplify rewrote while origin/<upper> is unmoved; a human must unstick every such batch. Should accept a simplify-rewritten branch as no move. Source: ENG-046 review; report reports/ENG-046-ticket-2.md; owner answered Q56 A.
- (standalone chore) Priority: low. tests/acceptance/test_checks_evidence.py does not assert the `qualified at <sha>` output wording that the open-PR pass reads as its merge pin (commands/manage.md Head pin); a wording change would break the pin silently. Source: ENG-056 tech-lead.
