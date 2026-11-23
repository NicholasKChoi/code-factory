# ENG-144: Close small mechanical spec gaps in one pass: list every site up front and have the gate name the exact fix

- **Type**: Chore
- **Component**: prompts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 50 (agents/ticket.md Lint and Re-spec step 2; agents/spec-gate.md items 2, 11, 17 and Report back; commands/manage.md Owner answers, Re-spec route, Risk and model choice; prose only)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Fold small mechanical gaps in directly instead of bouncing the ticket" (owner via session, 2026-11-22); `reports/ENG-141-spec-gate-2.md`, `-4.md`, `-6.md`

## Context

A ticket bounces for a gap whose fix is a list of sites or one more criterion, and each bounce costs a re-spec plus a new spec-gate round. ENG-141 took three rounds: gate report 2 listed some unlisted sites (the `$L`/`$G` calls in `commands/manage.md` and `pipelines/debug.md`, the other statements of the allow rule), and reports 4 and 6 found the rest and a missing criterion. Causes: the ticket agent writes "grep and fix each" in Scope instead of running the search and listing each site, `agents/ticket.md` Lint runs spec-gate's items only for `low` tickets, and `agents/spec-gate.md` lists gaps as `section - what is missing - why - proposed fix` without saying whether a fix needs a decision, so `commands/manage.md` Re-spec route cannot tell a gap a sonnet transcription closes from one that needs `opus`.

This change is prose only (no script or runnable code), so it has no regression test; criteria state the end state of each prompt. It does not drop the re-gate after a re-spec; whether a mechanical re-spec may skip the gate is a state-machine change left out of scope.

## Scope

A Chore: no behavior the owner sees changes; the factory's prompts change how a ticket gets its sites listed and how a gate's gaps are classified. Pre-existing tests keep their assertions.

- `agents/ticket.md` Lint: for every ticket (every risk, both modes), before the lint, run spec-gate's item 2 (the search of unit and acceptance tests for what the change alters), item 11 (docs the change makes untrue) and item 17 (every statement of a rule an exception touches) as real searches over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and the tests, and list every site found in Scope (a rule or a full list of sites, never "grep and fix each"). The `low` self-check of items 1 to 15 and 17 stays as is; for a `low` ticket this listing is how items 2, 11 and 17 of that self-check are met. In Re-spec mode, when a finding names one site of a pattern, search the whole pattern and fold in every site, not only the named one. The Lint section's sentence "A `standard` or `high` ticket skips this; spec-gate runs on it." becomes untrue for items 2, 11 and 17: reword it so a `standard` or `high` ticket skips the rest of the self-check but still does this listing.
- `agents/ticket.md` Re-spec mode step 2 (today "Re-explore the code the findings point at, and find why the ticket was wrong"): for a spec-gate gap marked `mechanical`, apply the gap's stated fix plus the pattern search above, without step 2's re-exploration of why the ticket was wrong; every other finding in the same launch (unmarked gap, rework evidence, answer, design change) is handled as today.
- `agents/spec-gate.md` items 2, 11 and 17: run the same search itself and name every missing site in one report, so a ticket is not bounced once per site.
- `agents/spec-gate.md` Report back, Gaps: mark a gap `mechanical` when its fix is only (a) adding a site to a list in Scope, (b) adding a criterion for a case Scope already states, or (c) correcting a doc or criterion wording; and it needs no decision on behavior, Risk, dependencies, size, or an open question. A `mechanical` gap states the exact fix (the site and the statement it must change, or the case the criterion must name). Any other gap stays unmarked or, when only the owner can close it, marked `owner` as today. Item 2's rule against dictated wording is unchanged: the fix names the rule or content, not replacement text.
- `commands/manage.md` Risk and model choice, the `ticket` row: define one sonnet condition for a re-spec, "every finding in the launch is a decided owner answer, a design change, a tech-lead test case, or a spec-gate gap marked `mechanical`"; anything else in the launch (an unmarked or `owner` gap, rework evidence, any other gate finding) makes it `opus`. This replaces the row's "a gate's own wording fixes" clause, which overlaps it. A new ticket stays `sonnet`.
- `commands/manage.md` Owner answers, Affects one ticket: both model statements there, the bullet's own "on `sonnet`: it transcribes a decided answer" and the sub-bullet that passes a spec-gate report's Gaps with the answer ("on `opus`: it resolves gate findings"), and Re-spec route ("re-spec it with the findings"): choose the model by the Risk and model choice condition instead of stating their own, so an answer plus an all-`mechanical` gap list runs on `sonnet`, and a launch that mixes gate gaps with rework evidence runs on `opus`. The re-spec is still followed by lint and the spec check, as today.
- `agents/ticket.md` Report back: no line is added. The listed sites live in the ticket's Scope, where spec-gate and the implementer read them, and a `low` ticket's report already records items 2, 11 and 17 in its self-check list.
- `commands/manage.md` Re-spec route, the sentence that continues the ticket agent with SendMessage when the re-spec's model matches its model: it reads the model from Risk and model choice, so it needs no edit.
- `CHANGELOG.md` `## Unreleased`: one entry.
- Checked at the base and needing no edit (none states which spec-gate items the ticket agent runs, the gap format, or a re-spec model): `commands/manage.md` Spec check paragraph ("A `low` ticket was checked against spec-gate's list by its own ticket agent"), its Gate order table row, and lean mode's "A re-spec on `opus` is deferred"; `commands/upgrade.md`; `agents/spec-gate.md` frontmatter description; `docs/guide.md` spec-gate and re-spec passages, including the SG to T edge. The implementer re-checks these only when its own edits change their premise.
- No test is added or edited: the change is prompt wording and CLAUDE.md bars wording tests.

