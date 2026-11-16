# ENG-062 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-062-load-state-version-denied.md

## Summary

"Say what a pass does when the first state-version.sh call in Load state is denied", Bug, component
`commands`, Milestone none, Risk raised to `high`, ~20 lines of prose in commands/manage.md (Load state,
Fallback bullet, Mode: `drive` Handoffs), no dependencies. Re-spec 1 folds in all five gaps from
reports/ENG-062-spec-gate-1.md, read against origin/main a62eb1f:

1. Split outcomes: denied call (item names plain `allow.sh` via the Fallback bullet), exit 2 (defers to
   New project's missing-REPO.md rule, `/code-factory:init`, whether or not `$PROJECT_DIR` exists, with
   precedence stated so the two rules cannot disagree), any other nonzero (item names the script's
   message, like the plan-error bullet).
2. Distinct `blocked:` reason naming the failed state-version check, not `state upgrade required`;
   implementer picks wording. Grep at the base found no reasons list beyond the three inline lines
   (Fallback, New project, Manager lock) and no script/test parsing them; Scope adds the Handoffs
   "filed at once before the pass stops (Load state)" list and a re-grep after the edit.
3. `claude -p` with `questionBoard` false: no board item, same `blocked:` reason, item in final output.
4. Rule placed in Load state; Fallback denied-call bullet only reworded to include Load state's first
   call; Fallback intro and lock-release sentence stay unchanged.
5. Risk `high` (strongModelTriggers: changes a core control loop; order of operations).

Criteria: four input scenarios (denied with questionBoard true; denied with false; exit 2 with existing
`$PROJECT_DIR`; other nonzero), no-lock-to-release, `status` outcome, Fallback/Handoffs wording, no
invariant regressions. The report-quote requirement moved from the criteria into Context (per gate note).
Gate gap 6 needed no change.

## Diagrams

One Mermaid flowchart of the Load state first-call branches (added because the change now counts as a
control-loop change).

## Lint

`python3 scripts/ticket-lint.py <ticket>`: no output, exit 0.

## Open questions

none

## Overlap

None. Gate found no overlap (ENG-050, ENG-060 touch other files). TASK-GRAPH row is `needs_spec` with no
branch, so no branch work exists. The graph row already shows risk `high`.
