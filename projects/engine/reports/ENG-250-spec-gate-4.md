# ENG-250 spec-gate report (4)

Base `origin/main`. Depends-on ENG-246 is not integrated (`scripts/state.py` is absent at origin/main); I read its API from its ticket, and `batch.py`'s use of `graph`, `deps`, `checkpoint`, `recorded_head` and `update_checkpoint` matches it. `ticket-lint.py` exited 0 with only warnings: sibling-overlap on `commands/manage.md`, `docs/guide.md` and others (hub file, see Notes), and review-only on criteria 80 and 81, both on prose and fine as reviewer-confirmed.

Re-spec 1 closed the four gaps of report 2: the skip plus base-only case, `dep-open` for a same-head dependency above a member, the `--synced`/`--stopped` hand-off check in code, and the Mode `run` step 5 sentence. I checked the doc sites against origin/main. They exist: manage.md lines ~889, ~1058, ~1290, 1595-1660 and 1812-1822, `agents/tech-lead.md` lines 3, 120 and 135, the `docs/guide.md` BATCH row, and `commands/upgrade.md` line 60. No test pins this prose (only `test_load_budget.py` and the hub-file tests touch manage.md). The `--synced` flag is added to CONTEXT.md under On merge, so item 5 is met.

## Notes

- `commands/manage.md` is a hub file, so the sibling-overlap warnings with ENG-248, ENG-249, ENG-252 to ENG-255 are accepted. ENG-247 is a different case (gap 1).
- `Scratch.stub_gh` prints one fixed stdout and records no arguments. The ticket already says the implementer writes a test-local recording stub.
- `commands/init.md` has no base-group script list that mentions `batch-risk.sh`, so the conditional there stays a no-op.

## Spec gaps

- Scope manage.md sites (steps 2 to 4 sentences) and item 14 - ENG-247 (Depends on: none) rewrites Batch gate steps 2, 3 and 4 into routing tables, and ENG-250 edits individual sentences in the same steps ("step 1 decides update", "`trim` members (step 1 Risk)", the base-only sentences, "the replay guard (step 1)", "A base-only branch is not pushed and is not synced here"). Whichever lands second rewrites or conflicts with the other, so ENG-250's sentence edits are throwaway work or are lost. Proposed fix: add ENG-247 to ENG-250's Depends on, so the step 2 to 4 edits are made on the rewritten tables, or move those sentence edits into ENG-247 and leave ENG-250 step 1, Recorded PR head and the non-step sites.
- Scope "Unavoidably prose" paragraph and criterion 80 (item 16, high risk) - three hand-offs stay reviewer-read: `order` before the syncs and `members` after the last one (so `members` reads post-sync tips), the `checkpoint.json` re-read after `order`, and naming an id `--synced` only when its own-commit check actually passed. A wrong call pushes a task whose sync changed its own commits, and a push is not undone by a revert. No test fails when the prose breaks any of them, and tech-lead has no waiver for an untested hotspot. The ticket calls them "unavoidable" because the sync runs outside the script, but the own-commit check is a deterministic computation over refs (the ordered patch-ids of `origin/<branch>..<branch>` before and after), so it can move into code. Proposed fix: have `batch.py` own the check. For example, add a sub-command, or have `order` record each sync id's pre-call own-commit list in a run-state file and have `members` recompute the list from the post-sync checkout and treat a mismatch as `leave <id> stopped`. Then `--synced` is checked by code and a test fails when a changed-commit sync is named synced. If the owner prefers prose, the ticket must say why a test cannot cover the post-sync tip and checkpoint-order cases, and which test covers each.
- Scope (docs) - `design/M6.md` `scripts/batch.py` Contracts (the `members` signature `[--stopped <id>]...`, and the sample output with no `skip` line for an unchanged bottom task) become untrue: this ticket adds `--synced`, the exit-2 hand-off check, and a `skip` plus `base-only` pair. Scope lists no edit to the design doc, and ENG-253 names it too. Proposed fix: add `design/M6.md` to Scope with the statement to fix (the `members` usage line and the sample stack when its bottom task is `tested`). [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=1
