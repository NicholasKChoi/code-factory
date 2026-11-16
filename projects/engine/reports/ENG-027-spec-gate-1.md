# ENG-027 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main: agents/tech-lead.md, agents/ticket.md, templates/ticket.md, commands/manage.md (merge), scripts/ticket-lint.py, ENG-007/ENG-028 tickets.

## Gaps

1. Scope (tech-lead rule) - two tickets naming one issue with no dependency between them. "Last in dependency order (no other ticket naming that issue depends on it)" is true of both, so both carry `Fixes #<n>` and the issue closes at the first merge. The implementer must guess. Fix: add a rule for independent tickets (for example, the one that is last by TASK-GRAPH order, or all but one use `Refs`), or state that tech-lead treats it as a blocker for the owner.

2. Scope (tech-lead rule) - which tickets tech-lead compares. The batch lists only its own tasks, but "other tickets naming that issue" can sit in earlier merged batches or in not-yet-built tickets. Scope says tech-lead "reads each ticket's Source from tickets/" without saying it scans all of `$PROJECT_DIR/tickets/` (including done tickets and ones not in the batch) for the same `GitHub issue #<n>`. Fix: say it greps every ticket file in `$PROJECT_DIR/tickets/` for the issue number and applies the rule over all of them, regardless of status.

3. Scope (placement) - "in the `## Summary` section, or as its own line the template shows". The template shows no such line, and "or" leaves two placements. Fix: pick one, and require the PR body template block in tech-lead.md to show it (for example a final line of `## Summary`: `Fixes #<n>` or `Refs #<n>`, omitted when no issue).

4. Unverified assumptions - incomplete. The last ticket of a stack is opened with `--base <dependency branch>` (tech-lead step 4), not the default branch. The close works only when GitHub retargets the PR to the default branch after the lower PRs merge, or when the PR itself targets the default branch. The field names only the default-branch case. Add: "a stacked PR retargeted to the default branch by the rebase agent or GitHub after its base PR merges still closes the issue on merge". Also have Scope say what happens to `Refs` lines (no close; fine). Preview checks for this are the post-merge check that the issue closed.

5. Scope - "A standalone ticket (Milestone `none`) never stacks". Standalone tickets can have `Depends on` another standalone ticket and then are stacked. Fix: apply the dependency-order rule to every ticket, drop the standalone special case, or say that a standalone ticket with `Depends on: none` carries `Fixes` itself.

6. Criteria - "no test harness covers prompts" leaves the three tech-lead behaviors checkable only by reading. That is acceptable, but the criterion should state the observable text: the PR body template block shows the closing line, and the rule text appears in the "PR body" section. Rewrite so it does not depend on the "Fixes #<n>" placement left open in gap 3.

7. Scope, templates - "in the template's existing comment style": the Source field has no `<!-- -->` comment today (it is a `<...>` placeholder), while other fields have indented comment blocks. Say to add an indented `<!-- -->` comment under Source.

## Notes

- Checked and fine: files named exist; `Source` is not parsed by ticket-lint.py beyond field presence (line 18), so no lint change; ENG-007 and ENG-028 already use `GitHub issue #<n>`. ENG-028's Source has `PR #30` after the issue, so the rule must match only the `GitHub issue #<n>` form; say so.
- Risk standard, On merge none, no schemaLibrary, no diagrams, and no migration are correct. No open ticket in the graph overlaps.
- grep of agents/, commands/, pipelines/, templates/ found no other statement of what the PR body holds besides tech-lead.md "PR body"; the only other `Source` statements are agents/ticket.md:48 and pipelines/debug.md:28 (already named).
- The Docs scope should include agents/ticket.md line 48 context so the RCA-path and issue forms are consistent.
