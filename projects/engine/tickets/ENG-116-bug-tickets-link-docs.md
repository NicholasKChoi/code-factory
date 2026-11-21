# ENG-116: Bug tickets link the docs that cover the broken feature

- **Type**: Chore
- **Component**: pipelines
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**`, `pipelines/**` match `agents/ticket.md`, `pipelines/standalone.md`, `pipelines/debug.md`, `pipelines/docs.md`: the `Docs:` rule and the proposed-docs-item handoff must read the same in the ticket agent and every pipeline that launches it or lists who files `(docs)` items); State upgrades are never skipped (`templates/**` path matches `templates/ticket.md`; it is read by agents, not copied into any state dir, and a `(docs)` BACKLOG.md bullet is an existing format, so no migration)
- **Unverified assumptions**: none
- **LOC estimate**: 60 (`scripts/ticket-lint.py` one new rule in `lint` plus a path check in `spec_checks`; the rest is template, agent, and pipeline prose)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Bug tickets must link the docs section(s) covering the broken feature" (owner via session, 2026-11-21)

## Context

A bug fix that does not know what the docs say about the feature cannot tell whether the docs or the code is wrong, and a missing doc stays missing. Today `agents/ticket.md` and `templates/ticket.md` ask a Bug ticket for a root cause and a regression test but never for the docs covering the feature, `scripts/ticket-lint.py` checks nothing about it, and no pipeline files a docs item when a bug shows a doc is missing. This is factory tooling: it changes no behavior the factory's users see in the product, only what a Bug ticket must carry, one lint warning, and one more source of `(docs)` BACKLOG.md items.

## Scope

- `templates/ticket.md`: a Bug's Context ends with a `Docs:` line, the last line of Context, after any `### Cause (from the RCA)`, `### Evidence`, or `### Ruled out` subsection. Its value is either doc references, each doc path its own backticked token (optionally followed by the section heading), for each section that covers the broken feature; or `none` followed by the docs item for the missing doc (the title of the proposed `(docs)` BACKLOG.md item, or an existing Docs ticket id). The template's guidance says Feature, Chore, and Docs tickets omit it, and that the `Docs:` line does not count toward Context's 1-3 sentences.
- `agents/ticket.md`, both Bug paths (respec 1):
  - Explore first, the root-causing bullet: find the docs section(s) covering the broken feature (grep `docs/`, `README.md`, and the milestone design for the feature's names), read them while root-causing so Context can say whether the docs match the intended behavior, and record them on the `Docs:` line.
  - The confirmed-RCA bullet: the RCA settles the cause but not the docs, so this path runs the same docs search and writes the `Docs:` line after the copied RCA subsections, as the last line of Context.
  - When no doc covers the feature: write `Docs: none` followed by the proposed item's title, and put the proposal in the report under the heading `## Proposed docs item` (exact heading; the pipelines below read it): the title, the code it would describe by `file:symbol`, and the claim the doc must add. The ticket agent writes only the ticket file and the report; it never edits BACKLOG.md.
  - Re-spec mode: a re-spec of a Bug keeps the `Docs:` line current, and reports `## Proposed docs item` when it newly writes `Docs: none`.
  - Report back: lists `## Proposed docs item` as part of the report for a Bug with `Docs: none`.
- `pipelines/standalone.md` `## ticket` (respec 1): after a ticket agent returns for a Bug ticket, the manager files each `## Proposed docs item` in its report as a `(docs)`-tagged BACKLOG.md bullet per `commands/manage.md` Backlog intake (its match rule applies, so a proposal matching an open item files nothing), carrying the proposal's title, `file:symbol`, and claim. This is the one statement of the filing step; it covers every launch of the ticket agent on a Bug ticket, including the debug CONFIRMED launch and a re-spec.
- `pipelines/debug.md`, the CONFIRMED verdict step (respec 1): it launches the ticket agent itself, so it points at the standalone `## ticket` filing step for the returned report instead of restating it.
- `pipelines/docs.md` Intake (respec 1): the list of who files `(docs)` items gains the ticket agent's proposed docs item from a Bug ticket, filed by the standalone ticket stage.
- Other statements of what a Bug ticket carries (respec 1): the search of `agents/`, `commands/`, `pipelines/`, and `references/` found Bug-ticket statements only about the regression test and why the gates missed it (`agents/implementer.md`, `agents/retro.md`, `references/common.md` Processes); none states the Context's contents, so none changes. The implementer re-runs that search and fixes any it finds stated untruly.
- `scripts/ticket-lint.py`: for `Type: Bug` (not the template), a Context with no line starting `Docs:` is a warning (new rule, rule name of the implementer's choosing); a `Docs: none` line with no non-empty text after `none` is also a warning (respec 1). The lint does not check that the docs item exists; it is free text. With `--spec`, each backticked token on the `Docs:` line goes through the same token filter `spec_checks` applies to Scope tokens and then `missing_at`, and a doc path not at the ref is an error; headings, tokens with spaces, and extension-less tokens (a backticked item title) are skipped by that filter, never reported (respec 1). Warnings, not errors, for the missing line, because open Bug tickets written before this rule have none. Update the header docstring's rule list.
- Tests: new lint cases go in a lint test file in the table style of the nearby tests (`tests/acceptance/test_ticket_lint_spec.py` is an example home). Rule for existing tests (respec 1): a test whose fixture is `Type: Bug` and asserts a clean lint keeps its assertion and gains a `Docs:` line in its fixture; the search found one, `bot/tests/test_ticket_lint.py` `TicketLintTypeTest.test_valid_types_pass` (its shared `TICKET` fixture has no `Docs:` line), as an example. Fixtures of other types are unaffected.
- Docs the change makes untrue: grep `docs/guide.md`, `README.md`, and `agents/spec-gate.md` for a description of what a Bug ticket carries, what `ticket-lint.py` checks, or who files `(docs)` items; fix any that the change makes untrue. The spec-gate search found none, so the expected change there is none.
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** writing docs for any existing feature; making the missing line an error; changing `spec-gate`'s checklist; Feature, Chore, and Docs tickets; any `REPO.md` field or state format (no migration); checking that a named docs item exists.

## Diagrams

```mermaid
flowchart LR
  T[ticket agent, Bug ticket] -->|report: ## Proposed docs item| S[standalone ticket stage / debug CONFIRMED]
  S -->|"(docs) bullet"| B[BACKLOG.md]
  B -->|"(docs) item"| D[docs pipeline]
```

## Acceptance criteria

- [ ] A Bug ticket whose Context has no `Docs:` line gets a lint warning and exit 0 (a lint test fails if the rule is absent or exits 1); the same ticket with a `Docs:` line naming a doc present at the ref is clean.
- [ ] (respec 1) A Bug with `Docs: none` and nothing but whitespace after `none` gets a warning; with any non-empty text after `none` it does not, whether or not that text names an existing item.
- [ ] With `--spec`, a `Docs:` line naming a doc path not at the ref is an error (exit 1); without `--spec` it is not checked.
- [ ] (respec 1) With `--spec`, a `Docs:` line whose backticked tokens are a heading, a phrase with spaces, or an extension-less item title, beside a doc path present at the ref, is clean; a test fails if any such token is reported.
- [ ] A Feature, Chore, or Docs ticket without a `Docs:` line is not warned, and the template itself still lints clean.
- [ ] (respec 1) `templates/ticket.md` and `agents/ticket.md` each tell the author to link the covering docs section(s) on the `Docs:` line as the last line of Context, on both the root-causing path and the confirmed-RCA path, and to write `none` plus a docs item when no doc covers the feature; `agents/ticket.md` has the agent report the proposal under `## Proposed docs item`.
- [ ] (respec 1) `pipelines/standalone.md` has the manager file a reported `## Proposed docs item` as a `(docs)` BACKLOG.md bullet through Backlog intake, `pipelines/debug.md` CONFIRMED points at that step, and `pipelines/docs.md` Intake lists it as a source; no agent, command, pipeline, or doc states a Bug ticket's contents or the sources of `(docs)` items untruly after the change.
- [ ] (respec 1) `scripts/ticket-lint.py` passes `python3 -m py_compile`, and `python3 -m unittest discover -s tests/acceptance` and `python3 -m unittest discover -s bot/tests` pass, with pre-existing tests keeping their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: Invariants missed "Rules agree across agents"; the confirmed-RCA Bug path and the `Docs:` line's place in Context were unstated; the report heading had no reader; "naming the filed docs item" was not testable; `bot/tests/test_ticket_lint.py` asserts a clean lint on a Bug fixture the new warning would break.
- Changed: named `## Proposed docs item` and added the filing step to `pipelines/standalone.md` (with pointers from `pipelines/debug.md` and `pipelines/docs.md` Intake); the RCA path records `Docs:` after its subsections; the `none` rule is "non-empty text after `none`"; `--spec` reuses the Scope token filter; a rule for Bug fixtures in existing tests; added the cross-component diagram.
- No branch work exists yet; nothing to keep.
