# ENG-193 review 13

Branch `eng-193-no-env-skip-in-acceptance-specs`, tip 17e0b8e5079ffe940992ce9ab1a2d33840827cad, reviewed as
`git diff origin/main...HEAD` (origin/main = 691e4308; two commits f1b8423, 17e0b8e). Full review after the
rebase. Files changed: `references/common.md`, `agents/acceptance-test.md`, `agents/implementer.md`,
`agents/suite.md`. Ticket Type Bug (prose-only), re-spec 3.

## Blocking findings

- reports/ENG-193-implementer-12.md:23-27 (record for agents/implementer.md:83-93 and references/common.md:141-143,231-235) - test - the prose-only Bug record does not quote the base prose and the changed prose for each of the four files, which criterion 2 requires. For `agents/implementer.md` it says only "base implementer.md has none either" and quotes no base text, though the base paragraph does speak to this case ("When no single-file invocation can be derived, or the harness cannot be provisioned, that spec is a blocker: report it as `blocked` for that spec, never skip it silently."), so a reader cannot tell from the record whether the base already yielded `blocked` for a setup-caused skip. For `references/common.md` it quotes neither base nor changed prose ("implementer.md and common.md Processes and mutation step 3 the same"). The review rules treat a missing record as a `test` finding, and the criterion names it. Direction: write a new implementer report (no branch change needed) whose prose-only record, for the setup-caused-skip scenario and the setup-exports scenario, quotes with file and base SHA 691e4308: (a) base `agents/implementer.md` "Run one with `commands.acceptanceSetup` first when set, then that spec file alone, under `timeout` ... When no single-file invocation can be derived, or the harness cannot be provisioned, that spec is a blocker: report it as `blocked` for that spec, never skip it silently." plus one line on why it does not decide a skipped result (it covers a spec the implementer could not run, not a run whose test skipped), and the changed lines 90-93; (b) base `references/common.md` Processes "the implementer runs `commands.acceptanceSetup` when set, then that file alone under `timeout`" and mutation step 3 "and `commands.acceptanceSetup` when set and an acceptance spec is under check", and the changed lines 141-143, 198-203, and 231-235. Keep the existing suite.md and acceptance-test.md quotes.

## Acceptance criteria

