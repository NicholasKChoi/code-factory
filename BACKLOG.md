# Backlog

  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
  in passing). Source: M1 plan 2026-11-14.
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- Bot: start a drive pass for each project when the service starts (GitHub #99). bot/run.py starts a loop at boot only when a scanner is due. Recommend standalone chore, Priority standard. Source: discovery standalone 2026-11-16, standard confidence; report discovery/standalone-2026-11-16-1.md.
- (standalone bug) Priority: low. commands/manage.md Handoffs: in a drive pass with questionBoard true, handoff items are filed as state writes, but the Final summary order (ENG-052) does not say when that filing happens relative to the state commit; it should come after the message is built and before the commit. Found by ENG-052 review.
