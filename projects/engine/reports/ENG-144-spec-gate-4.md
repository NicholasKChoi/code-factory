# ENG-144 spec-gate report 4

**Verdict**: NEEDS_SPEC

ticket-lint --spec ran clean (no errors or warnings). Checked at origin/main.

## Report 2 gaps: all three closed

1. Risk coverage: Scope and criterion 1 now both say every risk, `low` included.
2. `agents/ticket.md` Re-spec step 2 edit for the `mechanical` path: added to Scope, with a criterion.
3. Sonnet condition: one condition in the Risk and model choice `ticket` row, replacing "a gate's own wording fixes", with Owner answers and Re-spec route deferring to it.

## Gaps

1. **Scope, Docs and statements bullet (sites not listed) - mechanical.**
   The bullet says "Search `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` for other statements ... and update each". This is the "search and fix each" Scope line the ticket itself bans (item 11). The search is cheap, and an implementer who skips it leaves stale text. Sites at origin/main:
   - `agents/ticket.md` Lint, last sentence of the first paragraph: "A `standard` or `high` ticket skips this; spec-gate runs on it." It contradicts the new every-risk listing for items 2, 11 and 17. Scope names only "Lint" generally.
   - `agents/ticket.md` Report back: it has no line for the listing. Say whether it is wanted.
   - `commands/manage.md` Owner answers, first "Affects one ticket" bullet: "on `sonnet`: it transcribes a decided answer". It is a second model statement beside the row. State that it defers to the row too, or that it is left because it is consistent. Criterion 5 says the condition is defined once.
   - `commands/manage.md` Re-spec route, the sentence that matches the re-spec's model to the agent's model for SendMessage continuation. It reads the model from Risk and model choice, so it needs no edit. Say so.
   - Checked and no edit needed: `commands/manage.md` Spec check paragraph ("A `low` ticket was checked against spec-gate's list by its own ticket agent"), the Gate order table row, lean mode ("A re-spec on `opus` is deferred"), `commands/upgrade.md` line 64, `agents/spec-gate.md` frontmatter description, and `docs/guide.md` lines 206 to 220 and 280. None states the gap format or the re-spec model.

   Fix: replace the delegating sentence with the site list above (the ones that need an edit and the checked-no-edit ones, so the implementer does not re-search). Reword criterion 6 as a property: no prompt in those directories says a `standard` or `high` ticket agent runs none of spec-gate's items, or names a re-spec model for gate gaps that differs from the Risk and model choice row.

## Notes

- Items 1, 3 to 10 and 12 to 17 hold. Risk `standard` is right: prompt text only, and no `criticalPaths` file is touched. The `mechanical` classification is a judgment in spec-gate prose. A misclassified gap only moves a re-spec from opus to sonnet, and the re-gate still runs, so that is acceptable.
- Open questions are none, and the Decisions agree.
