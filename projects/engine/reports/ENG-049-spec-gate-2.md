# ENG-049 spec gate 2

Verdict: READY

All five gaps from gate 1 are closed:
1. Only `retro` (both branches) is covered. `new milestone` is Out of scope and Scope no longer says "any other terminal pick".
2. The candidate set, the evidence sources, the babysit skip, the non-qualifying handling and the Unverified assumptions are all stated.
3. The trigger and candidates are `milestone=none` rows only. `openPRs` is read only for the recorded head.
4. The drive table must cover both `retro` branches.
5. Criteria are restated as checkable manage.md content. The interactive `next` limit is stated.

## Checks (read at origin/main)

- Grounded scope: manage.md `next` step 2 (both `retro` branches), Mode: `drive` table, Backlog intake ("A pick other than `run` gets intake only, not `run`'s reconcile", the terminal-pick bullet), run step 0.1 to 0.4, Auto-merge, Batch gate step 5, `pipelines/retro.md` line 10, `pipelines/milestone.md` line 137 and `docs/guide.md` lines 195 and 335 all exist and match the ticket's quotes.
- Tests: none depend on manage.md pick prose. The ticket correctly says only the loop script is covered.
- Invariants: "Rules agree across agents" and "Merging stays gated" are both listed. The criteria add no new `gh pr ready` or `gh pr merge` path outside Auto-merge.
- Risk `high` is right: it adds a merge caller.
- Step 0 reconcile as specified (0.1 to 0.4, then one intake) skips the standalone and docs ticket-stage that `run` runs after intake. That is intended and consistent.
- Overlap: ENG-048 and ENG-051 also edit manage.md, but neither removes or replaces what this ticket changes. Expect text-level merge conflicts only.
- Diagram present. On merge `none` is valid. No open questions. No Depends-on. Size is prose only, about 60 lines.

## Notes (non-blocking)

- The bounded `ci-wait.sh` limit is left to the implementer to choose and state. `ci-wait.sh` has no timeout of its own (`gh pr checks --watch`), so the implementer must wrap it in `timeout` per common.md Processes. A short bound is sensible, since each drive-loop pass is a fresh session and a pending PR is retried next pass.
- The babysit-skip rule (step 3) only bites in a single-session `drive`. In `drive-loop.sh` every pass is a fresh session, so it never fires there. That is harmless, but the implementer should phrase it as session-scoped.
- Where a babysit GREEN is "logged for that head" should name the run log (`reports/run-*.md`), so the evidence read is unambiguous.
