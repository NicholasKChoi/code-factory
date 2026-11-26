# ENG-149 ticket (5): re-spec 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-149-question-bot-only-one-board.md

## Summary

"Let `question-bot.sh start --only` serve one named board for a run". Component scripts, standalone (Milestone none), Risk standard, about 75 business-logic lines (up from 40), no dependencies. ticket-lint `--graph --spec` against origin/main: no errors, no warnings.

The re-spec folds in three things:

- **Owner answer Q153 (A).** While a bot started with `--only` runs, a `start --respect-manual <board>` without `--only` leaves it alone. That is the call every manager pass, `drive`, and `file` make. The rule in detail:
  - It does not stop or restart the bot and makes no systemctl call, even when the bot/ code changed.
  - The manual check still runs first. The board is registered as it is today.
  - When the board is the `--only` board, it prints the normal running line.
  - When the board is a different one, it prints a stdout line starting with the existing `skipped:` prefix. The line names the served board and says that a plain `start` or `stop` ends the run. It exits 0.
- **Saved state.** A record beside `bot.signature` (file name left to the implementer). `stop()` clears it. Any start that serves the registry leaves none behind, including a plain `start` that returns early on a matching sig. A record whose bot is dead is ignored. No migration is needed, because a missing record means no `--only` run.
- **What ends the run.** A plain `start` with or without a board, `start --only` (which replaces it), `forget` (a plain start, or a stop when no board is left), `stop`, and `install-service`.

### Review-4 findings

- **Test findings.** These are now criteria. Each states the case a break must fail on its own:
  - the registry precondition, established before the action
  - the four cases of the replace / repeat / different-board / plain-start criterion
  - the rejected ordering (the refusal ahead of the manual check)
  - each assertion of the service refusal
  - the usage rows that pair `--only` with `--respect-manual`

  The tests also use `subTest` rows.
- **Docs.** The guide sentence and header line saying "one process serves every registered board" are now in a criterion.
- **Prompts.** `commands/manage.md` (Bot bullet), `commands/drive.md` and `commands/file.md` (exit-4 bullets) are now in Scope. Each reads a `skipped:` line as `questionBot: manual`, which is no longer the only meaning. The Invariants field gains "Rules agree across agents" and "Plugin paths stay portable".

### Spec-gate-2 notes

It had no gaps. Its notes are folded in:

- The manual check comes before the service refusal. A manual project with the unit installed skips with exit 0.
- More `docs/guide.md` passages are in Scope: the "without the option" parenthetical, the service paragraph, and the drive-request paragraph.
- The `run.py` table row is unchanged.

## Type: not retyped (needs the manager)

Review-4 gap 1 and the launch prompt ask to change Chore to Feature. That cannot be made lint-clean:

- `templates/ticket.md` says a Feature never has Milestone `none`.
- `scripts/ticket-lint.py` errors with "a Feature names its milestone; bugs and chores are standalone tickets".
- `pipelines/standalone.md` takes only bugs and chores.

I kept `Type: Chore`, so the ticket lints clean and stays on the standalone pipeline. Review's Chore rule (agents/review.md, "Chore") will raise the same NEEDS_SPEC again. The manager must pick one of these:

- (a) A plugin fix that lets a standalone ticket carry an owner-requested addition. Either allow Feature with Milestone none in the template, lint, and standalone pipeline, or relax review's Chore rule for it.
- (b) Move the ticket into a milestone criterion.
- (c) Set `Type: Feature` by hand and accept the lint error.

The change itself is one line in the ticket header.

## Diagrams

A Mermaid state diagram of the bot start states (no bot / registry bot / `--only` bot). It shows every transition the change adds or alters, including the `--respect-manual` self-loop on an `--only` bot.

## Branch work that stands

These parts of tip 2df0e53 stand:

- the `--only` parsing, the `boards_list` selection, and the sig coverage
- the service refusal and where it sits
- the CHANGELOG entry and the guide hunks; both need extending
- `tests/acceptance/test_question_bot_only.py`; it needs the deferral cases and the per-case breaks

New work:

- the saved record and the deferral in `start`
- the header and usage text
- the edits to the three command prompts

## Open questions

none (the owner answered Q153).

## Overlap

None found with open tickets.
