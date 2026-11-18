# ENG-090: Make the designer trace every caller of a new contract to the arguments it has

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 12 (prose in `agents/designer.md`, plus one clause in `agents/planner.md` if it restates the designer's rule list; no business logic)
- **Depends on**: ENG-084
- **On merge**: none
- **Source**: GitHub issue #42; discovery report discovery/standalone-2026-11-17-4.md item 3

## Context

When a design adds or changes a contract (a script's arguments, an agent's required inputs, a function signature, a file format), `agents/designer.md` has the designer fix its names and shapes but does not tell it to check every caller against it. ENG-006 reworked three times for that: a scratch clone had no local base branch, discovery was launched without `PROJECT_DIR`, and `/code-factory:init` step 5 launched discovery with no project at all. Each caller lacked an input the new contract required. This ticket changes prompt prose only, so the Chore adds no behavior the owner sees; the effect is fewer designer passes and re-specs. The `references/common.md` contradiction the issue also cites is already fixed at the base (common.md makes `PROJECT_DIR` optional for discovery), so only the process rule remains. `ENG-084` edits the same file (the Behavior rules bullet and the "Check before reporting" list); this ticket lands after it.

## Scope

- `agents/designer.md`, "Write": add a bullet that for each contract the design adds or changes (a script's arguments or environment, an agent's required inputs, a function signature at a seam, a file or message format), the design lists every caller or launch site and, per caller, which of the contract's inputs that caller has at the point of the call and where it gets each. A caller that lacks an input gets a stated rule: the input becomes optional with the behavior when it is absent, or the caller changes, and the doc names that caller change. Callers are found by reading the code (`grep` the name and the launch sites in `commands/`, `agents/`, `pipelines/`, `scripts/`, plus first-run and error paths that run before state exists), not from memory of how it is usually called.
- `agents/designer.md`, "Check before reporting": add one check line that the doc has that caller table for every new or changed contract, so the Write rule and the check list agree. Place it consistently with the check line `ENG-084` adds there.
- `agents/planner.md` (the line listing the design questions an outline's author would hit): add the caller-lacks-an-input case only if that list restates the designer's rule list; follow the wording `ENG-084` leaves there. Grep `agents/`, `commands/`, `pipelines/`, `references/`, `templates/DESIGN.md` for other restatements of the designer's checklist and update only those (INVARIANTS.md, Rules agree across agents).
- Existing tests: no test reads `agents/designer.md` or `agents/planner.md` prose (grep `tests/` and `bot/tests/`); none depend on the change.
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** the name-addressed-target occupant enumeration (`ENG-084`); changing `agents/ticket.md`, spec-gate's procedure, or any script; re-writing designs already approved; the `common.md` discovery/`PROJECT_DIR` wording (already fixed).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/designer.md` tells the designer, for each contract it adds or changes, to list every caller or launch site and what inputs each has, and to state a rule (input optional with absent behavior, or a named caller change) for any caller that lacks one. It says to find callers by reading the code, including paths that run before state exists.
- [ ] The designer's "Check before reporting" list has a matching check, so the Write rule and the check cannot disagree.
- [ ] Every other agent, command, pipeline or reference that restates the designer's rule checklist names the same cases as `agents/designer.md` after both this ticket and `ENG-084`, or states in one sentence why it does not restate the caller case.
- [ ] The wording is generic to any contract; it names no repo script or agent as the rule (the ENG-006 discovery launch may appear only as an example, if at all).
- [ ] The `ENG-084` text in `agents/designer.md` is intact (this ticket adds to it, does not rewrite it).
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.unit` pass.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-17 (review, text)

Review ENG-090-review-4 bounced tip 230563b083fb6e9d73196a9bac63196158a53aed. One blocking finding, text-only:

1. `agents/designer.md:50-52`: the rule searches only this plugin's own folders (`commands/`, `agents/`, `pipelines/`, `scripts/`) but designer.md runs on every repo the factory works on, so it misses callers elsewhere and fails "generic to any contract"; the sentence ending is also ungrammatical.

Required fixes:
- [x] (text) `agents/designer.md:50-52`: replace the sentence that lists those folders with exactly: "Find callers by reading the code, not from memory of how the contract is usually called: grep the name across the repo, including every launch site (a command, agent, pipeline, or script that invokes it), and include first-run and error paths that run before state exists."
