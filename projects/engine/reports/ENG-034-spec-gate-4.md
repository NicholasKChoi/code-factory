# ENG-034 spec gate 4

**Verdict: READY**

Read at ENG-031's branch tip (eng-031-stacked-rework-batching, 341ba91; the ticket checkout under worktrees/): agents/tech-lead.md (step 3, step 5, Report back), commands/manage.md (Batch gate step 4, Recorded PR head, Auto-merge, Rebases). Read the ENG-033 ticket for its edits to step 4. Read INVARIANTS.md and the REPO.md profile.

Gate 3's one gap is closed. Depends on now lists ENG-031 and ENG-033, the step 4 hunk reads ENG-033's end state and keeps its batch-members-only wording, criterion 9 names ENG-033's end state as the diff base, and Re-spec 3 states when the manager checks PR state (each retry point).

## Checks

- Grounded: the quoted step 3 non-fast-forward sentences, Batch gate step 4's "A non-fast-forward rejection is a human-stop too ..." range, the "Recorded PR head" paragraph and the Auto-merge conditions all exist as described. Step 5's `gh api` PATCH is the same command the manager's retry uses.
- Criteria are observable as prose-reading checks. Existing tests: no test under tests/, bot/tests or scripts reads these agent prompts, and drive-loop.sh reads only `reports/*-rca.md`, so the `pr-<n>-stale-body-<k>.md` name collides with nothing.
- Overlap: ENG-033 edits the same step 4 sentences and is declared. ENG-031's step 3 and step 4 edits are declared and read as the base. No other open ticket removes this prose.
- Invariants: nothing added calls `gh pr create`, `ready` or `merge`. The Auto-merge condition tightens qualification only. Risk `high` matches (Batch gate and Auto-merge are control loops).
- Open questions: none. On merge: `none`. Docs grep is stated, and README.md and docs/guide.md list no conditions.

## Notes (non-blocking)

- The stale-body file is a new kind of file in `reports/`, not a REPO.md field or a changed state format, so no migration is needed. If the implementer thinks otherwise, they should raise it at review rather than add one.
- Rebases after the non-fast-forward stop can move a pushed head again. Step 4 already covers those heads, and the body's risk was written for the same diff, so this is out of scope.
- ENG-033 is still `needs_spec`. If its wording for the step 4 clause changes, this ticket's step 4 hunk follows ENG-033's final text.
