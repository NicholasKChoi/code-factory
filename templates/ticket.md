# <ID>: <imperative title>

- **Type**: Bug | Task | Sub-task
- **Component**: <one of PROJECT.md components>
- **Milestone / criteria**: <M1 / M1.2, M1.3>
- **Priority**: blocker | high | medium | low
- **Risk**: low | standard | high
  <!-- high: any PROJECT.md strongModelTriggers item or REPO.md criticalPaths entry applies (the
       REPO.md template says when an entry applies; a listed symbol counts only if its behavior or
       signature changes).
       low: one component, no public surface (API, schema, CLI, config) change, no adjacent invariant,
       under ~100 lines of business logic. standard: everything else. -->
- **Invariants**: <INVARIANTS.md entries this change is adjacent to, or none>
- **LOC estimate**: <n> (<basis: files/functions; business logic only>)
- **Depends on**: <IDs or none>
- **On merge**: <state-dir updates once this merges, e.g. "REPO.md commands.unit: npm test", 'CONTEXT.md Decisions: delete "<line>"', or none>
- **Source**: <milestone criterion, bug report, failing test, or design-doc section>

## Context

<1-3 sentences: why this exists and the behavior or invariant at stake.>

## Scope

<What changes: specific files, packages, functions found during exploration.>

**Out of scope:** <explicit list>

## Diagrams

<Per the diagram rules, or exactly: "Single-component change outside the core control loop; no diagram required.">

## Acceptance criteria

- [ ] <observable, testable outcome>
- [ ] No INVARIANTS.md regressions

## Open questions

<Anything the owner or designer must decide, each marked `owner` or `designer`. Never answered by the
ticket author.>
