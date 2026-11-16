# ENG-031 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-031-stacked-rework-batching.md

Read at origin/main 95c4177 (commands/manage.md, agents/tech-lead.md, scripts/checkout.sh scratch source rule). ticket-lint: exit 0.

## Summary

ENG-031 "Batch a reworked stacked task whose lower PR is already open", Bug, component commands, Milestone none, Risk high, ~45 lines of prose (no code), Depends on none. All five spec-gate gaps folded in, each decided with the narrowest rule:

1. Checkouts table: the tech-lead row's "task branches listed" cell is now in Scope, and the manage.md diff criterion allows hunks in Batch gate, `run` step 5, and that row.
2. New tasks: only an update task (open PR, tip differs from recorded head) can have a base-only dependency. A new task with a dependency that is not integrated stays unbatched until that dependency is integrated. The Graph rule stays unedited, and step 1 must say so. The Out of scope line is kept, and a criterion pins this behavior.
3. Tech-lead whole-stack steps: the combined diff and the no-commits-ahead check start at the base-only tip when the bottom member has one. Flags, the all-`low` check, and Untested hotspots cover batch members only. The stack check requires the base-only tip to be an ancestor of the member above it. Step 2's "open PR means update" rule skips a base-only branch.
4. Marker: `**base** (open PR #<n>, not pushed)`, written verbatim in Batch gate step 4 and tech-lead Load item 2. A criterion checks both.
5. Recorded head: a missing value is filled from `gh pr view` before step 1, as for any open PR. A dependency whose tip differs from its recorded head is not base-only, the upper task waits, and no new handling is added (listed out of scope).

Other narrowing decisions:
- A base-only branch must sit below every batch member: a dependency whose own dependency is in the batch is not base-only.
- Simplify rebases nothing onto a base-only branch, because it does not move. This replaces the old "rebase still runs" line, which clashed with simplify skipping `low` tasks.
- A base-only branch is not counted in the batch name or the risk list.
- Priority changed from `standard`, which is not a template value, to `high`.

Criteria: batching scenario and its negatives, new-task rule, below-batch and recorded-head rule, what a base-only branch is not subjected to, shared marker, tech-lead behavior, rule agreement, doc search, manage.md diff scope, lint/unit/CHANGELOG, invariants.

## Diagrams

Control-loop flowchart (read/act/record) updated with the update-only and below-batch conditions.

## Checks run

- The doc-search criterion's patterns match today at manage.md Batch gate step 1, `run` step 5, the Checkouts tech-lead row, and the tech-lead.md description and Load item 3. No matches in pipelines/, references/, docs/guide.md, or README.md.
- The diff-scope criterion holds for the end state Scope requires: every manage.md edit is in the three allowed regions.

## Open questions

none

## Overlap

ENG-033 (tested task with unchanged head returns to in_review) depends on ENG-031. Its subject is listed in ENG-031's Out of scope, so the two do not overlap.
