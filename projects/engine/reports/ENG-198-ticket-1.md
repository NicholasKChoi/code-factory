# ENG-198 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-198-standalone-behind-conflict-resolve.md

Summary: Bug (standalone, prose only), component commands, Risk standard, about 70 lines of prose across `commands/manage.md` (Rebases base-behind exits, Rework in place Rebase kind), `agents/rebase.md`, `agents/implementer.md`, `docs/guide.md`. On `rebase.sh` exit 3 from the base-behind caller the manager launches the rebase agent, which resolves only mechanical conflicts and pushes with `--force-with-lease`. An abort (semantic or uncertain) becomes a `(rebase)` rework in which the implementer merges `origin/<baseBranch>` (no rebase, no force-push), then review and tech-lead's plain update push. Needs you only on implementer escalation, the third `(rebase)` rework cap, or an agent that reports no outcome. `rebase.sh` is unchanged. Criteria are four input scenarios (mechanical, semantic, escalation and cap, unchanged exits), a rule-agreement criterion, and a docs criterion, all review-checked under the prose-only Bug rule.

Dependencies: `Depends on` ENG-184, which edits the same Rebases section (exit list, reconcile caller). ENG-185 only touches `pr.sh` and Batch gate, so no overlap. ENG-197 not related.

Diagram: one Mermaid flowchart of the exit-3 routing.

Open questions: none.

Overlap: none besides the ENG-184 dependency; the old "implementer never rebases a branch with an open PR" statements (manage.md Rework in place, Rebases last paragraph) are listed in Scope for update. `ticket-lint.py --spec` ran clean.

Lint self-check: Risk standard, so no low-ticket self-check run.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-198-standalone-behind-conflict-resolve.md
risk: standard
questions: 0
