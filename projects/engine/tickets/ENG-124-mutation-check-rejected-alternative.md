# ENG-124: Mutation checks include the rejected alternative as a working implementation

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**`, `references/**` match `agents/implementer.md`, `agents/acceptance-test.md`, `references/common.md`: the mutation rule must read the same in the shared Tests section and in both agents that run or report mutation checks)
- **Unverified assumptions**: none
- **LOC estimate**: 20 (prose only: `references/common.md` Tests, `agents/implementer.md` Unit tests and Report back, `agents/acceptance-test.md` Report back, `CHANGELOG.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #176; discovery/standalone-2026-11-21-12.md item 4

## Context

Implementer mutation records list breaks the tests catch (wrong order, corrupted input) while the realistic wrong implementation, the alternative the criterion or test name rejects, still passes, so review bounces the branch (rework on several earlier tickets in the issue's evidence). `references/common.md` Tests and `agents/implementer.md` Unit tests say what to break (flip a condition, drop a call, return early) but never require one break to be the rejected alternative, and the implementer's Report back records only "the break you made". This changes prompt prose only: no behavior the factory's users see, no script.

## Scope

- `references/common.md` Tests, in the mutation-check paragraph: when a criterion or a test's name states a choice (by name, not time; whole text, not substring; the parsed field, not the raw input; one segment, not any), at least one mutation for that test is the rejected alternative, written as a working implementation of it (not a corrupted input or a crash). On a Bug ticket, one mutation reproduces the base's behavior.
- `agents/implementer.md`: the Unit tests mutation paragraph points at or repeats that rule once (state it in common.md and have the agent paragraph refer to it, or keep the two statements identical); Report back, Mutation checks item: for each stated choice, name the alternative substituted. The acceptance-spec and Bug regression-at-base paragraphs stay as they are.
- `agents/acceptance-test.md` Report back, Mutation checks item: the same "name the alternative substituted for each stated choice" addition, since it follows the same common.md rule.
- Other statements of the mutation rule: grep `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` for "mutation" and fix any that the change makes untrue; the search at ticket time found `agents/review.md` and `agents/spec-gate.md` mentions that only consume or check the record, so expect no change there.
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** running mutation checks in a scratch checkout (separate item), keying the report by break instead of by test (separate item), any script, test of prompt wording (CLAUDE.md forbids one), changes to review's checks.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `references/common.md` Tests requires, for a criterion or test name that states a choice, at least one mutation that is the rejected alternative written as a working implementation of it, and on a Bug ticket one mutation that reproduces the base's behavior.
- [ ] `agents/implementer.md` and `agents/acceptance-test.md` Report back each tell the agent to name, per stated choice, the alternative it substituted; the implementer's Unit tests paragraph does not contradict the common.md rule.
- [ ] No agent, command, pipeline, reference, or doc states the mutation rule in a way the change makes untrue.
- [ ] `python3 -m unittest discover -s bot/tests` and `python3 -m unittest discover -s tests/acceptance` pass with every pre-existing test keeping its assertions; no test asserts prompt wording.
- [ ] No INVARIANTS.md regressions

## Open questions

none
