# ENG-193: Forbid env-var skips and branches in acceptance specs, and count skips as not-passed

- **Type**: Bug
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable; No owner answer is lost
- **Unverified assumptions**: none
- **LOC estimate**: 40 (prose in `references/common.md` Tests and Processes, `agents/acceptance-test.md` Write and Run and Report back, `agents/suite.md` Run and Report back, `agents/implementer.md` acceptance-spec paragraph; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #264; discovery report `discovery/standalone-2026-11-29-2.md`

## Context

In a repo using the factory (game-mvp), 10 of 16 acceptance-pack tests were skipped because each spec skipped or branched on an environment variable that `commands.acceptanceSetup` exports, and the gate reported a pass while the specs exercised nothing. The cause is prose: `agents/acceptance-test.md` Write and Run, `agents/suite.md` Run (step 3 runs the setup only "if the unit suite needs it", in a separate call from the tests) and Report back, and `references/common.md` Tests neither forbid such a spec nor say a skipped test is not a pass. The fix is prose only (no script, migration, or code a test can run), so the criteria below are input scenarios the corrected prose must handle, and review checks them against the text.

Docs: `docs/guide.md` Agents

## Scope

One rule, one verdict table for skipped tests, one run shape. A skipped test is never a pass; its cause decides the verdict.

- `references/common.md` Tests: add the rule once. An acceptance or unit test never skips, or takes a different path, on an environment variable, flag, or asset that `REPO.md` `commands.acceptanceSetup` or `commands.shellSetup` can set or provide. The setup runs before the test; a test that needs it fails loudly when it is absent. A skip is a permitted condition only when no factory config can provide what it waits for (an OS the code does not support) or when `REPO.md` `## Tooling gaps` names the missing prerequisite as unavailable in the factory environment; a permitted skip states its condition. The bot tests this repo's `commands.unit` skips without discord.py ("discord.py not installed", `bot/tests/test_discord.py`) are a permitted condition by the second clause: `## Tooling gaps` names discord.py as not installed in a fresh sandbox. This ticket does not edit this repo's `REPO.md`.
- `references/common.md` Processes (the implementer's single-file acceptance-spec run) and Tests mutation step 3 (provisioning the scratch): both now describe `commands.acceptanceSetup` and the spec run as separate steps; each states that setup and the spec run go in one `run.sh` command, setup first, because exports from one `run.sh` call do not reach the next.
- Verdict for a skipped test, the same in all three agents, by cause:
  - a missing setup export (a `commands.acceptanceSetup` or `commands.shellSetup` value the test needs): acceptance-test and suite report BLOCKER (harness not provisioned; suite writes no `fail:` line, since `environmental` is a FAIL class); implementer reports `blocked`;
  - a permitted, stated condition (common.md Tests): the skip is listed with its condition and does not block (acceptance-test PASS, suite PASS, implementer reports it as skipped with the condition);
  - neither (the cause is unstated or unknown): acceptance-test and suite report BLOCKER, implementer `blocked`.
  `commands/manage.md` routing for a suite or acceptance-test BLOCKER and PASS is unchanged.
- `agents/acceptance-test.md`: Write states the rule (by pointing at common.md Tests) for every spec it writes, and says `commands.shellSetup` where it now says bare `shellSetup`. Run states that a skipped test is not a pass and gives the verdict table above. Report back gains the skipped-test list with each cause. Run puts `commands.acceptanceSetup` and the test command in one `run.sh` command, setup first (`<setup> && <test>`).
- `agents/implementer.md`: the acceptance-spec paragraph (the single-file run with `commands.acceptanceSetup` first) states the verdict table above for the spec it ran, matches the existing "never skip it silently" line, and runs setup and the spec in one `run.sh` command, setup first.
- `agents/suite.md`: Run step 3 no longer runs `commands.acceptanceSetup` only "if the unit suite needs it": whenever it is set, `commands.codegen` (when set) and the unit-suite command (step 4) run in the same `run.sh` command as the setup, setup first, so its exports reach both. Report back lists every skipped test with its cause and gives the verdict table above; the two BLOCKER bullets (the suite could not run; the suite ran but a skip was setup-caused or unexplained) are folded into one bullet.
- Statements of the rule searched in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`: `agents/acceptance-test.md`, `agents/suite.md`, `agents/implementer.md`, and `references/common.md` (Tests, Processes, mutation step 3) are the sites found; `docs/guide.md` describes the acceptance gate only in general terms and is checked, edited only if it states a pass without setup or skips. Tests under `tests/acceptance/` assert none of this wording and are unaffected.

**Out of scope:** the game-mvp repo's own specs; any script or test change; `agents/review.md`; a new `REPO.md` field; this repo's `REPO.md`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `references/common.md` Tests states the rule once: no skip or branch on an environment variable, flag, or asset that `commands.acceptanceSetup` or `commands.shellSetup` can provide; the test fails when its prerequisite is absent; a permitted skip is one no factory config can provide or one `## Tooling gaps` names as unavailable, and it states its condition. Review reads it against the text. (respec 3)
- [ ] Prose-only scenario, setup-caused skip: a suite or acceptance run where a spec skipped because an export `commands.acceptanceSetup` provides was unset. The base prose lets the run report PASS; the corrected prose makes acceptance-test and suite report BLOCKER (suite with no `fail:` line) and the implementer report `blocked`, each listing the skipped test and its cause. The implementer's report quotes the base prose (file and base SHA) and the changed prose for each of the four files; review treats a missing or non-discriminating record as a `test` finding. (respec 3)
- [ ] Prose-only scenario, unexplained skip: a run whose only skip has a cause that is neither a missing setup export nor a stated permitted condition. The base prose gives acceptance-test and suite no verdict for it; the corrected prose gives BLOCKER in both and `blocked` in the implementer, and all three say the same. (respec 3)
- [ ] Prose-only scenario, permitted skip: a local `commands.unit` run of this repo with discord.py not installed, so `bot/tests/test_discord.py` skips with "discord.py not installed". The corrected prose gives suite PASS with each skip listed and its condition (the `## Tooling gaps` entry) stated, not BLOCKER; the same holds for an OS-bound skip no config can provide. (respec 3)
- [ ] Prose-only scenario, setup exports reach the tests: `commands.acceptanceSetup` is set. In suite, acceptance-test, implementer, and `references/common.md` (Processes single-file run, Tests mutation step 3), the base prose runs the setup and the tests in separate steps or only conditionally; the corrected prose runs the setup, setup first, in the same `run.sh` command as the tests (and, in suite, as `commands.codegen`). Review reads it against the text. (respec 3)
- [ ] `agents/acceptance-test.md` names `commands.shellSetup`, not bare `shellSetup`, and suite Report back has one BLOCKER bullet. Review reads it against the text. (respec 3)
- [ ] Every statement of the pass/skip rule across `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` agrees with the others (no file still says a skip counts as a pass or setup is run only conditionally, and none leaves the unexplained-skip case undecided).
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

## Re-spec 3 - 2026-11-29

- Underspecified: the verdict for a skip with an unstated cause (suite, acceptance-test), whether this repo's discord.py skips are permitted, and the Type (gate verdicts change, so not a Chore).
- Changed: one verdict table by cause in Scope; a permitted skip is one no config can provide or one `## Tooling gaps` names (discord.py qualifies); retyped Chore to Bug with Cause, `Docs:` line, and prose-only scenario criteria; `commands.shellSetup` wording and suite codegen-with-setup folded in. (respec 3)
- Branch work: the four edited files stand and need the unexplained-skip BLOCKER, the Tooling-gaps clause, the wording fix, and the codegen and one-BLOCKER-bullet edits on top.

## Rework 1 - 2026-11-29 (review)

Source: reports/ENG-193-review-13.md; bounced tip: 17e0b8e5079ffe940992ce9ab1a2d33840827cad

### Findings

- reports/ENG-193-implementer-12.md:23-27 - the prose-only Bug record does not quote base and changed prose for every file criterion 2 names.

### Required fixes

- [ ] reports/ENG-193-implementer-12.md:23-27 - write a new implementer report whose prose-only Bug record quotes, with file and base SHA 691e4308, the base and changed prose of `agents/implementer.md` (base acceptance-spec paragraph incl. "that spec is a blocker: report it as `blocked` for that spec, never skip it silently", with why it does not decide a skipped result; changed lines 83-93) and `references/common.md` (base Processes "runs `commands.acceptanceSetup` when set, then that file alone" and mutation step 3 "and `commands.acceptanceSetup` when set and an acceptance spec is under check"; changed lines 141-143, 198-203, 231-235), keeping the suite.md and acceptance-test.md quotes. No branch change.
