# ENG-040: Fix the subject of the intake sentence in manage.md

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents (Paths: commands/**)
- **Unverified assumptions**: none
- **LOC estimate**: 2 (one sentence in commands/manage.md; docs wording only)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG item "commands/manage.md after ENG-030 simplify: stage 0 sentence has the wrong subject", found by tech-lead on ENG-030 (owner chose standalone chore, Q49)

## Context

In `commands/manage.md`, the intake section ends with: "A pass whose pick changes mid-pass (`milestone M1 -> run`) still does intake once, and milestone stage 0 files no second question for an item it already filed or tagged." The subject is wrong: the item was filed or tagged by intake in this pass, not by stage 0 or by an earlier pass. As written it can be read as forbidding a question for any item filed or tagged at any time.

## Scope

- `commands/manage.md`, the paragraph after the intake trigger list ("A pick other than `run` gets intake only..."): reword the end of the last sentence so it says milestone stage 0 files no second question for an item that intake already filed or tagged in this pass. Wording is the implementer's; keep the sentence otherwise intact.
- Grep `commands/`, `pipelines/`, `agents/`, and `references/` for other statements of the same rule (for example "second question") and make them agree; the search at the base found only the one in `commands/manage.md`.
- `CHANGELOG.md`: add an entry under `## Unreleased`.

No behavior changes: no script, state format, or `REPO.md` field is touched, so no migration.

**Out of scope:** any change to the intake or stage 0 logic itself; other wording in manage.md.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The `commands/manage.md` sentence about a pick changing mid-pass states that the item was filed or tagged by intake in this pass; it no longer reads as covering items filed or tagged outside this pass.
- [ ] No other file under `commands/`, `pipelines/`, `agents/`, or `references/` states the stage 0 no-second-question rule with the old subject.
- [ ] A `CHANGELOG.md` entry under `## Unreleased` describes the fix.
- [ ] Only docs change: no script, template, or test file is modified, and existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
