# Discovery: standalone, 2026-11-29 (run 2)

Window: last SHA a15e37b, watermarks ci=46223038873, issue=241, alerts=none.

## Checked

- CI on main (30 runs): all success, none after the ci watermark failed. New highest run id 46314153609. No items.
- Dependabot alerts: 403, disabled for the repo. Skipped. alerts stays none.
- Outdated dependencies, new debt, lint drift: not run this pass (no new items expected; focus was the uncovered issues).
- Issues: `discovery.sh uncovered` printed 259 to 264 (exit 0). All six are authored by `NicholasKChoi`, the repo owner (write access, the author is not a bot). Their text is direction. Each was checked against BACKLOG.md, tickets, and TASK-GRAPH: none is covered. #260 is a follow-up to the merged mutation-items work (ENG-162), not a duplicate.

## Items

1. GitHub issue #259: a drive clears the milestone-close retro handoff while the retro is still due; also `retro.stateSha` in a checkpoint makes `retro-gather.sh` exit 1
   - Pipeline: standalone bug, Priority high, confidence high.
   - Evidence: `commands/manage.md` handoff clearing ("once its condition clears (the retro ran ...)") and the retro triggers at ~:994 and ~:1000 compare dates only. `scripts/retro-gather.sh:129` rejects any key but `lastRun` and `sha`. Game-mvp runs `run-20261129-123230.md` and `-123320.md` show Q56 deleted and M5 picked with M4 never retro'd. Issue gives a plain fix and acceptance.
   - Why: a milestone closes with no retro, silently.
2. GitHub issue #260: mutation record goes stale when a test file changes after it is taken (`mutation-items.sh` `at` line, `agents/implementer.md`, `scripts/verdict.py`, `agents/review.md`)
   - Pipeline: standalone bug, Priority high, confidence standard (script output and verdict rules change; the writer proposes edits, the pipeline is a judgment between bug and milestone).
   - Evidence: three game-mvp rework cycles (SCH-046, SCH-052, SCH-045 review reports).
   - Why: each stale record cost one review and one implementer cycle.
3. GitHub issue #261: tag a backlog item `(standalone chore)` only under the ticket agent's Chore test (`commands/manage.md` Triage, `agents/discovery.md`, `agents/retro.md`)
   - Pipeline: standalone chore, Priority medium, confidence standard (prompt-only edits, but `discovery.md` and Triage wording is read by the owner via recommendations).
   - Evidence: three mis-tagged items in game-mvp, two extra owner questions (Q48, Q53).
   - Why: a looser tag costs a ticket run and an owner question each time.
4. GitHub issue #264: acceptance-test must never skip or branch a spec on an env var the harness config can set (`agents/acceptance-test.md` Write, `agents/suite.md`)
   - Pipeline: standalone chore, Priority medium, confidence standard.
   - Evidence: SCH-051/053/054 acceptance reports; 10 of 16 pack tests skipped; SCH-054 Rework 1, SCH-055 Re-spec 2, Q54.
   - Why: a skip reads as a pass and hid a defect until review.
5. GitHub issue #262: `ticket-lint.py` warns `sibling-overlap` when two open sibling tickets name the same file and neither depends on the other (also `agents/ticket.md` Depends-on rule)
   - Pipeline: standalone bug, Priority medium, confidence standard (new lint rule; could be milestone-sized).
   - Evidence: SCH-041/043 (Q39, 41 min) and SCH-054/055 (Q54, about 19 h).
   - Why: parallel siblings conflicted twice and the conflict went to the owner both times.

## Cut by maxItems=5 (comes back next run)

- GitHub issue #263: `ticket-lint.py` `review-only` message and `agents/ticket.md`: data in a source file is runnable, so a closed-set completeness criterion is not review-only. Standalone chore, Priority low, confidence standard. Evidence: SCH-053 and SCH-054 re-specs. Cut, so the `issue` watermark stops below it.

## Not work

None of the six.

## Watermarks

- ci=46314153609
- issue=262 (one below the cut #263)
- alerts=none (403, disabled)
