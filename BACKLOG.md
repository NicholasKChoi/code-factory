# Backlog

  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
  in passing). Source: M1 plan 2026-11-14.
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- (standalone bug) Priority: standard. After ENG-060, a stacked update branch that simplify rebased onto a trimmed lower branch reaches tech-lead with a tip that does not descend from its origin head; agents/tech-lead.md step 3 (lines ~87-90) pushes without force, so the push is rejected non-fast-forward, after the lower branch is already pushed. Fix options: push simplify-rewritten update branches with the rebase agent's `--force-with-lease`, or have simplify not trim a lower branch with an update task above it. Source: ENG-060 implementer report reports/ENG-060-implementer-1.md.
- (standalone bug) Priority: low. The first `state-version.sh` call in manage.md Load state (before the lock) can be denied in a drive pass on a repo that has not re-run `allow.sh`; nothing says what the pass does then. Source: ENG-051 implementer report reports/ENG-051-implementer-2.md.
