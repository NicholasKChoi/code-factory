# ENG-331 ticket report

File: `projects/engine/tickets/ENG-331-answer-log-record-answer-rate.md`

Feature, component bot, Milestone M8, risk high, about 300 lines of business logic, no dependencies. The ticket covers M8.2. It adds `board.record_answer`, `item_class`, `CLASSES`, `AUTO_CLASSES` and `LOG_NAME` to `bot/board.py`, and the log append happens under the board lock. `Sync.handle` and the `board.py answer` CLI now go through `record_answer`. `scripts/answers.py commit` now commits the log. `scripts/answer-log.py` is new with `rate` and `propose`. `retro-gather.py` gains the `answers` source. `agents/retro.md` gains the Metrics table and the opt-in rule. Criteria give one test per `matched` case, no line for `unchanged` or `gone`, an unwritable log keeping the answer, and the rate, propose and retro-gather cases.

Diagram: one Mermaid flowchart, because the change crosses the bot, the CLI and the scripts.

Open questions: none.

## Decisions to check
- **`propose` subcommand (not in the outline):** I added `answer-log.py propose`, which prints the classes whose rate is at least 90 over at least 10 answers. A high-risk ticket may not leave a threshold decision in prompt prose, so the rule now sits in code a test runs. The retro prose only calls it.
- **Shared pick test:** `answers.label` lives in `scripts/answers.py`, which imports `bot/`. The ticket therefore tells the implementer to put the pick test where `board.py` can reach it without a circular import.
- **No migration or template change:** the log is created on first append and nothing existing reads it.
- **`digest` field:** the field is not on the board yet (ENG-332), so `item_class` reads it with `fields.get`.
- **Lint warning `sibling-overlap` with ENG-332:** it stands. ENG-332 edits `bot/board.py` in `check_fields` and `FIELD_ORDER`, and this ticket edits `set_answer`'s neighbours. The design calls the conflict mechanical, so I set no dependency.
- **Lint warning `review-only` (line 64):** it stands. That criterion is on `agents/retro.md` prose, which no test can run.

No lint errors remain.

## Out-of-scope findings
- none

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-331-answer-log-record-answer-rate.md
risk: high
questions: 0
