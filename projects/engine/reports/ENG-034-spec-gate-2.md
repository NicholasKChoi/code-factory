# ENG-034 spec gate 2

**Verdict: NEEDS_SPEC**

Read at origin/main: agents/tech-lead.md (steps 3-6, Blockers found, Report back, description), commands/manage.md (Run log, Batch gate step 4, Recorded PR head, Auto-merge), INVARIANTS.md, TASK-GRAPH.md, tests/ and bot/tests (no test asserts these prompts).

Gaps 1-5 from gate 1 are closed: failure marker (`needs-you:` line), retry path (manager PATCH), criterion wording, description left unchanged, and the manage.md hunk widened to step 4's non-fast-forward sentences. Grounding, invariants, risk, diagram, On merge, docs grep (only tech-lead step 3 and manage.md step 4 state the stop) and the unverified-assumptions field hold.

## Gaps

1. **Scope (manage.md hunk) / criteria 5-6 - the "open `needs-you:` line" does not survive the run log's lifetime.** The run log is per mode run: manage.md "Run log" resumes the latest log only when it has no `ended` line, otherwise creates a new one. A `needs-you:` line written in one `run`/`drive` pass is in a log that ends with that pass. The next pass's manager starts a fresh log, has no memory of the failed rewrite, never retries ("each time it next enters the Batch gate"), and Auto-merge, babysit GREEN, or a later pass can merge the PR on the stale Merge risk. Existing `needs-you:` lines are fine for owner questions because those live on the board or in the summary; here the line is the only record. The implementer would have to invent persistence. Fix: make the saved body file the durable marker. Name it per PR (for example `$PROJECT_DIR/reports/pr-<n>-body-<n>.md` per the Reports rules) and state that the manager, at the start of Batch gate and before any Auto-merge, treats each such file whose PR is still open and whose body was not since rewritten as an open stale-body item (it cannot qualify; retry its PATCH). It closes, and the manager deletes or marks the file, on a successful retry or when a tech-lead run pushes an update to that PR. Alternatively require the manager to re-log the `needs-you:` line from the prior run log at mode start. Either way, state the carry-over mechanism and make criteria 5 and 6 assert it across a new run log.
2. **Scope - "each time it next enters the Batch gate" is not guaranteed to occur before Auto-merge.** Babysit GREEN merges "if it qualifies under Auto-merge" without passing through the Batch gate. With the marker from gap 1 this is closed by Auto-merge's existing condition, but the ticket should say the retry also runs when babysit or Auto-merge considers the PR (or accept that a PR with an open marker simply waits under Needs you until the next Batch gate, and say so). Minor, folds into gap 1's fix.

## Notes

- The saved-file name: common.md Reports names files `<id>-<agent>-<n>.md`; say what `<id>` is for a PR-scoped file (`pr-<number>` is allowed there) so two failures do not collide.
- LOC estimate of 30 will grow slightly with the carry-over rule; still well under 400.
