# ENG-226 ticket (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-226-bot-drive-end-post.md

## Summary

ENG-226, "The bot posts a drive's end to the owner on Discord". Component bot, Milestone M5, Risk high, about 250 business-logic lines. Depends on ENG-225 and ENG-223. This re-spec folds in both spec gaps from spec-gate round 4 and its two notes:

- **Pause gap**: I checked ENG-225's class rule. A `paused until` line followed only by pass lines stays class `pause` while the end is `running`, and `notify` is false for `running` with any other class. Scope now:
  - takes the pause time from `End.reason` (the last `paused until` line), so the sweep no longer re-reads the log;
  - says a `running` log whose class is not `pause` posts nothing even when `pauses` grew, and still records the new count.

  Criterion 3 drops the "class no longer `pause`" clause. It adds the pause-then-pass-then-sweep case (posts once, with that pause's time) and the non-`pause` running log that posts nothing.
- **Design gap**: a new Scope subsection, "Design follow-up (respec 2)", says the manager updates the M5 design before the ticket starts:
  - the Contracts row's `drive_end_sweep(project, board, transport, started, record)` signature;
  - the record shape with `interrupted`, in "Notice record and message" and in the state example;
  - the start-time baseline in sweep step 1.
- **Note on criterion 97 (now the guide criterion)**: reworded to the rows and section Scope names: the `run.py` and `discord_transport.py` module-table rows, and the "Answering questions from Discord" section.
- **Note on criterion 95 (now the start-up criterion)**: dropped "which the implementer lists".

Changed criteria are tagged `(respec 2)`, and a `## Re-spec 2 - 2026-12-13` section is appended. The pattern search found no other "class no longer pause" or "re-read the log" wording left in the ticket.

Diagrams: the existing read/act/record flowchart. It is unchanged, because the post decision already gates on `notify`.

Open questions: none.

## Manager action

Edit the design file `$PROJECT_DIR/design/M5.md` as the ticket's "Design follow-up (respec 2)" subsection states, before the ticket starts:
- Contracts row for `bot/run.py`;
- "Notice record and message" record shape and step 1;
- the `drive-notices.json` example.

I did not edit the design; this role writes only the ticket.

## Overlap and lint

ticket-lint `--spec` reports no errors. The warnings still standing:

- **Seven sibling-overlap warnings**:
  - ENG-224, ENG-227, ENG-228 and ENG-231 on `docs/guide.md`;
  - ENG-227 on `bot/board.py`, `lock.sh` and `scripts/drive-end.py`.

  This re-spec added none of them. ENG-226 only reads `bot/board.py`, `lock.sh` and `scripts/drive-end.py`. ENG-227 already depends on ENG-225, which owns `scripts/drive-end.py`. On `docs/guide.md`, ENG-226 edits two module-table rows and adds a paragraph to "Answering questions from Discord". ENG-224 and ENG-231 also edit paragraphs in that section, but different ones. This is a doc-only text overlap that rebases cleanly, and spec-gate round 4 judged it not real. If the manager wants it serialized anyway, ENG-226 can depend on ENG-224.
- **One review-only warning on the guide criterion**: that criterion covers doc text no test can run, so it keeps its review-checked form.

Self-check items 1-15 and 17: skipped. The ticket is `high`, so spec-gate runs that check.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-226-bot-drive-end-post.md
risk: high
questions: 0