1. common.md Tests states the rule once - pass. references/common.md:198-203: no skip or different path on an env var, flag, or asset `commands.acceptanceSetup` or `commands.shellSetup` can set or provide; "fails loudly when it is absent"; a skip only when no factory config can provide it (OS example) or `## Tooling gaps` names it, and it states that condition; "A skipped test is not a pass." The other three files cite "(common.md, Tests)" rather than restating it.
2. Setup-caused skip scenario - prose passes, record fails. Changed prose: acceptance-test.md:76-79 (BLOCKER, harness not provisioned), suite.md:59-61 (BLOCKER, "No `fail:` line"), implementer.md:90-92 (`blocked`); each lists skipped tests with causes (acceptance-test.md:101-102, suite.md:61; implementer reports the skip). Base suite.md and acceptance-test.md indeed had no skip rule, so the scenario discriminates for them. The record is incomplete for implementer.md and common.md (blocking finding).
3. Unexplained skip scenario - pass. acceptance-test.md:80-81 "unstated or unknown is a BLOCKER"; suite.md:59-61 "has an unstated or unknown cause"; implementer.md:90-92 "or is unstated or unknown, report `blocked`". All three agree; base had no verdict in any.
4. Permitted skip scenario (discord.py) - pass. common.md:200-203 permits a skip `## Tooling gaps` names; REPO.md `## Tooling gaps` names discord.py; suite.md:54-56 keeps PASS with each skip listed and its cause. OS-bound skip covered by "no factory config can provide what it waits for (an OS the code does not support, for example)". `bot/tests` skips are the only unittest skips in the repo (grep of `tests/acceptance`, `bot/tests`), so this repo's own acceptance gate is not made BLOCKER by the change.
5. Setup exports reach the tests - pass. suite.md:23-26 (`<setup> && <codegen> && <unit>`, no longer conditional on need), acceptance-test.md:70-73 (`<setup> && <test>`), implementer.md:83-87, common.md:141-143 (Processes), common.md:231-235 (mutation step 3, each break's run is one `run.sh <scratch>` command). Base had separate or conditional steps in each. See non-blocking note on suite step 3 wording.
6. `commands.shellSetup` wording and one suite BLOCKER bullet - pass. acceptance-test.md:65-66 says `commands.shellSetup`; suite.md:59-61 is the single BLOCKER bullet.
7. Every statement of the pass/skip rule agrees - pass. Grep of `agents/ commands/ pipelines/ references/ docs/ README.md templates/` for `acceptanceSetup` and skip wording finds only the four edited files; docs/guide.md states neither a pass-without-setup nor a skip rule (guide.md:158 only says run.sh loads `shellSetup`). manage.md routing unchanged: manage.md:803 acceptance-test BLOCKER -> `blocked`; manage.md:1639 suite BLOCKER -> `blocked`. verdict.py rule_suite (scripts/verdict.py:404-412) forbids `fail:` on BLOCKER, matching "No `fail:` line"; `sha`/`environment` stay optional on BLOCKER, matching suite.md:70-75.
8. Pre-existing tests keep assertions; lint and acceptance pass - pass for tests and lint, `unverified` for acceptance: no test file in the diff (`mutation-items.sh` prints no items, hash e3b0c44298fc1c14 = empty set); `commands.lint` exit 0 in the scratch. Review runs no `commands.acceptance` and the implementer did not; no test reads the edited prose files.
9. No INVARIANTS.md regressions - pass (below).

## Invariants touched

- Rules agree across agents - holds. The three-way verdict table (setup-caused -> BLOCKER/`blocked`; permitted stated -> listed, not blocking; unexplained -> BLOCKER/`blocked`) reads the same in acceptance-test.md, suite.md, and implementer.md; one-`run.sh`-setup-first agrees in all four files; manager routing and verdict.py agree.
- Merging stays gated - holds; no gh call added.
- Plugin paths stay portable - holds; no path added.
- No owner answer is lost - not touched (no `bot/**`).
- State upgrades are never skipped - not touched (no REPO.md field or template change).

## Contract and checklist

- spec-checklist: Key surfaces names exact (`commands.acceptanceSetup`, `commands.shellSetup`, `## Tooling gaps`, verdict words). Out of scope respected: no script, test, review.md, REPO.md, or new field. No open question answered with a constant. Engine-invariant items as above.
- Bug type, prose-only: the fix lands at the cause the Context names (the four prompt sites). Record gap is the blocking finding.
- Mutation record: `mutation-items.sh <task checkout> origin/main` printed only `at 17e0b8e... e3b0c44298fc1c14` (no items). The implementer quotes no `at` hash; with no test file in the range the hash is the empty-set hash and no row is owed, so no stale-record finding.
- Doc claims: "exports from one `run.sh` call do not reach the next" is true of scripts/run.sh (each call is its own shell). Every other added sentence checked against verdict.py and manage.md above.

## Linter

`commands.lint` via run.sh in the scratch: exit 0, no output (shellcheck present).

## Bot reconciliation

REPO.md has no `reviewBot` block; section skipped.

## Non-blocking notes

- agents/suite.md:23-26 - step 3 opens "Run `commands.codegen` if set", and the setup appears only inside that sentence. When codegen is empty and `acceptanceSetup` is set, a literal reader of step 3 could treat the step as a no-op; step 4's "(in the command step 3 describes)" and the `<setup> && <codegen> && <unit>` template recover it. A clearer form: "3. When `commands.acceptanceSetup` or `commands.codegen` is set, run them in the same `run.sh` command as step 4, setup first (`<setup> && <codegen> && <unit>`, omitting an unset one), since exports from one `run.sh` call do not reach the next." A miss here now fails loudly (setup-caused skip -> BLOCKER), so not blocking.
- references/common.md:198-203 - the first sentence forbids a skip on anything `shellSetup` can provide, and the Tooling-gaps clause then allows discord.py, which a `shellSetup` venv could in principle provide. The ticket dictates this wording and the second clause reads as the exception; fine as is.

## Coverage

Reviewed all four changed files in context (suite.md in full; acceptance-test.md Write through Report back; implementer.md acceptance-spec paragraph; common.md Processes, Tests, mutation steps). Cross-checked scripts/verdict.py suite and acceptance-test rules, manage.md routing, docs/guide.md, templates/REPO.md, and the skip sites in bot/tests and tests/acceptance. REPO.md Review checklist: Every diff (no REPO.md field change, no migration needed, no plugin path, rules-agree grep done) and Engine prompts (each step's runner and inputs traced; `run.sh` and `commands.*` available to all three agents; nothing headless-hostile) applied; Scripts, Bot, Hook sections not touched. No UI and `commands.preview` empty: UI inspection not applicable. LSP not used (prose only). No LESSONS.md entry's Paths matches except the script-contract lesson, which this diff (no script or script call added) does not trigger.

## Required fixes

- [ ] reports/ENG-193-implementer-12.md:23-27 - write a new implementer report whose prose-only Bug record quotes, with file and base SHA 691e4308, the base and changed prose of `agents/implementer.md` (base acceptance-spec paragraph incl. "that spec is a blocker: report it as `blocked` for that spec, never skip it silently", with why it does not decide a skipped result; changed lines 83-93) and `references/common.md` (base Processes "runs `commands.acceptanceSetup` when set, then that file alone" and mutation step 3 "and `commands.acceptanceSetup` when set and an acceptance spec is under check"; changed lines 141-143, 198-203, 231-235), keeping the suite.md and acceptance-test.md quotes. No branch change.

## Verdict
verdict: REQUEST_CHANGES
tip: 17e0b8e5079ffe940992ce9ab1a2d33840827cad
text-only: no
