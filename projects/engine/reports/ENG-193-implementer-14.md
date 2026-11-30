# ENG-193 implementer report 14 (Rework 1)

Ticket ENG-193, branch `eng-193-no-env-skip-in-acceptance-specs`, tip `2c68557c034c517969ee94c25134b8858934ed98`,
checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-193-no-env-skip-in-acceptance-specs`.
Base `main` = 691e4308. Previous tip 17e0b8e5. The one required fix is this record; the only branch change is
the reviewer's optional wording edit, which was trivial.

## Files touched
- `agents/suite.md`: step 3 gains "The setup runs with the unit command even when `commands.codegen` is empty."

No tests added or edited. Prose-only, so no mutation checks apply. Codegen and build are unset. No code changed, so lint is unaffected.

## Prose-only Bug record (base 691e4308 versus changed, per file)

### `agents/implementer.md`
Base (691e4308, lines 82-87): "Run one with `commands.acceptanceSetup` first when set, then that spec file alone, under `timeout`, using the harness's single-file invocation ... When no single-file invocation can be derived, or the harness cannot be provisioned, that spec is a blocker: report it as `blocked` for that spec, never skip it silently."
Why it does not decide a skipped result: the "never skip it silently" line covers only a spec that cannot be run (no single-file invocation, or an unprovisioned harness). A spec that runs and skips because a setup export is unset is not covered. It states no verdict for that case, and it does not say that setup and the spec share one `run.sh` command, so exports do not reach the spec. A skip is therefore reported as a pass.
Changed (lines 83-93): "Run one as a single `run.sh` command with `commands.acceptanceSetup` first when set, then that spec file alone (`<setup> && <test>`) ... exports from one `run.sh` call do not reach the next. ... A spec never skips or branches on what the setup provides (common.md, Tests). ... that spec is a blocker: report it as `blocked` for that spec, never skip it silently. A skipped result is not a pass: when the skip's cause is a missing setup export (a `commands.acceptanceSetup` or `commands.shellSetup` value the spec needs), or is unstated or unknown, report `blocked`; a skip with a permitted, stated condition is reported as skipped with that condition, not `blocked`."

### `references/common.md`
Base Processes (691e4308, lines 141-142): "the implementer runs `commands.acceptanceSetup` when set, then that file alone under `timeout` ..." The setup and the spec run are two steps, so the setup's exports do not reach the spec.
Changed Processes (lines 141-143): "the implementer runs that file alone under `timeout` ... in one `run.sh` command with `commands.acceptanceSetup` (when set) first, since exports from one `run.sh` call do not reach the next".
Base mutation step 3 (lines 222-225): "... and `commands.acceptanceSetup` when set and an acceptance spec is under check. Run every command in the scratch through `run.sh <scratch>`." Setup is a separate provisioning command from each break's test run.
Changed mutation step 3 (lines 231-235): "When an acceptance spec is under check and `commands.acceptanceSetup` is set, each break's test run is one `run.sh <scratch>` command, setup first (`<setup> && <test>`), since exports from one call do not reach the next."
Base Tests had no skip rule. Changed Tests (lines 198-203): "An acceptance or unit test never skips, or takes a different path, on an environment variable, flag, or asset that `REPO.md` `commands.acceptanceSetup` or `commands.shellSetup` can set or provide. ... A skip is allowed only when no factory config can provide what it waits for ... or when `REPO.md` `## Tooling gaps` names the missing prerequisite as unavailable ..., and it states that condition. A skipped test is not a pass."

### `agents/suite.md`
Base (691e4308): step 3 "Run `commands.acceptanceSetup` if the unit suite needs it, then `commands.codegen` if set." Step 4 "Run `commands.unit` exactly". Report back "**PASS**: command run, summary line, branch SHA." and "**BLOCKER**: the suite could not run, and why." The setup is conditional and in a separate call, and a setup-caused skip yields PASS. An unexplained skip has no verdict.
Changed: step 3 "Run `commands.codegen` if set, in the same `run.sh` command as step 4 and as `commands.acceptanceSetup` whenever that is set, setup first (`<setup> && <codegen> && <unit>`), since exports from one `run.sh` call do not reach the next. The setup runs with the unit command even when `commands.codegen` is empty." PASS: "A skipped test is not a pass: list every skipped test with its cause. A skip with a permitted, stated cause (common.md, Tests) is listed and the verdict stays PASS." BLOCKER: "the suite could not run, or it ran but a skip was caused by a missing setup export (...; harness not provisioned) or has an unstated or unknown cause. Say why and list the skipped tests with their causes. No `fail:` line."

### `agents/acceptance-test.md`
Base (691e4308, line 68): "Run `commands.acceptanceSetup` if set, then the tests you wrote ..." It has no skip rule, and Write says bare `shellSetup`.
Changed: Write "No spec skips or branches on an environment variable, flag, or asset that `commands.acceptanceSetup` or `commands.shellSetup` can provide (common.md, Tests)." Run: "in one `run.sh` command, setup first (`<setup> && <test>`)". "A skipped test is not a pass. ... A skip caused by a missing setup export ... is a BLOCKER (harness not provisioned), not a PASS. A skip whose cause is a permitted, stated condition ... is listed with that condition and does not block. A skip whose cause is unstated or unknown is a BLOCKER." Report back adds "Skipped tests: each skipped test of the run with its cause ...".

## Doc claims
The added sentence in `agents/suite.md` step 3 ("The setup runs with the unit command even when `commands.codegen` is empty.") is true because the step says the setup shares the `<setup> && <codegen> && <unit>` command whenever it is set, and codegen is dropped from that chain when empty. Other claims are as in implementer report 12.

## Mutation checks
None. No test, row, or assertion was added or changed.

## Invariant check
Rules agree across agents. The three agents and common.md state the same verdict table, and `commands/manage.md` routing is unchanged.

## Unverified assumptions
None added.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 2c68557c034c517969ee94c25134b8858934ed98
