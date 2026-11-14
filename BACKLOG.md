# Backlog

- Add shellcheck to `commands.lint`: lint is only `bash -n`, which misses unquoted expansions and
  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
- (standalone bug) Priority: high. ticket-lint.py rejects `Type: Docs`: `scripts/ticket-lint.py` TYPES
  lacks Docs, though templates/ticket.md and pipelines/docs.md define it. GitHub issue #27.
  Source: discovery standalone 2026-11-14, high. Report: discovery/standalone-2026-11-14-1.md
- (docs) Document `/code-factory:managers` and the prompt-footer hook (`hooks/register.ts`): neither
  README.md nor docs/guide.md mentions them; only CHANGELOG.md does. Source: discovery docs
  2026-11-14, standard. Report: discovery/docs-2026-11-14-1.md
- (standalone chore) Priority: medium. Add cost totals to the drive log: scripts/drive-loop.sh `summarize()` logs
  `total_cost_usd` per pass but nothing totals it; the dollar cap waits. Source: discovery milestone
  2026-11-14, standard. Report: discovery/milestone-2026-11-14-1.md
- No prompt names who pushes rework commits to a branch whose PR is already open: commands/manage.md (babysit
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
- `agents/babysitter.md:43` stages with `git add -A`, which CLAUDE.md forbids in the code repo (M1 ticket F may fix it
  in passing). Source: M1 plan 2026-11-14.
- `graph.sh list` with no columns exits 1 ("unknown column:"); a harness test had to pass `id`. Source: ENG-001 implementer.
