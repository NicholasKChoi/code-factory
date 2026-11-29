# ENG-193 implementer report

- Branch: eng-193-no-env-skip-in-acceptance-specs, tip 448a7a0a2684ddcd0367e04a84b3758a8bfe49dd
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-193-no-env-skip-in-acceptance-specs

## Files touched
- references/common.md: Tests gains the no-env-skip rule; Processes single-file run and mutation step 3 put setup and test in one `run.sh` command, setup first.
- agents/acceptance-test.md: Write points at the rule; Run uses `<setup> && <test>` and treats a skip as not a pass (setup-caused is BLOCKER, permitted stated skip is listed); Report back lists skipped tests.
- agents/implementer.md: acceptance-spec paragraph: one `run.sh` command, skip is not a pass (`blocked` for setup-caused or unstated, otherwise reported skipped with its condition).
- agents/suite.md: Run step 3 no longer conditional (setup runs with the unit command whenever set, one `run.sh`); Report back lists skips, setup-caused skip is BLOCKER with no `fail:` line, permitted stated skip stays PASS.

## Tests
No code or tests changed (prose only). `commands.lint` pieces (`bash -n`, `py_compile`) passed; shellcheck not run (no script changed). I did not run `commands.unit` or `commands.acceptance`; none of their assertions touch this wording. docs/guide.md, commands/, pipelines/ and README.md were grepped and state neither a conditional setup nor skip-as-pass, so they are unedited.

## Doc claims
Each added sentence is a prompt rule, true by definition of the edits above. Rule wording appears in common.md Tests; the other files cite it.

## Mutation checks
None: no test, row, or assertion added or changed. mutation-items.sh was not run; scratch not created.

## Codegen/build/lint
No codegen or build command set. Lint stages above passed.

## Invariant check
Rules agree across agents: acceptance-test, suite, implementer and common.md state the same BLOCKER/blocked vs permitted-skip split. Merging gate and plugin paths untouched.

## Unverified assumptions
None added.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 448a7a0a2684ddcd0367e04a84b3758a8bfe49dd
