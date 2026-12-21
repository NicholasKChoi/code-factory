# ENG-261 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-261-planner-hub-file-rule-inventory.md

Summary: "Planner inventories a hub file's rules before planning a refactor milestone". Component agents, Type Chore, Milestone none, Risk standard (adjacent invariants: Rules agree across agents, Merging stays gated, Plugin paths stay portable), about 25 lines of prose, no dependencies. Scope adds one conditional rule to `agents/planner.md` Plan: for a milestone that mostly refactors one hub file, (1) write a numbered `## Rule inventory` section before outlining, (2) plan fewer, larger outlines bounded by section family (up to the existing ~800 ceiling), (3) each outline maps the rule ids it moves to test cases. Criteria are review-read for the prompt text, plus the load-budget and allow-coverage tests passing with no assertion edited.

Judgement calls:
- The backlog item's third clause (skip spec-gate re-runs on prose-only moves) is left out of Scope. It changes a gate's trigger across `commands/manage.md` and `agents/spec-gate.md` and needs a design decision. Filing it as its own backlog item is advised.
- Type Chore: the new text is planner guidance that applies only to hub-file milestones. It adds no required plan table or script, and the plan output for other milestones is unchanged. The extra `## Rule inventory` section does appear in the plan file for hub-file milestones. If the manager reads that as an owner-visible change, the ticket is new behavior with Milestone none, and the answer is NEEDS_DESIGN.
- Lint warnings: `sibling-overlap` with ENG-258 on `README.md` and `commands/manage.md`. ENG-261 only searches those files for statements the change makes untrue and edits `agents/planner.md`, so it can run in parallel with ENG-258. Three `review-only` warnings stand because the criteria are on agent prompt text, which no test can run.
- Searches: the planner's sizing statement appears in `agents/implementer.md`, which is a different role and stays as is. No test pins planner wording.
- Diagrams: none. No scratch checkout was made.

Open questions: none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-261-planner-hub-file-rule-inventory.md
risk: standard
questions: 0
