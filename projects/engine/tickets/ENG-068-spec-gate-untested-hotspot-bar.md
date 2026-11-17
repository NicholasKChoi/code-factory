# ENG-068: Hold a high-risk ticket to tech-lead's untested-hotspot bar at spec-gate and ticket

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 25 (prose in `agents/spec-gate.md` Check and `agents/ticket.md` Write; no code)
- **Depends on**: ENG-067
- **On merge**: none
- **Source**: GitHub issue #114; BACKLOG.md (standalone chore) "spec-gate and ticket: hold a high-risk ticket to tech-lead's untested-hotspot bar before it is built"; discovery/standalone-2026-11-16-2.md item 2

## Context

`agents/tech-lead.md` Untested hotspots requires, for each Review focus entry, a test that fails if the
logic breaks, and returns `NEEDS_SPEC - no PRs opened` without one ("Do not drop the entry"; there is no
waiver). `agents/spec-gate.md` Check has no matching item, so a high-risk ticket whose decision lives
only in prompt prose (no test can run it) is READY, built, reviewed, simplified and suite-tested, and
only then bounced. Two tickets in this project (ENG-049 Re-spec 3, Rework 3 and 4; ENG-051 Re-spec 4)
took that late bounce. `agents/ticket.md` Write already asks for a criterion naming the test for "logic
a reviewer would have to check by eye", but spec-gate accepted "review reads it" for such logic. This
moves tech-lead's bar to the spec stage. Tech-lead stays unchanged as the backstop. The change is prose
only in agent prompts.

This ticket applies after ENG-067 merges: ENG-067 also edits `agents/ticket.md` (Explore first, not
Write) and `CHANGELOG.md`. ENG-067 leaves the Write bullet this ticket edits as it reads at
`origin/main`; the implementer re-reads `agents/ticket.md` at the ENG-067 tip (or `origin/main` once
integrated) before editing.

## Scope

1. `agents/spec-gate.md`, Check: add an item after the last numbered item (Unverified assumptions).
   For a `high` risk ticket, the gate lists every entry tech-lead would write under Review focus for
   the change, by tech-lead's own definition (`agents/tech-lead.md` "Merge risk and review focus":
   where a defect would do the most damage and the earlier gates were weakest; each a concrete
   failure). The item points to that definition rather than restating a narrower one, and may give
   examples (a decision on a `criticalPaths` symbol, an order of operations, an action a revert does
   not undo such as a merge, a push, a deletion, or a rewrite of shared state); the examples do not
   bound the set. Each such entry must have a criterion naming a test that fails when it breaks. A
   criterion met only by a reviewer reading the change is a gap. When the logic lives in text no test
   can run (a prompt, a config, a doc), the gap's proposed fix is to move the decision into code the
   text calls, with the test on that code. The item offers no waiver: tech-lead has none, so a waived
   ticket would bounce there.
2. `agents/ticket.md`, Write: extend the bullet on "Logic a reviewer would have to check by eye" so
   that on a `high` risk ticket "review reads it" does not meet it, and the logic it covers is the
   same set as Scope 1 (tech-lead's Review focus definition). When the logic would live in text no
   test can run, Scope puts the decision in code the text calls (a script, with its arguments, output
   lines, and exit codes stated) and the criterion names the test on that code.
3. Docs: grep `docs/`, `README.md`, `pipelines/`, and `commands/` for any statement of what spec-gate
   checks or of how the ticket agent treats by-eye logic that this makes untrue; fix each. None that
   enumerates the gate's checks was found at the base (`docs/guide.md` and `README.md` only list
   spec-gate as a readiness gate), so this is a re-check, not an expected edit.
4. `CHANGELOG.md`: add the change under `## Unreleased`.

**Out of scope:** `agents/tech-lead.md` (unchanged, including no waiver mechanism); `agents/ticket.md`
Explore first and the ticket-stage wording in `pipelines/standalone.md` and `pipelines/docs.md`
(ENG-067); any new script or acceptance test; changing the risk definitions.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Behavior change only in prompt prose: no pre-existing test changes an assertion (`commands.unit` and `commands.acceptance` pass unchanged).
- [ ] `agents/spec-gate.md` Check has an item that applies to `high` risk tickets only and makes each entry tech-lead would write under Review focus, as `agents/tech-lead.md` defines it, without a criterion naming a failing-if-broken test a gap; any classes it lists are examples, not the definition. Scenario: a `high` ticket whose Scope changes a merge decision in `commands/manage.md` and whose criterion says "review confirms by reading manage.md" must be returned NEEDS_SPEC under the new prose; the base prose lets it pass. (respec 1)
- [ ] That item's only proposed fix for logic in text no test can run is to move the decision into code the text calls with a test on that code; it offers no waiver or owner opt-out. A `standard` or `low` ticket is not held to it. (respec 1)
- [ ] `agents/ticket.md` Write states that, on a `high` risk ticket, a criterion met by review reading does not satisfy the by-eye-logic rule for the same set the spec-gate item uses, and that Scope then puts the decision in code with its arguments, output lines, and exit codes stated and the criterion names the test on that code. Scenario: the same manage.md merge-decision ticket must come out with a script in Scope and a test criterion on it. (respec 1)
- [ ] The two edits agree on terms with `agents/tech-lead.md` Untested hotspots and "Merge risk and review focus" (a test that fails if the logic breaks; a test that only runs the code does not count; the Review focus set), and `agents/tech-lead.md` is untouched. (respec 1)
- [ ] The edit to `agents/ticket.md` is made on top of ENG-067's changes: its Explore first changes are kept intact. (respec 1)
- [ ] The implementer's report quotes the base prose of both bullets (file and base SHA) and the changed prose.
- [ ] `CHANGELOG.md` `## Unreleased` names the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: Scope offered an owner waiver that tech-lead cannot honor, and defined the hotspot set by three classes that tech-lead's Review focus definition does not use; no order with ENG-067's `agents/ticket.md` edit was stated.
- Changed: waiver dropped (move-to-code is the only fix); the set is every entry tech-lead would write under Review focus, citing `agents/tech-lead.md`, with the classes as examples; Depends on ENG-067; Invariants now names "Rules agree across agents".
- Branch work: none exists (ticket never built).

## Rework 1 - 2026-11-16 (review, text)

Findings: review (reports/ENG-068-review-1.md) finding 1, CHANGELOG.md:8-9, inverted last clause (text).

Required fixes:
- [ ] (text) Replace the whole ENG-068 CHANGELOG `## Unreleased` entry with the verbatim text in reports/ENG-068-review-1.md finding 1 (last sentence: "Such a ticket no longer passes spec-gate on "review reads it" only to bounce at tech-lead after it is built."). No other file changes.
