# ENG-233: Document the manage.md load budget and how to trim under it

- **Type**: Docs
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 0 (docs only: one short subsection in `docs/guide.md`, about 10 to 15 lines)
- **Depends on**: ENG-238
- **On merge**: none
- **Source**: BACKLOG.md item "(docs) Document the manage.md load budget and how to trim under it" (ENG-232 ticket)

## Context

`commands/manage.md` is loaded in full by every manager pass, so `tests/acceptance/test_load_budget.py` caps its size in bytes, and a change that pushes it over fails the acceptance run of every open PR. No doc says this: `docs/guide.md` Developing lists the test commands only, and no other doc mentions the budget, so a contributor learns of it from a red run.

## Scope

Add one subsection to `docs/guide.m## Scope

Add one subsection to `docs/guide.md`, under `## Developing` (after its command block and the `--plugin-dir` sentence), for the load budget. It describes the end state after ENG-238 (the limit leaves headroom above the file's size; `budget_failure`'s message tells a contributor to trim or split). It states these claims, each checked against the code it names:

- What is enforced: `tests/acceptance/test_load_budget.py:LoadBudgetTest.test_manage_md_is_within_its_limit` calls `budget_failure(path, limit)` on `commands/manage.md` with `MANAGE_LIMIT`. `budget_failure` counts bytes, not characters, and passes a file exactly at the limit; over it, the test fails with a message naming the file, its size, and the limit. Why the cap exists: the file is read in full by every manager pass, so its size is a fixed cost of each pass.
- The headroom rule: `MANAGE_LIMIT` is a round figure above the file's size, not its exact size, so ordinary edits fit under it. A change keeps `commands/manage.md` at or under `MANAGE_LIMIT` and does not edit `MANAGE_LIMIT`; only a split or trim ticket changes it, lowering it to a round figure that again leaves headroom. Raising it is an owner decision.
- How to trim when over: cut redundancy only (a sentence restating a rule given elsewhere in the file, a duplicated example, filler); never a rule, an exception, or a pointer to one that no other agent, pipeline, or reference file also states. When redundancy cannot reach the limit, move or split the content in a design change rather than raising the limit. The doc says how to read the file's size against the limit (the byte count of the file, for example `wc -c`).

State no byte figure for the file or the limit; the constant is the single source and a doc copy goes stale on every trim.

Docs this makes complete, no existing statement becomes untrue. Searched the repo docs and `CLAUDE.md`, `agents/`, `commands/`, `pipelines/`, `references/` for the budget, the limit constant, and the test name: no match outside the test file itself. The doc describes the test and constant; it does not edit them (`MANAGE_LIMIT` is ENG-238's).

**Out of scope:** any code or test change (including `MANAGE_LIMIT`); trimming `commands/manage.md`; a budget for other files; a CONTEXT.md Design docs row (the guide is already listed).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `docs/guide.md` has a subsection under `## Developing` that names `tests/acceptance/test_load_budget.py`, `MANAGE_LIMIT`, `budget_failure`, and `commands/manage.md`, and states that the check counts bytes and that a file exactly at the limit passes (review reads it against `budget_failure` at the base).
- [ ] It states that the limit leaves headroom above the file's size, that a change keeps `commands/manage.md` at or under it without editing `MANAGE_LIMIT`, and that only a split or trim ticket changes the constant (respec 1).
- [ ] It states how to trim (redundancy only, no rule, exception, or pointer to one that is not also stated elsewhere) and that content which cannot be trimmed is moved by a design change, not by raising the limit.
- [ ] It quotes no byte count for the file or the limit.
- [ ] No other file changes: `git diff --name-only` against the base lists `docs/guide.md` only, and `MANAGE_LIMIT` is unchanged. `commands/manage.md` stays at or under `MANAGE_LIMIT`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-16

- Underspecified: the ticket documented a ratchet (only lower, growth must be offset) that ENG-238 replaces with headroom; the owner decided the headroom rule.
- Changed: Scope and criteria state the headroom rule and no byte-budget workaround; Depends on is ENG-238 only (the doc describes its end state), the other dependencies were spurious.
- Standing: no branch work exists.