**Out of scope:** skipping the spec-gate round after an all-mechanical re-spec (changes the Gate order state machine; the owner decides it separately); having spec-gate or review edit the ticket; the RCA of what each bounce cost (the three ENG-141 reports are the evidence here).

## Diagrams

Prompt wording in one component, no control loop or state change; no diagram required.

## Acceptance criteria

- [ ] (respec 1) `agents/ticket.md` tells the ticket agent, for every risk (`low` included) in both modes, to search for and list every site of the docs, tests and rule statements a change affects in Scope before handing back, and states that "grep and fix each" is not a Scope line; the `low` self-check text is otherwise unchanged.
- [ ] `agents/ticket.md` Re-spec step says a finding that names one site triggers a search of the whole pattern and every site found is folded in.
- [ ] (respec 1) `agents/ticket.md` Re-spec mode says a gap marked `mechanical` is applied as its stated fix plus the pattern search without step 2's re-exploration, and no Re-spec step tells the agent to re-explore the cause of a `mechanical` gap; other findings keep step 2.
- [ ] `agents/spec-gate.md` says to name every missing site in one report (items 2, 11, 17) and defines `mechanical` with the three fix kinds and the no-decision condition, and a `mechanical` gap carries the exact fix; `owner` marking is kept.
- [ ] (respec 1) `commands/manage.md` defines the re-spec model condition once, in the Risk and model choice `ticket` row (`sonnet` when every finding in the launch is a decided answer, a design change, a tech-lead test case, or a `mechanical` gap; `opus` otherwise), the row no longer carries a separate "gate's own wording fixes" case, and Owner answers and Re-spec route defer to that row rather than naming a model for gate gaps themselves; the spec check after the re-spec is kept.
- [ ] (respec 2) No prompt or doc under `agents/`, `commands/`, `pipelines/`, `references/` or `docs/` says a `standard` or `high` ticket agent runs none of spec-gate's items, states a gap format without the `mechanical` mark, or names a re-spec model for gate gaps or owner answers that differs from the Risk and model choice `ticket` row.
- [ ] Pre-existing tests keep their assertions and pass (`commands.acceptance`); `ticket-lint.py` and `commands.lint` are clean.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: Scope said the listing step was `standard`/`high` while a criterion said every risk; no `agents/ticket.md` Re-spec step 2 edit for the `mechanical` path; the sonnet condition left an answer plus `mechanical` gaps, and mixed findings, undefined, and overlapped the row's "gate's own wording fixes".
- Changed: listing applies to every risk; added the Re-spec step 2 edit and its criterion; one sonnet condition defined in the Risk and model choice row, with Owner answers and Re-spec route deferring to it; `designer` dropped from the gap marks.
- No branch exists; nothing to keep.

## Re-spec 2 - 2026-11-22

- Underspecified: the Docs and statements bullet delegated a "search and update each" instead of listing the sites; the Owner answers bullet's own "on `sonnet`" statement, the Lint section's `standard`/`high` skip sentence, and Report back were not addressed.
- Changed: Scope lists each site to edit (Lint skip sentence, both Owner answers model statements) and the checked-no-edit sites, decides Report back needs no line and the SendMessage sentence needs no edit; criterion 6 is a property.
- No branch exists; nothing to keep.

## Rework 1 - 2026-11-22 (review, text)

Findings: review-8 at tip f0539d22f4bdb387a6b82002b9de17c200c2ed3d (no earlier gate beyond spec-gate READY).
- `agents/spec-gate.md:130` (text): "Any other gap stays unmarked." contradicts "Mark gaps only the owner can close as `owner`." Scope says unmarked or marked `owner` when only the owner can close it.

Required fixes:
- [x] In `agents/spec-gate.md` replace the sentence "Any other gap stays unmarked." with: "Any other gap stays unmarked, or is marked `owner` when only the owner can close it."
