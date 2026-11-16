# <ID>: <imperative title>

- **Type**: Feature | Bug | Chore | Docs
  <!-- Feature: new behavior a milestone plans. Bug: behavior the owner sees is wrong. Chore: no
       behavior the owner sees changes (dependencies, types, test hygiene, cleanup). Docs: only docs
       change, to match the code (pipelines/docs.md); the docs agent writes it.
       A split ticket keeps its parent's type. -->
- **Component**: <one of PROJECT.md components>
- **Milestone**: <M1, or none>
  <!-- none makes the ticket standalone (pipelines/standalone.md): a Bug or Docs is always none, a
       Feature never is, and a Chore names a milestone only when it covers one of its criteria. The
       criteria a ticket covers live in its TASK-GRAPH.md row. -->
- **Priority**: blocker | high | medium | low
  <!-- For a Bug, severity: blocker: wrong results, data loss, or a crash on the main path with no
       workaround. high: the main path is wrong but has a workaround, or an edge path is broken.
       medium: a visible defect that does not change results (layout, wording, slowness). low:
       cosmetic or rarely seen. For a Feature or Chore, how soon the owner wants it. The manager
       does not order work by it yet. -->
- **Risk**: low | standard | high
  <!-- high: any PROJECT.md strongModelTriggers item or REPO.md criticalPaths entry applies (the
       REPO.md template says when an entry applies; a listed symbol counts only if its behavior or
       signature changes).
       low: one component, no public surface (API, schema, CLI, config) change, no adjacent invariant,
       under ~100 lines of business logic. standard: everything else. -->
- **Invariants**: <INVARIANTS.md entries this change is adjacent to, or none>
- **Unverified assumptions**: <`; `-separated behaviors of an external service, library, or platform
  the change relies on that its tests replace with a fake ("`get()` returns the etag `put({ifMatch})`
  compares against"), or none>
- **LOC estimate**: <n> (<basis: files/functions; business logic only>)
- **Depends on**: <IDs or none>
- **On merge**: <exactly `none`, or `; `-separated state-dir updates, e.g. `REPO.md commands.unit: npm test; PROJECT.md Decisions: delete "<line>"`. No prose after `none`.>
- **Source**: <milestone criterion, bug report, failing test, or design-doc section>
  <!-- When the item, bug report, or RCA this ticket comes from names a GitHub issue of the code repo,
       Source carries it as `GitHub issue #<n>`, also when Source otherwise holds an RCA path or a
       design section. Tech-lead reads only that form to link the issue from the PR body. -->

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

<Exactly `none`, or one bullet per question starting `owner:` or `designer:`.>
<!-- The ticket author never answers a question here. An answer is folded into Scope and Acceptance
     criteria and the question deleted. -->

<!-- History sections. Only these h2 headings may follow Open questions, appended oldest first:

## Rework N - <YYYY-MM-DD> (<gate>)          or (<gate>, text) for a text-only rework
   N is the count of Rework sections + 1 (independent of reworkCount). <gate> is one of review,
   acceptance-test, suite, tech-lead, babysit, owner, rebase. Body: Findings with file:line, the
   branch tip each earlier gate passed, and a `- [ ]` Required-fixes checklist.

## Re-spec N - <YYYY-MM-DD>
   N is the count of Re-spec sections + 1. At most three bullets: what was underspecified, what
   changed, which existing branch work still stands.

Criteria changed by a rework or re-spec are tagged `(rework N)` / `(respec N)` with the same N.
Tags go on acceptance criteria only, never on header fields.
Check with: python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket> -->

