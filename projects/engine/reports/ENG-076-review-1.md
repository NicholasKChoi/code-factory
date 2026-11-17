# ENG-076 review 1

- Branch eng-076-prose-only-bug-pointer, tip c56bfff, base origin/main. Full review (not delta).
- **Verdict: APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Implementer's added "report `needs_spec`" (agents/implementer.md:88)

Accepted. A pointer that says a prose-only fix "is not enough" gives the implementer no action without
it, and the implementer cannot take the move-the-decision-into-code route itself: that adds a script
and its tests, outside a prose-only ticket's Scope. `needs_spec` is the implementer's existing status
for an underspecified ticket (implementer.md:25, :136), manage.md:441 and :580 route it to re-spec,
and it agrees with spec-gate item 16 ("tech-lead has none and returns `NEEDS_SPEC` for an untested
hotspot", spec-gate.md:110-111). So the added status matches what the manager expects back, and no
other agent states the rule differently. It reaches the implementer only when spec-gate missed the
ticket, so it adds no new path in the normal flow.

## Acceptance criteria

1. Each of the four texts states that a `high` risk ticket is still held to the hotspot bar: **pass**.
   ticket.md:56-57, templates/ticket.md:61-62, review.md:98-99, implementer.md:88. The bar is named
   by its spec-gate title "Untested hotspots", which matches spec-gate.md:98. The implementer report-format
   mention (implementer.md:127) describes only the record, not the rule, so it rightly gets no clause.
2. The non-`high` prose-only rule reads as before: **pass**. Each hunk only appends a sentence. No
   existing words change.
3. Pre-existing tests keep their assertions, no script is touched, and the acceptance suite passes: **pass**
   for the first two (the diff touches only CHANGELOG.md, agents/*.md, templates/ticket.md). The suite
   result rests on the implementer's record (337 run, OK). Review runs no acceptance tests. With no
   script or test changed, I see nothing that could change the result.
4. CHANGELOG `## Unreleased` names the change: **pass** (CHANGELOG.md:5-7). See note 2.
5. No INVARIANTS.md regressions: **pass**, see below.

Chore check: no behavior the owner sees changes beyond agent prompt text, and no test assertion changes.

## Invariants touched

- Rules agree across agents (agents/**): holds. I grepped `prose.only|prose only` across agents/,
  commands/, pipelines/, references/, templates/, and docs/. The only other statement is manage.md:596
  (no `regress-<id>` checkout for a prose-only Bug), which the change leaves true: a `high` Bug whose
  fix moves into code takes the regular regression path. All four new sentences agree with spec-gate
  item 16, and none contradicts tech-lead's NEEDS_SPEC.
- State upgrades are never skipped (templates/**): holds. templates/ticket.md changes only an HTML
  comment, not a field or format, so no migration is needed.
- Merging stays gated, Plugin paths stay portable: holds (no gh calls and no paths added).

spec-checklist: the Engine invariants items for agents/** and templates/** hold (as above). The Contracts,
Scope, and Naming items are n/a or hold. Nothing out of scope (spec-gate item 16, tech-lead, scripts) was touched.

## Lint

I ran `commands.lint` in the scratch: exit 0, with no output (shellcheck was found and ran clean).

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## REPO.md review checklist

- Every diff: no REPO.md field or format change; no migration needed; no plugin paths added; rules
  are consistent (above); CHANGELOG entry present.
- Engine prompts: each new step has an owner. Ticket author and spec-gate route a high prose-only Bug
  to code, the implementer reports `needs_spec`, and the manager routes that to re-spec. No new
  inputs or dialogs.

## Non-blocking notes

1. agents/ticket.md:57: "a prose-only fix there moves the decision into code the prose calls" reads as
   self-contradictory (a fix that moves logic into code is no longer prose-only). Clearer text:
   "A `high` risk ticket is not exempt from spec-gate's "Untested hotspots" item: its fix moves the
   decision into code the prose calls, with the regression test on that code."
2. CHANGELOG.md:5-7 does not mention that the implementer now reports `needs_spec` for a high-risk
   prose-only Bug. What it does say is true for all four files. Consider adding "; the implementer
   reports `needs_spec` for one".
3. Line wrapping: the new sentences at implementer.md:88 (~135 chars) and ticket.md:57 (~130 chars)
   run past the ~100-column wrap of the surrounding text. implementer.md:87 already did, so this is cosmetic.
4. review.md:98-99 states the rule but not the verdict review gives on a high prose-only Bug. NEEDS_SPEC
   follows from the Verdicts section, so no change is needed.

## Coverage

Reviewed the whole diff: CHANGELOG.md, agents/implementer.md, agents/review.md, agents/ticket.md,
templates/ticket.md. Read against them: spec-gate.md item 16, implementer.md statuses, manage.md
implementer routing (441, 580, 596), INVARIANTS.md, LESSONS.md, spec-checklist.md, and the REPO.md
review checklist. No UI, so no inspection (`commands.preview` is empty anyway). LSP is n/a for prose.
