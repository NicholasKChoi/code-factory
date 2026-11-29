# ENG-193: Forbid env-var skips and branches in acceptance specs, and count skips as not-passed

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 30 (prose in `references/common.md` Tests, `agents/acceptance-test.md` Write and Run and Report back, `agents/suite.md` Run and Report back, `agents/implementer.md` acceptance-spec paragraph; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #264; discovery report `discovery/standalone-2026-11-29-2.md`

## Context

In a repo using the factory (game-mvp), 10 of 16 acceptance-pack tests were skipped because each spec skipped or branched on an environment variable that `commands.acceptanceSetup` exports. The gate then ran without the setup, or the run reported a pass while the specs exercised nothing. Nothing in `agents/acceptance-test.md` Write, `agents/suite.md`, or `references/common.md` Tests forbids such a spec or says a skipped test is not a pass.

This changes only factory prompt text; no rendered output, script, or test assertion the owner sees changes.

## Scope

- `references/common.md` Tests: add one rule. An acceptance or unit test never skips, or takes a different path, on an environment variable, flag, or asset that `REPO.md` `commands.acceptanceSetup` (or `shellSetup`) can set or provide. The setup runs before the test; a test that needs it fails loudly when it is absent. A skip is allowed only for a condition no factory config can set (an OS the code does not support, for example), and it states that condition.
- `agents/acceptance-test.md`: Write states the rule (by pointing at common.md Tests) for every spec it writes. Run states that a skipped test is not a pass: the report lists each skipped test of the run and the cause, and a skip caused by a missing setup export is a BLOCKER (harness not provisioned) rather than a PASS. Report back gains the skipped-test list.
- `agents/implementer.md`: the acceptance-spec paragraph (the single-file run with `commands.acceptanceSetup` first) states that a skipped result for the spec is not a pass and is reported as `blocked`, matching the existing "never skip it silently" line.
- `agents/suite.md`: Run step 3 runs `commands.acceptanceSetup` whenever it is set (not only "if the unit suite needs it"), so env-gated tests run. Classification and Report back state that a skipped test is listed with its cause, and a skip caused by a missing setup export is `environmental`, not part of a PASS count.
- Statements of the rule searched in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`: `agents/acceptance-test.md`, `agents/suite.md`, `agents/implementer.md`, and `references/common.md` are the sites found; `docs/guide.md` describes the acceptance gate only in general terms and is checked, edited only if it states a pass without setup or skips. Tests under `tests/acceptance/` assert none of this wording and are unaffected.

**Out of scope:** the game-mvp repo's own specs; any script or test change; `agents/review.md`; a new `REPO.md` field.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `references/common.md` Tests states the rule once: no skip or branch on an environment variable, flag, or asset that `commands.acceptanceSetup` or `shellSetup` can provide; the test fails when its prerequisite is absent. Review reads it against the text.
- [ ] `agents/acceptance-test.md` and `agents/implementer.md` apply that rule to the specs they write, and both treat a skipped spec as not passed (acceptance-test: BLOCKER when the cause is a missing setup export; implementer: `blocked`). Review reads it against the text.
- [ ] `agents/acceptance-test.md` Report back and `agents/suite.md` Report back list each skipped test with its cause, and neither verdict PASS counts a setup-caused skip as passed. Review reads it against the text.
- [ ] `agents/suite.md` Run runs `commands.acceptanceSetup` whenever it is set. Review reads it against the text.
- [ ] Every statement of the pass/skip rule across `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` agrees with the others (no file still says a skip counts as a pass or setup is run only conditionally).
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
