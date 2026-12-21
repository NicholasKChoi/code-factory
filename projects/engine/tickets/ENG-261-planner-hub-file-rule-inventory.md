# ENG-261: Planner inventories a hub file's rules before planning a refactor milestone

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 25 (prose added to the Plan section of `agents/planner.md`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md standalone chore "Planner: when a milestone mostly refactors one hub file" (owner via session, 2026-12-20)

## Context

M6 shrank `commands/manage.md` through 15 tickets that cost about $115, with 22 re-specs, 12 of them spec-gate finding rules or edge cases the outlines never listed, one round at a time. `agents/planner.md` Plan sizes outlines by lines of business logic only, so a milestone that mostly moves prose out of one file gets many small prose tickets whose spec each re-discovers part of the file's rules.

## Scope

This changes no behavior of the product, the gates, or any script, and adds nothing to the plan file's required tables. It adds planning guidance to `agents/planner.md` that applies only when a milestone mostly refactors one hub file; for any other milestone the planner's output is unchanged.

1. In `agents/planner.md` Plan, add a rule for a milestone whose criteria mostly cut, split, or move the content of one file (the example is shrinking `commands/manage.md`). Before outlining, the planner reads that file at `origin/<baseBranch>` and produces a numbered inventory of its rules, edge cases, and the other files that cite its headings, and writes the inventory into the plan file as an extra `## Rule inventory` section placed after `## Criteria coverage`.
2. The same rule tells the planner to plan fewer, larger outlines for such a milestone. The size bound for an outline in that case is the one unit a split would tear rule already in Plan, here "one section family of the hub file", up to the existing ~800-line ceiling, and each outline lists the rule ids it moves.
3. The same rule tells the planner that each outline maps every rule id it moves to the acceptance test case (or script test) that will prove the rule still holds, so a ticket author and review check the mapping instead of re-reading prose. A rule that no test can prove is marked review-read in the mapping.
4. Docs and comments the change could make untrue, found by searching `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and `tests/` for the planner's sizing statement ("200 to 400 lines") and the plan file's section list: `agents/implementer.md` states the same ~200 to 400 target for an implementer and stays as is; `pipelines/milestone.md` stage 2 describes what the planner returns and does not list plan sections, so it needs no edit unless it enumerates them. The implementer repeats the search and edits each statement the new rule contradicts. No test pins the planner's wording (`tests/acceptance/test_agent_cap_guard.py` only lists agent names).

**Out of scope:** skipping spec-gate re-runs on prose-only moves (the backlog item's third clause): that changes a gate's trigger, touches `commands/manage.md` and `agents/spec-gate.md`, and needs a design decision, so it stays a separate backlog item; any change to `agents/ticket.md` or `agents/spec-gate.md`; scripts; the plan file's existing tables; existing plans and tickets.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/planner.md` states, for a milestone that mostly refactors one hub file, that the planner writes a numbered `## Rule inventory` of the file's rules before outlining, plans fewer larger outlines bounded by section family, and has each outline map the rule ids it moves to test cases (review reads: the three requirements each appear once, in Plan).
- [ ] The rule is conditioned on the hub-file case, and the planner's existing outline sizing, the plan template's tables, and the Report back section are unchanged for other milestones (review reads the diff: additions only inside Plan, no edited existing line apart from any sizing line the new rule must qualify).
- [ ] No other agent, command, pipeline, or reference file states a planner rule the new text contradicts (review reads the search result the implementer records in its report).
- [ ] `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` and the same command with `-p 'test_allow_coverage.py'` pass, and no test assertion is edited.
- [ ] No INVARIANTS.md regressions

## Open questions

none
