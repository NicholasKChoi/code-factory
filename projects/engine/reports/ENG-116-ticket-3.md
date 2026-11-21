# ENG-116 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-116-bug-tickets-link-docs.md

## Summary

"Bug tickets link the docs that cover the broken feature". Chore, component pipelines, Risk standard, about 60 LOC (one lint rule plus a `--spec` path check in `scripts/ticket-lint.py`; the rest is prose in `templates/ticket.md`, `agents/ticket.md`, `pipelines/standalone.md`, `pipelines/debug.md`, `pipelines/docs.md`). No dependencies. Nine criteria: missing-`Docs:` warning, `Docs: none` with empty tail warns, `--spec` missing-path error, `--spec` skips headings, phrases, and titles, non-Bug types and the template stay clean, template and agent prose on both Bug paths, the manager filing step plus its pointers, the compile and test suites (both `tests/acceptance` and `bot/tests`), and invariants.

## Spec-gate gaps folded in

1. Invariants: added "Rules agree across agents". Scope names every place that states the rule or launches the agent (`agents/ticket.md`, `pipelines/standalone.md`, `pipelines/debug.md`, `pipelines/docs.md`). It also records that the other Bug-ticket statements (`agents/implementer.md`, `agents/retro.md`, `references/common.md`) cover only the regression test and the gate escape, so none changes.
2. RCA path: the confirmed-RCA bullet also runs the docs search, and `Docs:` is the last line of Context, after the `### Cause / Evidence / Ruled out` subsections. The template says the same.
3. Per the manager's decision: the exact heading is `## Proposed docs item`. `pipelines/standalone.md` `## ticket` is the one place that states the filing step (a `(docs)` BACKLOG.md bullet through manage.md Backlog intake, with its match rule). `pipelines/debug.md` CONFIRMED points at that step. `pipelines/docs.md` Intake lists the new source.
4. The rule is now "`Docs: none` with no non-empty text after `none` warns". The lint does not verify the item.

Notes folded in: the `--spec` check reuses the Scope token filter, and `missing_at` skips headings, spaced tokens, and extension-less titles (new criterion). The template says `Docs:` is not counted in the 1-3 sentences.

## New finding (not in the gate report)

`bot/tests/test_ticket_lint.py` `TicketLintTypeTest.test_valid_types_pass` asserts `(0, "")` for a `Type: Bug` fixture with no `Docs:` line, so the new warning would break it. Scope now carries a rule for this: a Bug fixture that asserts a clean lint keeps its assertion and gains a `Docs:` line. This test is named as an example. The criterion now also runs `python3 -m unittest discover -s bot/tests` (REPO.md `commands.unit`).

## Diagrams

Cross-component flowchart: ticket agent report -> standalone ticket stage / debug CONFIRMED -> BACKLOG.md `(docs)` bullet -> docs pipeline.

## Open questions

none

## Overlap

None found with open tickets.

## Lint

`ticket-lint.py --graph --spec origin/main`: exit 0, no errors or warnings. Spec-gate checklist not self-run: the ticket is `standard`, so spec-gate runs on it.

No scratch checkout was made.
