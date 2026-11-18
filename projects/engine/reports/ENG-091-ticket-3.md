# ENG-091 ticket (report 3, re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-091-squash-commit-type-badge-and-body.md
Read at origin/main aa5e663: commands/manage.md (Auto-merge, Stale PR body, Commits), agents/tech-lead.md (steps 4-6, PR body), references/common.md (Shipped-artifact hygiene, Reports), scripts/allow.sh, templates/TASK-GRAPH.md, GitHub issue #86.

## Summary

"squash and merge commits carry a type badge and a context body" (Chore, component commands, about 40 lines of prose in manage.md Auto-merge and tech-lead.md steps 4-5, no dependencies, Risk standard). Owner answers are now in Scope and criteria: Q104 means no ticket ids in the commit body, and Q105 means no ` (#<n>)` in the subject. The common.md no-PR-number rule stays unedited, and the ticket states that `--subject` also removes the suffix GitHub appends today.

Spec-gate-2 gaps folded in:
- `Source:` keeps only the origin kind, with ids, numbers, `#` refs, Q-numbers and paths removed. Multi-ticket PRs list each distinct kind once. The line is omitted when nothing is left.
- An update task's step 5 PATCH rewrites the title in the same call (`-F title=`). A new task's title is set at `gh pr create` only.
- Criterion 1 is restated as a rule, and the scenario stays as an example input.
- `Pipeline:` comes from the graph rows' milestone cells and the tickets' Type (milestone / docs / standalone, no milestone id).
- The body file goes under `$PROJECT_DIR/reports/` as a `pr-<n>` file numbered by the report counter script. The stale-body pattern does not match it, and it is removed right after the merge call. Reason: allow.sh permits Write only inside the factory state dir, and the stale-body files set the precedent.
- Summary lines are the first one or two non-empty lines of `## Summary`, skipping the issue line and any `#<digits>` line.
- Gap 8: `Merge risk:` is kept because issue #86 asks for it and a tier is not process history.

Unverified assumptions now also cover: `--subject` adds no suffix, `--body-file` replaces the default trailer, and a PATCH with both title and body works.

Criteria changed: 1, 3 (new, update title), 6-9 (tagged respec 1).

## Diagrams

None (prose change to two prompts, no control loop).

## Open questions

None remaining.

## Overlap

None found.

## Lint

ticket-lint.py: clean. No criterion names a runnable command, so none was run. No scratch checkout made.
