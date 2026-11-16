# ENG-043: Name PROJECT.md as the source of stackMarker in tech-lead and rebase

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents (Paths: agents/**)
- **Unverified assumptions**: none
- **LOC estimate**: 6 (wording in agents/tech-lead.md and agents/rebase.md; docs wording only)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG item "agents/tech-lead.md and agents/rebase.md write the literal `<stackMarker>`, but REPO.md has no stackMarker field", found by tech-lead on ENG-040

## Context

`agents/tech-lead.md` (the stack footer in the PR body template) and `agents/rebase.md` (Bookkeeping, "Stack footer") write the placeholder `<!-- <stackMarker> -->` without saying where its value comes from. The field is `stackMarker` in PROJECT.md (`templates/PROJECT.md`, default `cf-stack`); REPO.md has none, so an agent following the "REPO.md values" habit finds nothing. `references/common.md` also does not load PROJECT.md for rebase, so rebase has no loaded source for the value at all.

## Scope

Wording only; no behavior the owner sees changes.

- `agents/tech-lead.md`: where the footer template or its step 6 introduces `<!-- <stackMarker> -->`, state that the marker text is PROJECT.md `stackMarker`.
- `agents/rebase.md`, Bookkeeping step 2: state the same, and have rebase read `stackMarker` from `$PROJECT_DIR/PROJECT.md` for this step (rebase is launched with `PROJECT_DIR`, but common.md's profile table skips PROJECT.md for it; the instruction names the one field it reads, not a full profile load).
- Check `references/common.md` (profile table) and any `commands/manage.md` launch text for rebase against the wording so they agree.

**Out of scope:** adding a `stackMarker` field to REPO.md (it is per-project); changing the template default; any migration.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/tech-lead.md` states that the stack-footer marker is PROJECT.md `stackMarker`.
- [ ] `agents/rebase.md` states that the marker is PROJECT.md `stackMarker` and that rebase reads it from `$PROJECT_DIR/PROJECT.md`; no agent or command text describes it as a REPO.md value.
- [ ] `references/common.md` and rebase's instructions do not contradict each other on whether rebase reads PROJECT.md.
- [ ] Only wording changes: no script, template, or REPO.md/PROJECT.md field changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none
