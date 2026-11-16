# ENG-059 research 1 (depth: frame)

Question: keep the bot-boot drive pass as a Chore with the owner's approval of the behavior change, or move it to a milestone as a Feature, or drop it?

Source: review 1 (reports/ENG-059-review-1.md), as relayed by the manager. Not independently verified at frame depth.

## Board item draft

## Q?: Keep "bot start runs a drive pass per project" as a small standalone change? Yes: it merges after a quick re-review
kind: decision
blocks: ENG-059
options: A) Keep as standalone, you approve it: fastest, only a quick re-review left | B) Make it part of a milestone: slower, needs a milestone and plan row first | C) Drop it: bot start stays as today, built work is discarded
recommendation: A: you already accepted the cost in the ticket, and the backlog item was your own "standalone chore"
research: reports/ENG-059-research-1.md

Only you can approve a change in what the bot does on its own, and the paid runs it starts. The work is built and reviewed clean apart from how it is classified. The review flagged that standalone tickets may not change behavior you see, and this one does. Retyping it as a feature is not allowed without a milestone.
- Every bot start launches one headless drive pass per project that opted in. Each pass costs money.
- Each start writes a "bot boot" line to the drive log.
- This also happens after automatic restarts caused by plugin updates, so cost can recur without you starting anything.

### Answer

## Notes for the manager
- Fill `blocks` with ENG-059 (board.py glosses the title).
- Branch eng-059-bot-start-drive-at-boot, tip 6077767.
- On A, record the owner's approval in the ticket and request a delta re-review. On B, needs a milestone and graph row first. On C, close the ticket and delete the branch.
