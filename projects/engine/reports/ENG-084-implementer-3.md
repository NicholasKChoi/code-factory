# ENG-084 implementer report

Branch eng-084-designer-target-occupants, base main (1d2460b). Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-084-designer-target-occupants. Status: needs_review.

Files:
- agents/designer.md: new Write bullet (occupant kinds per name-addressed target) and a matching Check before reporting line.
- agents/planner.md: design-question list adds the occupant case.
- templates/DESIGN.md: Behavior rules comment adds the occupant case (restated the list).
- CHANGELOG.md: Unreleased entry.

spec-gate.md and common.md do not restate the list (grep for ordering/conflict/no-target/pause found only designer, planner, DESIGN.md).

Tests: prose only; no tests added. Lint passes (exit 0); commands.unit: 83 tests OK (21 skipped, discord.py absent). No pre-existing tests edited. No mutation checks (no tests).
Doc claims: new sentences list the six kinds from the ticket; no repo script named.
Invariant check: Rules agree across agents upheld (designer, planner, DESIGN.md name the same set).
Unverified assumptions added: none. Out-of-scope findings: none.
