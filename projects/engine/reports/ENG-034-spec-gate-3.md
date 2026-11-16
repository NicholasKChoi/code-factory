# ENG-034 spec gate 3

**Verdict: NEEDS_SPEC**

Read at origin/main: commands/manage.md (Batch gate, Recorded PR head, Auto-merge, Rebases, Run log), agents/tech-lead.md (step 3, step 5, Blockers found, Report back), INVARIANTS.md, scripts/allow.sh. Read tickets ENG-031 (end-state wording) and ENG-033 (not integrated; same step).

Gaps 1-2 from gate 2 are closed: the stale-body file is the durable marker, the retry points are stated (tech-lead return, each Batch gate entry, each Auto-merge consideration including babysit GREEN), closure and deletion are defined, and the `pr-<n>-stale-body-<k>.md` name avoids the existing `pr-<n>-body*.md` files. Grounding, risk, diagram, On merge, docs grep, and invariants (no `gh pr create`, `ready`, or `merge` added) hold. A manager PATCH of a PR body needs no allow.sh rule beyond what tech-lead's step 5 already uses.

## Gaps

1. **Scope (manage.md step 4 hunk) / criterion 9 - undeclared overlap with ENG-033 on the same sentence.** The ticket says ENG-031 and ENG-033 "edit other parts of this step". ENG-033's Scope ("Human-stop in the same batch") edits step 4's "the tasks stay `tested` and nothing is pushed" clause and the non-fast-forward clause, to say they cover batch members only. That is the sentence range ENG-034 rewrites ("A non-fast-forward rejection is a human-stop too" through "stays `tested`"). ENG-034 depends only on ENG-031, so ENG-033 and ENG-034 can land in either order and the implementer cannot tell which end state to read; the two edits to one sentence conflict or silently drop each other. Proposed fix: add ENG-033 to Depends on (and to the TASK-GRAPH row) and read step 4 at ENG-033's end state, or state that ENG-034's hunk keeps ENG-033's batch-members-only wording; correct the "other parts of this step" sentence in Scope and Context, and in criterion 9 name ENG-033's end state as the diff base.

## Notes

- Scope says the manager deletes a file whose PR is merged or closed but not when it checks. Suggest naming the points already listed (Batch gate entry and Auto-merge consideration); not blocking.
- Unverified assumptions is `none`, but `gh api -X PATCH ... -F body=@<file>` is already used at step 5, so it is not new; acceptable.
