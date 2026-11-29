# ENG-193: Forbid env-var skips and branches in acceptance specs, and count skips as not-passed

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 30 (prose in `references/common.md` Tests and Processes, `agents/acceptance-test.md` Write and Run and Report back, `agents/suite.md` Run and Report back, `agents/implementer.md` acceptance-spec paragraph; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #264; discovery report `discovery/standalone-2026-11-29-2.md`

## Context

In a repo using the factory (game-mvp), 10 of 16 acceptance-pack tests were skipped because each spec skipped or branched on an environment variable that `commands.acceptanceSetup` exports. The gate then ran without the setup, or the run reported a pass while the specs exercised nothing. Nothing in `agents/acceptance-test.md` Write, `agents/suite.md`, or `references/common.md` Tests forbids such a spec or says a skipped test is not a pass.

This changes only factory prompt text; no rendered output, script, or test assertion the owner sees changes.

## Scope

- `references/common.md` Tests: add one rule. An acceptance or unit test never skips, or takes a different path, on an environment variable, flag, or asset that `REPO.md` `commands.acceptanceSetup` (or `shellSetup`) can set or provide. The setup runs before the test; a test that needs it fails loudly when it is absent. A skip is allowed only for a condition no factory config can set (an OS the code does not support, for example), and it states that condition.
- `references/common.md` Processes (the implementer's single-file acceptance-spec run) and Tests mutation step 3 (provisioning the scratch): both now describe `commands.acceptanceSetup` and the spec run as separate steps; each states that setup and the spec run go in one `run.sh` command, setup first, because exports from one `run.sh` call do not reach the next.
- `agents/acceptance-test.md`: Write states the rule (by pointing at common.md Tests) for every spec it writes. Run states that a skipped test is not a pass: the report lists each skipped test of the run and the cause, and a skip caused by a missing setup export is a BLOCKER (harness not provisioned) rather than a PASS. A skip whose cause is a permitted, stated condition (common.md Tests) is listed with that condition and does not block. Report back gains the skipped-test list. Run puts `commands.acceptanceSetup` and the test command in one `run.sh` command, setup first (`<setup> && <test>`), because exports from one `run.sh` call do not reach the next.
- `agents/implementer.md`: the acceptance-spec paragraph (the single-file run with `commands.acceptanceSetup` first) states that a skipped result for the spec is not a pass and is reported as `blocked` when its cause is a missing setup export or no stated permitted condition; a skip with a permitted, stated condition (common.md Tests) is reported as skipped with that condition, not `blocked`. It matches the existing "never skip it silently" line, and runs setup and the spec in one `run.sh` command, setup first.
- `agents/suite.md`: Run step 3 no longer runs `commands.acceptanceSetup` only "if the unit suite needs it": whenever it is set, the unit-suite command (step 4) runs in the same `run.sh` command as the setup, setup first, so its exports reach the tests (separate calls would lose them). Report back lists every skipped test with its cause. Verdict for a suite that otherwise ran green: a skip caused by a missing setup export is a BLOCKER (harness not provisioned; no `fail:` line, since `environmental` is a FAIL class), and a skip with a permitted, stated cause is PASS with the skip listed. `commands/manage.md` routing for suite BLOCKER and PASS is unchanged. The bot tests this repo's `commands.unit` skips without discord.py are in scope of the common.md rule only when `shellSetup` can install it; this ticket does not change this repo's REPO.md.
- Statements of the rule searched in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`: `agents/acceptance-test.md`, `agents/suite.md`, `agents/implementer.md`, and `references/common.md` (Tests, Processes, mutation step 3) are the sites found; `docs/guide.md` describes the acceptance gate only in general terms and is checked, edited only if it states a pass without setup or skips. Tests under `tests/acceptance/` assert none of this wording and are unaffected.

**Out of scope:** the game-mvp repo's own specs; any script or test change; `agents/review.md`; a new `REPO.md` field.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `references/common.md` Tests states the rule once: no skip or branch on an environment variable, flag, or asset that `commands.acceptanceSetup` or `shellSetup` can provide; the test fails when its prerequisite is absent. Review reads it against the text.
- [ ] `agents/acceptance-test.md` and `agents/implementer.md` apply that rule to the specs they write, and both treat a skipped spec as not passed (acceptance-test: BLOCKER when the cause is a missing setup export; implementer: `blocked`). Review reads it against the text.
- [ ] `agents/acceptance-test.md` Report back and `agents/suite.md` Report back list each skipped test with its cause, and a setup-caused skip is a BLOCKER in both, never a PASS; a permitted, stated skip is listed and does not block. Review reads it against the text.
- [ ] `agents/suite.md` Run runs `commands.acceptanceSetup` whenever it is set, in the same `run.sh` command as the tests; `agents/acceptance-test.md`, `agents/implementer.md`, and `references/common.md` (Processes single-file run, Tests mutation step 3) do the same. Review reads it against the text. (respec 2)
- [ ] Every statement of the pass/skip rule across `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` agrees with the others (no file still says a skip counts as a pass or setup is run only conditionally).
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: the verdict for a setup-caused versus a permitted skip (suite, implementer), and how setup exports reach the test run.
- Changed: Scope and criteria now give BLOCKER for a setup-caused skip, PASS or non-`blocked` for a permitted stated skip, and one `run.sh` command (setup first) in all three agents. (respec 1)
- No branch work exists; nothing stands.

## Re-spec 2 - 2026-11-29

- Underspecified: `references/common.md` Processes and Tests mutation step 3 still described setup and the spec run as separate steps.
- Changed: both added to Scope with the one-`run.sh`, setup-first rule; criterion 4 covers them. (respec 2)
- No branch work exists; nothing stands.
