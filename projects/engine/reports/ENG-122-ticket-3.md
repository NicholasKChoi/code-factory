# ENG-122 ticket re-spec (report 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-122-drive-pass-foreground-agents.md

## Summary

ENG-122 "A drive pass launches every agent in the foreground and the loop flags a pass that leaves one running" (Bug, commands, Milestone none, Risk now high, about 80 LOC, Depends on none, GitHub issue #179). Re-spec 1 folds in both blocking gaps from reports/ENG-122-spec-gate-2.md:

- Gap 1 (Risk): set to `high` (the change alters `changed` in the drive-loop pass loop, a core control loop).
- Gap 2 (untested hotspots), each now a Scope rule plus a `(respec 1)` criterion naming a test in `tests/acceptance/test_drive_loop.py`:
  - (a) the forced `changed=yes` is set before the `changed == no && forced == yes` skip branch; an unfinished-agent pass with a forced pick and no file movement logs no skipped-pick line and the loop continues.
  - (b) a failed pass (error result or no result) keeps today's retry, stop, exit status, and rerun-marker outcome; the forced change applies to ok passes only, and a stream with no `result` event gets no line.
  - (c) every pass unfinished stops at the `CODE_FACTORY_DRIVE_MAX` cap with exit 0 and the cap line.
  - (d) completion is matched by `tool_use_id`: the test completes only the second-launched agent and expects count 1 naming the first; a repeated notification for one id counts once.
- Non-blocking notes folded in: Unverified assumptions now records that the `<tool-use-id>` sits in JSON-escaped user-message text and may repeat; the `issue:` line carries the count as a decimal number (no wording quoted); Scope notes the `pipelines/milestone.md` scanner runs in the interactive first run and stays; Scope adds the `drive-loop.sh` header comment as a doc made untrue.

Diagrams: the existing component flowchart, plus a new read/act/record flowchart of the drive-loop pass loop marking the added step (triggered by the core control loop change).

Open questions: none. Overlap with other tickets: none found (spec-gate 2 also found none).

Lint: `ticket-lint.py --graph --spec origin/main` clean (exit 0, no errors or warnings). Spec-gate items 1-15 self-check skipped: Risk is high, spec-gate runs on it.

Manager action: TASK-GRAPH row for ENG-122 still shows its prior risk column; the ticket's Risk is now `high`. Route the ticket to spec-gate again.
