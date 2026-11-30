# ENG-193 review 8

Branch `eng-193-no-env-skip-in-acceptance-specs`, tip 448a7a0a2684ddcd0367e04a84b3758a8bfe49dd, reviewed
as `git diff origin/main...HEAD` (one commit). Full review (first review of this ticket). Files changed:
`references/common.md`, `agents/acceptance-test.md`, `agents/implementer.md`, `agents/suite.md`.

## Blocking findings

- agents/suite.md:54-58, agents/acceptance-test.md:76-78 - contract (rules agree across agents) - a skip
  whose cause is neither a missing setup export nor a permitted, stated condition has no verdict in
  suite or acceptance-test. Implementer (agents/implementer.md:90-92) makes that case `blocked` ("or no
  permitted condition is stated"); acceptance-test names only the setup-caused BLOCKER and the
  permitted-skip pass; suite opens its PASS bullet with "A skipped test is not a pass" but then names
  only the permitted PASS and the setup-caused BLOCKER. This repo hits the case on every local suite
  run: `commands.unit` runs `bot/tests`, and `bot/tests/test_discord.py:99,123,239,275,362,507,551` skip
  with "discord.py not installed" (REPO.md Tooling gaps). That is not a setup export
  (`acceptanceSetup` is empty), and under the new common.md rule (references/common.md:198-202) it is
  permitted only if no factory config (`shellSetup`) can install discord.py, which nothing decides. A
  haiku suite gate can read it as BLOCKER, and manage.md:1544 turns that into `blocked` for the whole
  batch, or as PASS. The ticket's Scope gives suite and acceptance-test only the two cases, so the
  implementation follows the ticket and the gap is in the spec. Direction: see Spec gaps.

## Acceptance criteria

1. common.md Tests states the rule once - pass. references/common.md:198-202: no skip or different path
   on an env var, flag, or asset `commands.acceptanceSetup` or `commands.shellSetup` can set or provide;
   "a test that needs it fails loudly when it is absent"; the permitted-condition exception states its
   condition. Stated once (the other files cite "(common.md, Tests)").
2. acceptance-test and implementer apply the rule and treat a skip as not passed - pass.
   acceptance-test.md:65-66 (Write) and 76-78 (BLOCKER on a missing setup export); implementer.md:87-92
   (rule cited, `blocked` on a setup-caused or unstated skip).
3. Report back lists skips; setup-caused skip is BLOCKER; permitted skip listed and not blocking - pass
   for the two named cases. acceptance-test.md:99-100; suite.md:54-58 (BLOCKER with no `fail:` line,
   which verdict.py's suite rule allows; `sha:` stays optional on BLOCKER). The third case is the
   blocking finding above.
4. Setup runs whenever set, in the same `run.sh` command, setup first - pass. suite.md:24-26 (no longer
   conditional), acceptance-test.md:70-71, implementer.md:83-86, common.md:141-143 (Processes),
   common.md:231-234 (mutation step 3).
5. Every statement of the pass/skip rule agrees - fail. Implementer blocks an unstated-cause skip;
   suite and acceptance-test leave it undecided (blocking finding). No file still says a skip is a pass
   or that setup runs conditionally: grep of `agents/ commands/ pipelines/ references/ docs/ README.md`
   for `acceptanceSetup` and skip/pass wording finds only the four edited files; docs/guide.md has no
   statement of either.
6. Pre-existing tests keep their assertions; lint and acceptance pass - pass for tests and lint,
   `unverified` for acceptance. No test file changed (`git diff --name-only`); `commands.lint` exit 0 in
   the scratch (shellcheck present). Review runs no `commands.acceptance` and the implementer did not
   run it; no test reads the edited files (grep of `tests/ bot/tests/ scripts/` for the four file names
   finds only a header comment in scripts/tree-record.sh:3), so a failure from this diff is not expected.
7. No INVARIANTS.md regressions - see Invariants.

## Invariants touched

- Rules agree across agents - does not fully hold: the unstated-cause skip verdict differs between
  implementer and suite/acceptance-test (blocking finding). Everything else the diff states (BLOCKER vs
  `blocked` split for setup-caused skips, one `run.sh` command setup-first) agrees across all four files
  and with manage.md routing (manage.md:797 acceptance-test BLOCKER -> `blocked`; manage.md:1544 suite
  BLOCKER -> `blocked`).
- Merging stays gated - holds; no gh calls added.
- Plugin paths stay portable - holds; no plugin path added.
- State upgrades are never skipped - not touched (no REPO.md field or template change).

## Contract and checklist

- spec-checklist: Key surfaces names match (`commands.acceptanceSetup`, `commands.shellSetup`), except
  the note on acceptance-test.md:66 below. Nothing out of scope implemented (no script, test, review.md,
  or REPO.md change). No open question answered with a constant. Engine-invariants items as above.
- Chore check: the diff changes gate verdicts the owner sees. A suite or acceptance run that passed at
  the base with a setup-caused skip now returns BLOCKER, which manage.md routes to `blocked` and Needs
  you. Under the Chore rule (no owner-visible behavior change), this change cannot be made as a Chore.
  That is a spec gap (below), not an implementer defect.
- Mutation record: `mutation-items.sh <task checkout> origin/main` printed no items (exit 0); the
  implementer's "None" record matches.
- Doc claims: every added sentence checked against the files it names. "exports from one `run.sh` call
  do not reach the next" is true of scripts/run.sh (each call is its own shell). The suite BLOCKER "with
  no `fail:` line" matches verdict.py's suite rule.

## Linter

`commands.lint` run in the scratch via run.sh: exit 0, no output.

## Bot reconciliation

REPO.md has no `reviewBot` block; section skipped.

## Non-blocking notes

- agents/acceptance-test.md:66 - says bare `shellSetup`; every other statement (common.md:199, suite.md:21)
  says `commands.shellSetup`. Use `commands.shellSetup`.
- agents/suite.md:23-24 - setup used to run before codegen; now codegen (step 3) runs without the setup's
  exports. The ticket does not cover codegen, and this repo's codegen is empty, but a repo whose codegen
  needs a setup export would lose it. Worth stating in the re-spec.
- agents/suite.md:59 - the BLOCKER bullet still reads "the suite could not run", while line 57 adds a
  BLOCKER for a run that ran. The two bullets read fine together, but folding them into one would be
  clearer.

## Coverage

Reviewed all four changed files in full context (suite.md entire; acceptance-test.md Write through
Report back; implementer.md acceptance-spec paragraph; common.md Processes, Tests, mutation steps).
Cross-checked against verdict.py's suite and acceptance-test rules, manage.md suite and acceptance-test
routing, docs/guide.md, templates/REPO.md, and the bot and acceptance tests' skip decorators. REPO.md
Review checklist: Every diff steps applied (no REPO.md field change; no migration needed; no plugin
path; rules-agree grep done); Engine prompts section applied (each new step's runner and inputs traced:
`run.sh` and the `commands.*` values are available to all three agents). No UI; no `commands.preview`;
UI inspection not applicable. LSP not used (prose only).

## Spec gaps

- Suite and acceptance-test must give the verdict for a skip whose cause is neither a missing setup export nor a permitted, stated condition (common.md Tests). Implementer already makes it `blocked`. Proposed: BLOCKER in both, matching implementer. The spec must also decide whether this repo's `bot/tests/test_discord.py` skips ("discord.py not installed", REPO.md Tooling gaps) are a permitted condition, since `shellSetup` in a sandbox without `python3-venv` may not be able to install it. If they are not permitted, every local suite run here goes BLOCKER -> `blocked`. [mechanical]
- The ticket is typed Chore, but it changes gate verdicts the owner sees (a run with a setup-caused skip went from PASS to BLOCKER -> `blocked`), so it does not meet the Chore rule. Retype it (Feature, so acceptance-test's Chore skip and the Chore no-behavior-change check stop applying), or say why gate verdicts are not owner-visible behavior. [mechanical]

## Verdict
verdict: NEEDS_SPEC
tip: 448a7a0a2684ddcd0367e04a84b3758a8bfe49dd
