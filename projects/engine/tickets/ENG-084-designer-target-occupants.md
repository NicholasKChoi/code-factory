# ENG-084: Make the designer enumerate what can already occupy each name-addressed target

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 15 (prose in `agents/designer.md`, plus one line each in `agents/planner.md` and `agents/spec-gate.md` if they restate the designer's checks; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #40; discovery report discovery/standalone-2026-11-17-4.md item 1

## Context

The designer's Behavior rules check covers ordering, conflict, repeat, no-target, and pause/cancel/failure, but not what already sits at a target a name or path addresses. Designs for `scripts/checkout.sh` left that open, and ENG-003, ENG-004 and ENG-005 were re-specced for it (about 8 spec-gate rounds). For example, ENG-003 spec-gate 2 found `task` where `<root>/<branch>` already exists as a file or symlink, a per-branch source that is a legacy worktree, untagged clone, scratch or plain dir, and a `<base>` that could be read as either `origin/...` or a branch name. This ticket changes prompt prose only, so the Chore adds no behavior the owner sees; the effect is fewer re-spec rounds.

## Scope

- `agents/designer.md`, "Write", the bullet on Behavior rules per operation: add that for each operation that creates, reads, replaces or removes something addressed by a name or path (file, directory, branch, ref, key, lock, id), the design lists the kinds of thing that can already be at that target and states the rule for each. The kinds to consider are: nothing, an empty or non-empty occupant of the same kind, a different kind (file where a directory is expected, symlink, legacy or foreign-tagged layout), a stale leftover from an interrupted run, an occupant another process is creating or holding at the same time, and a name that can be read as two forms. Each kind is a Behavior rules row, or the doc says why it cannot occur.
- `agents/designer.md`, "Check before reporting": add one check line that the doc has that enumeration for every name-addressed target, so the check list matches the Write rule.
- Other statements of the designer's checks: `agents/planner.md` (the line listing the rules a design must settle: ordering, conflicts, repeats, no target, pause/cancel/failure) and `agents/spec-gate.md` or `references/common.md` where they restate it. Update them only where they restate that list, so every agent states the rule the same way (INVARIANTS.md, Rules agree across agents). Grep `agents/`, `commands/`, `pipelines/`, `references/`, `templates/DESIGN.md` for the list's wording to find them.
- Existing tests: no test reads `agents/designer.md` prose (grep `tests/` and `bot/tests/`); none depend on the change.

**Out of scope:** the caller-argument tracing rule (GitHub issue #42); changing `agents/ticket.md` or `agents/spec-gate.md` review procedure beyond the shared wording above; any change to `scripts/checkout.sh`; re-writing designs already approved.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/designer.md` tells the designer, for each name-addressed target an operation touches, to enumerate what can already be there and give a Behavior rules row per kind or say why it cannot occur. The kinds named include a different kind of occupant (a file where a directory is expected, a symlink, a legacy layout), a stale leftover from an interrupted run, a concurrent creator, and a name readable as two forms.
- [ ] The designer's "Check before reporting" list has a matching check, so the Write rule and the check cannot disagree.
- [ ] Every other agent, command, pipeline or reference that restates the designer's Behavior rules checklist (ordering, conflict, repeat, no-target, pause/cancel/failure) names the same set of cases as `agents/designer.md`, or states in one sentence why it does not restate the occupant case.
- [ ] The wording is generic to any name-addressed target; it names no repo script (a mention of `checkout.sh` appears only as an example, if at all).
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.unit` pass.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none
