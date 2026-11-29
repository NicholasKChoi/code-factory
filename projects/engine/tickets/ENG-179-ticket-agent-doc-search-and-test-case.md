# ENG-179: Ticket agent searches source doc comments and requires each test criterion to name a base-failing case

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 15 (prose in two places of agents/ticket.md; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #234; GitHub issue #235 (discovery standalone 2026-11-28, reports/discovery/standalone-2026-11-28-1.md for #234)

## Context

Two ticket-author prompt gaps caused repeated re-specs in a downstream project. The Lint doc search lists only the plugin's directories (`agents/`, `commands/`, `pipelines/`, `references/`, `docs/`), so doc comments in the code repo's own source that the change makes untrue were missed (three re-specs). The Write rules never ask the author to check at write time that a test criterion names a case the base gets wrong, which spec-gate item 13 flags later (four re-specs). This changes how the author prompt is worded; it changes no script, template, or output format.

## Scope

All edits are in `agents/ticket.md`:

- Lint, the paragraph on the searches behind spec-gate items 2, 11 and 17: the search for docs and comments the change makes untrue also covers the code repo's source files (doc comments, docstrings, header comments at the seam, usage text) that name what the change alters, not only the plugin directories it lists today. The directory list for rule-exception statements (Write bullet on exceptions, and spec-gate item 17) stays as is; only the docs-and-comments search widens. Spec-gate item 11 already names code comments, so it needs no edit.
- Write, near the existing bullets on acceptance criteria: each test criterion names a case the base gets wrong (the behavior it asserts does not already hold at the base), checked at write time, so spec-gate item 13's "case already holds at the base" flag cannot fire. The rule leaves the test's setup to the implementer, as the existing "Do not dictate a test's setup" rule says.
- Searched for other statements of these rules: `agents/spec-gate.md` items 11, 13 and 17, `references/common.md` Tests, and the ticket template already agree; no other file lists the doc-search directories for items 2 and 11. No test asserts wording in `agents/ticket.md` (and CLAUDE.md forbids one).

**Out of scope:** spec-gate wording, the ticket template, `scripts/ticket-lint.py`, any mechanical check for base-failing cases.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Pre-existing tests keep their assertions; no script, template, or test file changes.
- [ ] The Lint doc-and-comment search in `agents/ticket.md` names the code repo's source doc comments as a search target in addition to the plugin directories (review-checked against the prompt).
- [ ] The Write section of `agents/ticket.md` states that each test criterion names a case that fails at the base, in agreement with spec-gate item 13 (review-checked).
- [ ] No INVARIANTS.md regressions

## Open questions

none
