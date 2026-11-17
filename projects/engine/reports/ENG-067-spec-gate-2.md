# ENG-067 spec-gate 2

Verdict: READY

Read at origin/main (fetched).

## Gap closure from spec-gate 1

1. Overlap found while exploring: closed. Scope says the agent writes no ticket, the manager adds no row and relaunches after the sibling's agent finishes with the sibling's ticket path. A criterion covers it.
2. Order across pipelines: closed. Standalone items first, then docs items, each in BACKLOG.md order. This matches manage.md run step 0 (standalone stage, then docs stage), and a criterion covers it.
3. Unknown-file item: closed. Such an item is a barrier: it waits for every item ahead of it, and every item behind it waits for it. A criterion covers it.
4. Sibling draft with no branch: closed. agents/ticket.md reads the sibling ticket file, takes the end state from its Scope, and sets Depends on knowing the task waits for `integrated`. Context cites standalone.md delivery for that wait.

Notes 1 and 2 are folded in. The manage.md "Launch parallel agents together" (line ~165) exception is in Scope. The Context says graph.sh `add` accepts the `dependsOn`. I checked: graph.sh validates `dependsOn` only in `archive`, not in `add`.

## New checks

- Grounding holds. The "in parallel" wording is at pipelines/standalone.md `## ticket` and pipelines/docs.md `## ticket`. The manage.md run step 0 paragraph exists and states no order. A grep of commands, pipelines, agents and references finds no other tagged-item "in parallel" statement. init.md:202, discovery.md and manage.md:364 and :762 are unrelated, and milestone.md:124 is out of scope.
- Criteria are scenario-based, with no stale counts or quoted identifiers. No test depends on the prose.
- Risk `standard`, Invariants, On merge `none`, Unverified assumptions `none` and Depends on `none` are consistent. Size is about 40 lines of prose.
- Overlap with ENG-068 (ENG-068 depends on ENG-067): the ticket names it, so there is no throwaway work.
- No open questions.

## Notes (non-blocking)

- Edge: a sibling agent that ends with no row (item over ~400 lines, needs a design, or an overlap relaunch) while a later ticket already names it in `Depends on`. The row would then carry a dangling `dependsOn`. The implementer should state in the prose that the dependent agent is launched only after the sibling's ticket and row exist, or that the manager drops the dependency when the sibling gets no row.
- Expect a trivial rebase with ENG-068 on agents/ticket.md.
