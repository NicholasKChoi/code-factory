# ENG-068 review 1

- Branch eng-068-spec-gate-untested-hotspot-bar, tip d52915fd19a21dc8b035f000dc52bad913a4a566, base origin/main 43376d6 (ENG-067 integrated). Full review (not delta).
- Diff: `CHANGELOG.md` (+6), `agents/spec-gate.md` (+11, new Check item 16), `agents/ticket.md` (+7/-1, Write by-eye-logic bullet).

**Verdict: REQUEST CHANGES** (one text-only finding)

## Blocking findings

1. `CHANGELOG.md:8-9` - contract (text) - The entry's last clause, "so such a ticket no longer passes on "review reads it" and bounces only at tech-lead", parses as asserting that the ticket now bounces only at tech-lead, the opposite of the change: item 16 makes spec-gate return it NEEDS_SPEC before it is built, and tech-lead stays the backstop. The whole-entry reread against the whole diff otherwise holds (item 16 exists, is `high` only, requires a criterion naming a test that fails when the entry breaks, gives move-into-code as the fix; ticket.md Write says the same for by-eye logic on `high`). - A reader of the release notes can take the inverted meaning. - Replace the whole entry with, verbatim:

   ```
   - `agents/spec-gate.md` Check item 16 holds a `high` risk ticket to tech-lead's untested-hotspot bar:
     every Review focus entry needs a criterion naming a test that fails when it breaks, and logic in
     text no test can run is moved into code the text calls. `agents/ticket.md` Write says the same for
     by-eye logic on a `high` risk ticket. Such a ticket no longer passes spec-gate on "review reads it"
     only to bounce at tech-lead after it is built.
   ```

   Facts to keep (delta check): spec-gate Check item 16; `high` risk only; tech-lead's untested-hotspot bar; every Review focus entry needs a criterion naming a test that fails when it breaks; logic in text no test can run moves into code the text calls; ticket.md Write says the same for by-eye logic on `high`; "review reads it" no longer passes; tech-lead as where it used to bounce. The defect is only the "bounces only at tech-lead" clause.

## Spec gaps

None.

## Acceptance criteria

- Behavior change only in prompt prose; no pre-existing test assertion changes: **pass**. `git diff origin/main...HEAD -- tests bot/tests` is empty; `commands.unit` ran 74, OK (21 skipped, discord.py absent). Acceptance not run by review (implementer records 324 OK).
- spec-gate item, `high` only, set = tech-lead Review focus by its definition, classes as examples, scenario: **pass**. `agents/spec-gate.md:98-108` cites `agents/tech-lead.md` "Merge risk and review focus" (tech-lead.md:209-212) and says the examples "do not bound the set". Scenario: a manage.md merge decision is an action a revert does not undo (a `high` factor, tech-lead.md:203), so a Review focus entry; "review confirms by reading manage.md" is the gap item 16 names. At base, item 2 accepts an outcome "a test or reviewer can confirm" and no item rejects it, so the base passes it.
- Only fix is move-into-code with a test; no waiver; `standard`/`low` not held: **pass** (spec-gate.md:105-108).
- ticket.md Write on `high`: review reading does not meet the rule, same set, Scope puts the decision in a script with arguments, output lines, exit codes, criterion names the test: **pass** (ticket.md:138-144). Scenario yields a script in Scope and a test criterion.
- Terms agree with tech-lead Untested hotspots and Merge risk and review focus; tech-lead.md untouched: **pass** ("a test that fails if that logic breaks", "a test that only runs the code does not count", "concrete failure" all match tech-lead.md:62-63, 211; `git diff 43376d6 HEAD -- agents/tech-lead.md` empty).
- Edit on top of ENG-067, Explore first intact: **pass** (base 43376d6 is the ENG-067 merge; the ticket.md hunk touches only the Write bullet).
- Implementer report quotes base prose (file, base SHA) and changed prose: **pass** (ENG-068-implementer-1.md, base 43376d6; spec-gate base had no item past 15, ticket.md base bullet ending quoted).
- CHANGELOG `## Unreleased` names the change: **pass** on presence; wording is finding 1.
- No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents (agents/**): holds. Grepped agents/, commands/, pipelines/, references/, docs/, README.md, templates/ for by-eye, review reads, hotspot, Review focus, prose-only. ticket.md Re-spec step 3 (line 195) and manage.md NEEDS_SPEC routing (line 1104) agree. See notes for the prose-only Bug rule.
- Plugin paths stay portable: holds (both new citations use `${CLAUDE_PLUGIN_ROOT}/agents/tech-lead.md`).
- Merging stays gated: holds (no gh pr calls added).

## Ticket type (Chore)

No test assertion changes; no script or code changes. The owner-visible effect is that some `high` tickets bounce at spec-gate instead of tech-lead; see note 3.

## Lint, bot

- `commands.lint`: exit 0, no output (no changed files in its scope).
- Review bot: REPO.md has no `reviewBot` block; skipped. No REVIEW.md at repo root.
- UI inspection: not applicable (`commands.preview` empty; no UI).

## Conventions

- Item 16 follows siblings 10-15 (bold title, 3-space continuation indent, gap phrasing, spec-gate.md:84-97). The ticket.md extension keeps the bullet's style. The CHANGELOG entry is blank-line separated like its neighbours (CHANGELOG.md:11, 17).

## Non-blocking notes

1. `agents/spec-gate.md:107-108` "tech-lead has none and returns `NEEDS_SPEC` for an untested hotspot": tech-lead reports `NEEDS HUMAN REVIEW` when a blocker is also present (tech-lead.md:73). This is true for the case this item covers and not a contradiction, but "returns `NEEDS_SPEC - no PRs opened`" would match the source more exactly.
2. Prose-only Bug rule (ticket.md:51-56, templates/ticket.md:55-61, review.md:94, implementer.md:82): it lets a Bug fix stay prose with a scenario criterion and states no risk-tier exception. On a `high` Bug whose fix is a Review focus entry, the new Write rule means the fix is no longer prose-only, so the rules reconcile. A ticket agent following the Bug bullet first could still write a prose-only scenario that spec-gate then bounces. A one-clause pointer in the Bug bullet ("on a `high` risk ticket whose fix is a Review focus entry, the by-eye-logic rule in Write applies") would remove the trap. This is outside this ticket's Scope; consider it for BACKLOG.
3. Spec-gate item 2 still says a criterion is fine if "a test or reviewer can confirm" it. Item 16 narrows that for `high` without cross-reference. This is consistent as a specific override, and a pointer is optional.
4. Item 16 says "List every entry" but does not say where the list goes (the report has Verdict, Gaps, Notes). Harmless, since only the gaps are actionable.
5. Typing a gate-behavior change as a Chore is arguable ("no behavior the owner sees changes"). It has no material effect here: the change is prose, so acceptance-test would have nothing to run.

## Coverage

Reviewed: the full diff; agents/spec-gate.md (whole); agents/ticket.md Write and Re-spec sections and the Bug bullets; agents/tech-lead.md Untested hotspots, Blockers found, Merge risk and review focus; templates/ticket.md; review.md and implementer.md prose-only Bug passages; docs/guide.md and README.md spec-gate mentions (none enumerate checks; no doc edit needed); CHANGELOG `## Unreleased` reread whole against the whole diff. REPO.md Review checklist: Every diff and Engine prompts applied. No REPO.md field, template, or state format changed, so no migration is needed. Not run: acceptance (review does not run it).
