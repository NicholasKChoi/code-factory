# ENG-030 spec-gate 1

Verdict: NEEDS_SPEC

Read at origin/main: commands/manage.md (Backlog intake, Run log, `next`, `run` step 0, `drive`), pipelines/discovery.md step 4, pipelines/milestone.md, docs/guide.md, README.md. I did not read the main checkout's working tree; I used `git diff` only to see where the owner's uncommitted manage.md hunk sits.

## Gaps

1. Scope / Acceptance 1 - the ticket says intake runs "before the pick" but not where that falls relative to the lock, the reconcile, and a second copy of the rule. An implementer would guess.
   - `next` step 2 picks the mode and step 3 takes the lock under the chosen mode's name. Intake before the pick writes BACKLOG.md, tags, and board items with no lock held. The ticket must say whether intake runs after step 3's lock (and so inside each mode) or under some other guard.
   - Reconcile (merges) is now `run` step 0.1-0.4, with intake right after it. Say whether a non-`run` pick gets reconcile too, or intake only.
   - A `run` pick would hit intake twice (once before the pick, once at step 0), as would a `discover` pick via discovery.md step 4 and a `milestone` stage 0. The count line would then double-report.
   - It does not say whether intake applies to non-drive entry (`next`, named `run`, `milestone <id>`, `debug`) or only to drive passes. The log exists only for `run`, `drive`, and `babysit`.
   - Fix: state one rule. For example: "A pass does intake exactly once, after the lock is taken and before the picked mode's own steps, in a drive pass and in `run`. `run` step 0, discovery step 4, and milestone stage 0 refer to it and do not repeat it. The count line is written once per pass." Name the pipeline files that carry the in-pass copy (discovery.md step 4, milestone.md stage 0) as Scope edits.

2. Scope bullet 4 and Acceptance 5 - "applies without conflict over the owner's uncommitted init/allow edits" cannot be checked. The implementer works in a clone at origin/main and never sees uncommitted owner edits. The owner's manage.md hunk is in Auto-merge, far from the triage text, and may be committed by then. Fix: drop the conflict clause and the Scope bullet. Keep "no hunk outside the triage-related passages."

3. Acceptance 4 - "manager.md" should be `commands/manage.md`. The search criterion is acceptable only because it covers doc wording. Add that it covers discovery.md step 4's "a drive pass leaves them for the next `run`" and pipelines/milestone.md line 14, which currently say triage happens at stage 0 or `run`.

## Notes

- Evidence cites the 18:41 pass; `reports/run-20261115-1841.md` exists, so it is grounded.
- Risk standard is fine: manage.md is not in `criticalPaths`.
- Invariants "Rules agree across agents" and "Merging stays gated" are correctly named. Plugin-paths-portable is also adjacent: new prose must use `${CLAUDE_PLUGIN_ROOT}`.
- Diagram is present and fits. `On merge: none` and `Unverified assumptions: none` are fine. No Depends-on.
- No tests reference triage prose (grep of tests, bot, scripts found only a docstring in bot/intake.py that stays true).
- Acceptance 2: leave the exact count-line format to the implementer, as the ticket does, but require it to name the count and the action.
