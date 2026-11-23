# ENG-144 ticket report 5 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-144-fold-mechanical-spec-gaps-in-one-pass.md

## Summary

ENG-144 "Close small mechanical spec gaps in one pass" (Chore, component prompts, Risk standard, about 50 prose lines, no dependencies). This re-spec closes the one mechanical gap in `reports/ENG-144-spec-gate-4.md`. The Scope line "Search ... and update each" is gone. Scope now lists each site directly, all checked at origin/main:
- **Sites to edit:**
  - `agents/ticket.md` Lint: the sentence "A `standard` or `high` ticket skips this; spec-gate runs on it." gets reworded. Those tickets skip the rest of the self-check but still list sites for items 2, 11 and 17.
  - `commands/manage.md` Owner answers, Affects one ticket: both model statements defer to the Risk and model choice `ticket` row. These are the bullet's own "on `sonnet`: it transcribes a decided answer" and the sub-bullet's "on `opus`: it resolves gate findings".
- **Decided:**
  - `agents/ticket.md` Report back gets no new line. The sites live in Scope, and a `low` ticket's self-check list already records items 2, 11 and 17.
  - The Re-spec route SendMessage sentence needs no edit, because it already reads its model from Risk and model choice.
- **Checked, no edit needed:** the Spec check paragraph, the Gate order row, lean mode, `commands/upgrade.md`, the `agents/spec-gate.md` frontmatter, and the `docs/guide.md` spec-gate passages.

Criterion 6 is now a property, tagged `(respec 2)`: no prompt or doc in those directories says a `standard` or `high` ticket agent runs none of spec-gate's items, states the gap format without the `mechanical` mark, or names a re-spec model that differs from the row. The other criteria are unchanged. `## Re-spec 2 - 2026-11-22` is appended.

## Diagrams

None. The ticket changes prompt wording only, so no diagram is required.

## Open questions

None.

## Overlap

None found.

## Lint

The ticket is `standard` risk, so the self-check is skipped and spec-gate runs on it. `ticket-lint.py --spec` against origin/main ran clean (exit 0, no warnings).
