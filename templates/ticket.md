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

<!-- A Bug ends Context with a `Docs:` line, the last line of Context (after any `### Cause (from the
     RCA)`, `### Evidence`, or `### Ruled out` subsection; it does not count toward the 1-3
     sentences). Its value is either each doc path that covers the broken feature as its own
     backticked token, optionally followed by the section heading (a doc this ticket adds a paragraph on
     it to counts), or `none` followed by the docs item for a missing doc too big for this ticket (the title of the proposed `(docs)` BACKLOG.md item, or an existing Docs
     ticket id). Feature, Chore, and Docs tickets omit it.
     Docs: `docs/guide.md` Flow
     Docs: none, `Document how the lock lease renews` -->

## Scope

<What changes: specific files, packages, functions found during exploration.>

**Out of scope:** <explicit list>

## Diagrams

<Per the diagram rules, or exactly: "Single-component change outside the core control loop; no diagram required.">

## Acceptance criteria

- [ ] <observable, testable outcome>
- [ ] No INVARIANTS.md regressions
<!-- A Bug names a regression test that fails at the base. When the fix is prompt prose only (no
     script, migration, or code a test can run), Context says the change is prose only and the
     criterion names a concrete input scenario and the behavior the corrected prose must produce for
     it, which the base prose does not. The implementer's report quotes the base prose (file and base
     SHA) and the changed prose; review treats a missing record, or base prose that already gives the
     right behavior, as a `test` finding. A Bug with any runnable code in the fix still names the
     regression test. A `high` risk ticket is still held to spec-gate's "Untested hotspots" item, so a
     prose-only fix is not enough there. -->

## Open questions

<Exactly `none`, or one bullet per question starting `owner:` or `designer:`.>
<!-- The ticket author never answers a question here. An answer is folded into Scope and Acceptance
     criteria and the question deleted. -->

<!-- History sections. Only these h2 headings may follow Open questions, appended oldest first:

## Rework N - <YYYY-MM-DD> (<gate>)          or (<gate>, text) for a text-only rework
   N is the count of Rework sections + 1 (independent of reworkCount). <gate> is one of review,
   acceptance-test, suite, tech-lead, babysit, owner, rebase. Body: Findings with file:line, the
   branch tip each earlier gate passed, and a `- [ ]` Required-fixes checklist. A section the pass
   driver (${CLAUDE_PLUGIN_ROOT}/scripts/run-pass.py) writes has no Findings: its body is a `Source: reports/<file>;
   passed tips: <gate>=<sha>, ...|none; bounced tip: <sha>` line and `### Required fixes` with the
   report's items.

## Re-spec N - <YYYY-MM-DD>
   N is the count of Re-spec sections + 1. At most three bullets: what was underspecified, what
   changed, which existing branch work still stands.

Criteria changed by a rework or re-spec are tagged `(rework N)` / `(respec N)` with the same N.
Tags go on acceptance criteria only, never on header fields.
Check with: python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket> -->

