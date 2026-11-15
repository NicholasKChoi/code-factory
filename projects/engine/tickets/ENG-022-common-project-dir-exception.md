# ENG-022: State in common.md that PROJECT_DIR is optional for discovery

- **Type**: Docs
- **Component**: pipelines
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents (`references/**` paths; common.md must agree with `agents/discovery.md` on whether `PROJECT_DIR` may be absent)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (docs only; one sentence in references/common.md plus a CHANGELOG line)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item from the ENG-006 tech-lead review (finding 2)

## Context

`references/common.md` ("The manager passes two absolute paths...") says to stop and report when either `FACTORY_DIR` or `PROJECT_DIR` is missing. `agents/discovery.md` says `PROJECT_DIR` is optional: the first discovery run from `/code-factory:init` has no project and passes none. The two docs contradict each other, and a discovery agent that follows common.md literally would stop.

## Scope

Docs touched (no code changes):

- **references/common.md**, the paragraph after the `FACTORY_DIR` / `PROJECT_DIR` list: the statement "If either is missing from your prompt, stop and report that" becomes untrue for the discovery agent. Add a short exception saying the discovery agent run from init's first pass may get no `PROJECT_DIR`, and that discovery then skips the loads that need it: the `$PROJECT_DIR/PROJECT.md` row of the profile table (everyone except suite, babysitter, rebase) and the `$PROJECT_DIR/design/<milestone>.md` row (respec 1). It describes `agents/discovery.md` (the manager-inputs paragraph at the top; it reads `projects/*/PROJECT.md` by glob). A missing `FACTORY_DIR` still stops every agent, and `PROJECT_DIR` is still required for every other agent.
- **CHANGELOG.md**, `## Unreleased`: add an entry for the fix.
- Check, and fix if untrue, any other doc that restates the "both paths are required" rule (search `agents/`, `commands/`, `pipelines/`, `docs/`, `README.md` for the phrase and its paraphrases). The search at the base found only common.md.

**Out of scope:** changing `agents/discovery.md` or how discovery behaves without a `PROJECT_DIR`; the other agents' path handling; code changes.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `references/common.md` states that the discovery agent may be launched without `PROJECT_DIR` (init's first run), and that a missing `FACTORY_DIR`, or a missing `PROJECT_DIR` for any other agent, still stops the run. (respec 1)
- [ ] `references/common.md` states that discovery without a `PROJECT_DIR` skips the `PROJECT.md` and design loads in the profile table, so no table row requires a path the agent lacks. (respec 1)
- [ ] `references/common.md` and `agents/discovery.md` agree on when `PROJECT_DIR` may be absent.
- [ ] No doc under `agents/`, `commands/`, `pipelines/`, `docs/`, or `README.md` states that every agent requires `PROJECT_DIR` without the exception.
- [ ] CHANGELOG.md `## Unreleased` has an entry for the change, saying common.md now agrees with the optional `PROJECT_DIR` for discovery already recorded. (respec 1)
- [ ] No code or script file changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the exception covered the path rule but not the profile table rows that load `PROJECT.md` and design from `PROJECT_DIR`.
- Changed: Scope, one new criterion, and the CHANGELOG criterion.
- Stands: all other scope and criteria are unchanged.
