# ENG-226 ticket 9 (re-spec 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-226-bot-drive-end-post.md

## Summary

"The bot posts a drive's end to the owner on Discord" (bot, high risk, about 260 business-logic lines, depends on ENG-225 and ENG-223, both integrated). This re-spec folds in review 8's spec gap and finding 2.

**The interrupted-log case.** I chose a fix in the bot only, the least invasive option, and left `scripts/drive-end.py` and its `end` rule alone. It has two rules:
- **Sticky `interrupted`:** once recorded true, `interrupted` stays true until the log reads `ended`. A later `running` read never clears it, so a crashed log posts once however many drives follow it.
- **Superseded logs:** a project runs one drive at a time, each drive creates its log after taking the project lock, and log names sort in start order. So a log followed by a newer `drive-*.md` in the project cannot belong to the live drive. If such a log reads `running`, it posts nothing and is recorded `interrupted: true`, in both rule 1 (the start-time baseline) and rule 2.

This covers both the repost after every later drive and the restart-during-drive case. That includes the boot drive that `start_up` launches before the first sweep: in the window before the new drive writes its log, the old log reads `running` and is the newest, so it is recorded with `interrupted` false. On the next sweep, once the new log exists, it is superseded and recorded silently.

The newest log reading `running` is not superseded, so a drive that is live across a bot restart still posts its own later crash. The accepted loss is stated in Scope, the same kind as the design's slow-`ended` row: a drive that crashes and is followed by a newer drive before any sweep reads it `interrupted` gets no notice.

**Design rows changed.** "Notice record and message" steps 1 and 2 change, and the Behavior rules table gets two new sweep rows. The `drive_end_sweep` signature, the record shape, and the drive-end `end` rule do not change. The ticket's "Design follow-up" now lists these edits, and the manager applies them to `design/M5.md` before the ticket resumes (the ticket author writes only the ticket).

**New criterion (respec 3).** It covers three cases:
- An interrupted log that reads `running` under another drive's lock, then `interrupted` again, posts once in total.
- A superseded log posts nothing. This covers both the before-start and the after-start baseline.
- The project's newest log reading `running` at bot start posts once when it later reads `interrupted`.

**Guide fix.** Scope names the two false parts of the tip's "It stays silent when" sentence:
- A `stop` or `cap` end posts even with nothing new on the board.
- A usage-limit pause posts.

Scope also lists the true parts to keep and adds the superseded-log silence. The guide criterion (respec 3) checks for no contradiction and leaves the wording to the implementer, as the Write rules require. Review 8's replacement sentence fits, once the superseded clause is added. The `drive_end_sweep` docstring must state the two new rules.

**Other changes.**
- The ENG-225 contract note now says "integrated".
- The LOC estimate goes from 250 to 260.
- The diagram gains the superseded decision node.
- I added `## Re-spec 3 - 2026-12-17`.

**What still stands on the branch.** Branch work at 1883f12 stands. What changes:
- `state_of` and the superseded check in `drive_end_sweep`;
- one new acceptance case;
- the docstring;
- the guide sentence.

**Not adopted.** Review 8's non-blocking note: a log that stays `interrupted` is still summarized every sweep, because the design's slow-`ended` row needs it. I left this unchanged to keep the re-spec small.

## Diagrams

Kept the read/act/record flowchart and added the superseded-log decision (no post, `interrupted` true) and the sticky-`interrupted` record step.

## Lint

`ticket-lint.py --graph --spec` printed no errors. The warnings that stand:
- `sibling-overlap` with ENG-227 (`bot/board.py`, `lock.sh`, `scripts/drive-end.py`), ENG-237 (`scripts/drive-loop.sh`), and ENG-228/ENG-237/ENG-227 (`docs/guide.md`). ENG-226 only reads and names `bot/board.py`, `lock.sh`, `drive-end.py` and `drive-loop.sh`; it edits none of them. `docs/guide.md` is a REPO.md `hubFiles` entry, so no dependency is added.
- `review-only` on the guide criterion: it is doc text no test can run, so the review-checked form is allowed.

The self-check of spec-gate items is skipped (high risk; spec-gate runs it). Searches: `interrupted` over `docs/`, `README.md`, `bot/`, `agents/`, `commands/`, `references/` and `pipelines/` at the branch tip. The only statements this change affects are the guide paragraph and the `drive_end_sweep` docstring, both now in Scope. The `bot/run.py` module docstring ("was interrupted") stays true.

## Open questions

None.

## Overlap

None beyond the lint warnings above.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-226-bot-drive-end-post.md
risk: high
questions: 0
