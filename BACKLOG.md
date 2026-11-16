# Backlog

  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
  in passing). Source: M1 plan 2026-11-14.
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- (standalone bug) Priority: low. commands/manage.md Stale PR body (after ENG-039): `resolved:` lines for owner-deleted files are added only at check points, so a session that reaches its Final summary without one lists a handled item under Needs you. Found by ENG-039 implementer.
- (standalone bug) Priority: standard. Pending retro freezes open standalone and docs PRs (GitHub #71). Recommend standalone bug, standard. Source: discovery standalone 2026-11-15, standard; see discovery/standalone-2026-11-15-4.md.
- (standalone bug) Priority: standard. Stale `.git/worktrees` dirs make every fetch's auto-gc fail (GitHub #66). Recommend standalone bug, standard. Source: discovery standalone 2026-11-15, standard; see discovery/standalone-2026-11-15-4.md.
- (standalone chore) Priority: standard. Auto-upgrade state in drive passes: apply pending unattended migrations under the manager lock (GitHub #85). Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard; see discovery/standalone-2026-11-15-4.md.
