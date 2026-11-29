# ENG-174 ticket report 1: board answer log

No ticket written. The item adds new behavior with Milestone `none`, so it is not a Chore and not a standalone ticket.

Launch Type: Chore. Written Type: none. The Scope that forces this:
- A new durable state file under `$PROJECT_DIR`, appended whenever an answered item is deleted.
- A new retro Metrics row, the recommendation acceptance rate. The retro report is owner-visible.
- Milestone `none` plus new behavior has no fitting Type (a Feature needs a milestone), so it needs a design decision before a ticket.

## What I found (origin/main)

- Answers are lost at one choke point. `bot/board.py` `delete` (the `delete <id>` command) drops an item and its `### Answer`. The manager calls it after routing (`commands/manage.md`, Owner answers and the start-of-mode `$B list` step).
- `bot/board.py` `set_answer` stores the answer text. It also stores `answered: <UTC time> <source>` in the item fields.
- A Discord button press is stored as `"<letter>) <option text>"`. `bot/sync.py` `Sync.handle` rewrites it from `Answer.option` via `options(item)`.
- A typed reply, or a chat answer recorded by the manager (`$B answer <id> chat`), is free text. Nothing records whether an answer matched `recommendation`.
- The retro (`agents/retro.md`, Gather and Metrics) reads tickets, PR comments, reports, graph history, prior retros, and cost. It has no reader for owner answers. `pipelines/retro.md` mines through that agent only.
- `QUESTIONS.md` is edited in place and removed with its answered items. The state commit that would capture it is not specified.

## Design decisions the ticket needs

1. **Where the log lives.** Candidates are `$PROJECT_DIR/ANSWERS.jsonl` or a markdown table, appended inside `board.py delete`. Doing it under the board lock keeps it atomic with the delete and avoids a second manager step.
   - A new file in the project layout trips INVARIANTS "State upgrades are never skipped". That means a migration `013-*` plus a `templates/REPO.md` `stateVersion: 13` bump (CLAUDE.md, and `commands/upgrade.md` Writing a migration).
   - Open point: whether a lazily created file needs a migration at all. The invariant's wording says yes.
2. **What counts as a match.** Today only buttons carry an option letter. Typed and chat answers are free text.
   - Proposed rule for the designer to confirm: an answer whose first line matches `<letter>) ...` of a listed option is that option. Anything else is free-form and counts as not matched. A missing `recommendation` is `n/a`.
   - Whether the bot should also persist `Answer.option` is an alternative to inferring the letter from text.
3. **Which deletes log.** Only answered items, or also items deleted unanswered (obsolete)? Proposal: answered only.
4. **Record fields.** Question id, kind, `answered` time and source, picked letter or `free`, recommended letter, matched flag. The question text is optional.
5. **Retro reader.** A `agents/retro.md` Gather step reads entries in the window, using the entry time. Add a Metrics row for the acceptance rate by kind. Edit `pipelines/retro.md` only if its stage text changes.
6. **Docs.** `templates/QUESTIONS.md` says the manager deletes an answered item. `docs/guide.md` (Answering questions from Discord) may need a line on the log. These are the sites to check.

## Suggested shape once decided

One standalone ticket, Component engine (the bot and script side), about 150 to 250 lines of business logic. It would cover:
- `board.py delete` appending the record, with tests that fail if the answer is not logged before deletion.
- A test that a button answer and a free-form answer produce different match results.
- A test that a delete of an unanswered item writes no record.
- The migration with its acceptance test, in the style of `tests/acceptance/test_pass_driver_migration.py`.
- The retro agent reader and Metrics row.

Risk would be standard. It adds a state file format and touches adjacent invariants: "State upgrades are never skipped", "No owner answer is lost" (`bot/**`), and "Rules agree across agents".

## Overlap with sibling tickets

None found. ENG-175 through ENG-179 touch the research agent, `discovery.sh`, CI time, `drive-loop.sh`, and `agents/ticket.md`. ENG-175 may touch the retro's `Decided so far` reading; check it before the ticket is written.

## Not run

No ticket file, no lint, no scratch checkout.

## Verdict
verdict: NEEDS_DESIGN
