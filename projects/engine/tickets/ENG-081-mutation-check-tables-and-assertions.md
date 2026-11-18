# ENG-081: Mutation-check each table row, named claim, and assertion

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (the mutation rule is stated in implementer, acceptance-test, and common.md Tests, and review judges against it)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (a few sentences in three prompt/reference texts; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #41; discovery report `.claude/code-factory/discovery/standalone-2026-11-17-4.md` (the path the launch prompt gave under `reports/discovery/` does not exist; the report is at this state-dir path)

## Context

The implementer's mutation rule (`agents/implementer.md`, the paragraph "For each test you write, break the production code it covers") and the acceptance-test one (`agents/acceptance-test.md`, "For each passing test you wrote, break the production code") take a whole test as the unit. A table test, or a test whose name claims two cases, passes the check when one break is caught by one row, so a dead row, an unfulfilled claim in the name, or an assertion that cannot fail inside a live test escapes. Review caught three such cases in the engine project by mutating the specific row. Chore: no behavior the owner sees changes; this is prompt text only.

## Scope

- `agents/implementer.md`: restate the rule's unit as each test, each row of a table test, each case the test's name claims, and each assertion. A break is confirmed to fail on that row's or case's own assertion, not a setup error, a timeout, another row, or another assertion. An assertion no break can fail is deleted. Update the "Mutation checks" line under Report back to report per row or claimed case.
- `agents/acceptance-test.md`: the same restatement in the paragraph after the test run, and in its Report back "Mutation checks" line. Keep its existing undo steps (`git checkout`, `git diff --exit-code` on non-test files).
- `references/common.md`, Tests: add the same unit in one short sentence, since the issue names it and implementer, acceptance-test, and review all read it. State it once there if the two agent texts can point to it without losing the rule; otherwise keep the agent statements and make the common.md sentence agree.
- Check `agents/review.md` ("Always blocking" test bullet) and `agents/tech-lead.md`/`agents/spec-gate.md` for statements of the mutation unit; update any that say "per test" so the rules agree. Review's rule that a mutation check another assertion caught does not downgrade a finding stays.
- `CHANGELOG.md` under `## Unreleased`: one entry. No `REPO.md` field or state format changes, so no migration.

**Out of scope:** changing review's blocking rules; changing how Bug regression tests run against the base; any script change; capping mutation runs for large tables.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/implementer.md` states that the mutation break is made and checked separately for each table row, each case a test name claims, and each assertion, and that an assertion no break can fail is deleted.
- [ ] `agents/acceptance-test.md` states the same unit, with its undo steps kept.
- [ ] Each Report back "Mutation checks" line in implementer and acceptance-test asks for the break per row or claimed case, with the assertion that failed.
- [ ] `references/common.md` Tests and every other agent text that states the mutation unit (review, tech-lead, spec-gate where present) agree with the implementer wording; none still says the unit is a whole test.
- [ ] `CHANGELOG.md` has an `## Unreleased` entry describing the change.
- [ ] `bash -n` and `shellcheck` are unaffected (no script changes); no text refers to a plugin file by absolute path.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-17 (review, text)

Findings:
- `references/common.md:195-196` (text): the new sentence says a dead row or assertion "is deleted", but the implementer and acceptance-test agents say a row or claimed case that still passes "is rewritten or deleted", and it omits the claimed case.

Required fixes:
- [x] In `references/common.md` Tests, replace that sentence with exactly: "A mutation check covers each table row, each case a test's name claims, and each assertion, not the whole test: a row or claimed case that no break can fail is dead and is rewritten or deleted, and an assertion no break can fail is deleted."
