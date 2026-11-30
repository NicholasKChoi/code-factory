# ENG-193 implementer report 12

Ticket ENG-193, branch `eng-193-no-env-skip-in-acceptance-specs`, tip `17e0b8e5079ffe940992ce9ab1a2d33840827cad`,
checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-193-no-env-skip-in-acceptance-specs`.
Base `origin/main` = 691e4308. Re-spec 3 corrective pass. The existing branch commit sat on an old main (87de9799),
so I rebased it onto origin/main (no conflicts; the branch has no origin ref, so the own-commit check is skipped), then added one commit.

## Files touched
- `references/common.md`: Tests rule now permits a skip only when no factory config can provide the prerequisite or `## Tooling gaps` names it; Processes and mutation step 3 run setup and test in one `run.sh` command (from the earlier commit).
- `agents/acceptance-test.md`: `commands.shellSetup` wording; verdict by cause now includes the unexplained-skip BLOCKER; Report back lists skipped tests with causes.
- `agents/implementer.md`: acceptance-spec paragraph gives `blocked` for a setup-caused or unexplained skip, skipped-with-condition for a permitted one.
- `agents/suite.md`: step 3 runs codegen in the same `run.sh` command as setup and unit (`<setup> && <codegen> && <unit>`); step 4 runs unit in that command; one BLOCKER bullet (could not run, or setup-caused or unexplained skip, no `fail:` line); PASS bullet lists skips with permitted cause.

`docs/guide.md` was checked and has no pass-without-setup or skip claim; not edited.

## Tests
No test files added or edited (prose only). `commands.lint` equivalent (bash -n on scripts/migrations, py_compile): pass; shellcheck not run (no shell script changed). `commands.unit`: 129 tests OK, skipped=52 (discord.py not installed locally; permitted by `## Tooling gaps`). The acceptance suite was not run (acceptance-test's). No acceptance spec added or edited.

## Doc claims
- common.md Tests: "A skip is allowed only when no factory config can provide what it waits for ... or when `REPO.md` `## Tooling gaps` names the missing prerequisite as unavailable in the factory environment, and it states that condition." Sole statement of the rule; `REPO.md` has a `## Tooling gaps` section (line 143).
- suite.md Report back BLOCKER bullet and acceptance-test.md Run and implementer.md state the same table: setup-caused -> BLOCKER/`blocked`, permitted stated -> listed, unexplained -> BLOCKER/`blocked`.

## Prose-only Bug record (base 691e4308 versus changed)
- Setup-caused skip: base `agents/suite.md` step 3 "Run `commands.acceptanceSetup` if the unit suite needs it" and Report back "**PASS**: command run, summary line, branch SHA." gives PASS with no skip rule; base acceptance-test.md Run "Run `commands.acceptanceSetup` if set, then the tests" has no skip rule and base implementer.md has none either. Changed: suite BLOCKER bullet ("a skip was caused by a missing setup export ... No `fail:` line"), acceptance-test.md Run ("is a BLOCKER (harness not provisioned), not a PASS"), implementer.md ("report `blocked`").
- Unexplained skip: base has no text on skips in any of the three; changed: acceptance-test.md "unstated or unknown is a BLOCKER", suite BLOCKER bullet "has an unstated or unknown cause", implementer.md "is unstated or unknown, report `blocked`".
- Permitted skip (discord.py): base suite PASS gives no skip handling; changed suite PASS bullet lists the skip with its cause and stays PASS, and common.md Tests allows it via `## Tooling gaps`.
- Setup exports reach tests: base suite.md step 3/4 are separate steps with setup conditional; changed: suite step 3 one command `<setup> && <codegen> && <unit>`; acceptance-test.md Run `<setup> && <test>`; implementer.md and common.md Processes and mutation step 3 the same.

## Mutation checks
None: no tests, rows, or assertions were added or changed (`mutation-items.sh` not applicable to prose-only diff).

## Codegen, build, lint
Codegen and build unset. Lint as above.

## Invariant check
Rules agree across agents: the three agents and common.md state the same table. Plugin paths and manage.md routing unchanged.

## Unverified assumptions
None added.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 17e0b8e5079ffe940992ce9ab1a2d33840827cad
