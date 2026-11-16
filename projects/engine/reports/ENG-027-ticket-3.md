# ENG-027 ticket author 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-027-close-source-issue-on-merge.md

## Summary

"Close the source GitHub issue when the fix merges", component agents, Bug, standalone, ~30 lines of prompt text (agents/tech-lead.md "PR body", agents/ticket.md Source guidance, templates/ticket.md Source comment, CHANGELOG), Depends on none. All seven spec-gate-1 gaps are folded into Scope and Acceptance (tagged `(respec 2)`), keeping the Q38 last-in-dependency-order rule:

1. Tiebreak: among tickets naming the issue that no other such ticket depends on, the highest ticket id carries `Fixes #<n>`; all others `Refs #<n>`.
2. Tech-lead scans every ticket file in `$PROJECT_DIR/tickets/`, any status, for the same issue.
3. Placement: last line of `## Summary`, shown in the template block, omitted when no issue.
4. Unverified assumptions add the stacked PR retargeted to the default branch, and `Refs` not closing.
5. One rule for every ticket; standalone exception removed.
6. Criteria split: rule text in the "PR body" section, and the template block showing the line.
7. templates/ticket.md: add an indented `<!-- -->` comment under `Source` (none exists today; verified at origin/main).

Matching is restricted to the exact `GitHub issue #<n>` form (ENG-028's `PR #30` and this ticket's `GitHub #46` do not count). Out of scope now also excludes rewriting already-merged PR bodies when a later ticket names the same issue. Re-spec 2 history section appended.

Diagrams: none (single component, no control loop).

Open questions: none.

Overlap: none found (spec gate confirmed no overlapping open ticket).

Lint: `ticket-lint.py` passes on ENG-027; it also passes on ENG-007 and ENG-028 (the criterion's examples).

Note for the manager: the header's `Priority: standard` is not one of the template's values (blocker | high | medium | low); lint does not flag it. Left unchanged since it was set before this re-spec; medium fits a Bug that changes no results.
