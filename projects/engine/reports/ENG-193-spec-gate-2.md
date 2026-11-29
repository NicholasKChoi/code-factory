# ENG-193 spec-gate report 2

Lint (`ticket-lint.py`): 0 errors, 4 warnings (review-only on criteria 1-4, which are prompt prose that no test can run; reviewer-confirmed form is fine).

## Notes

- Items 1, 3 to 12, 14 to 17 pass. Scope sites exist at `origin/main`: `agents/acceptance-test.md` Run, `agents/suite.md` Run step 3, `agents/implementer.md` acceptance-spec paragraph, `references/common.md` Tests. No `criticalPaths` entry matches, so `standard` risk holds. No test under `tests/` or `bot/tests/` asserts this wording. `docs/guide.md` only lists acceptance-test in a table (line 283); nothing there goes stale.
- This repo's own `commands.unit` comment says the bot tests skip locally when discord.py is missing. discord.py is installable through `shellSetup`, so the new common.md rule technically covers those skips too. The ticket could say whether that case is in or out. This is not blocking.
- The implementer's rule ("a skipped result for the spec is not a pass, reported `blocked`") also catches the permitted skip (an unsupported OS, which the common.md rule allows). Say whether a permitted, stated skip is still `blocked` for the implementer. This is covered by the first gap's fix.

## Spec gaps

- Scope (`agents/suite.md` Classification and Report back) - A setup-caused skip is called `environmental` and "not part of a PASS count", but `environmental` is a failure class. It needs a `fail: <task> environmental` line, and that only exists under verdict FAIL (verdict.py). `commands/manage.md` ~1543 routes environmental as "rerun the suite once, then log an `issue:`". The ticket never says whether a suite that ran green with a setup-caused skip returns PASS (with the skips listed), FAIL, or BLOCKER. An implementer would guess, and the manager's routing differs for each. Same for a skip with a permitted cause: PASS with it listed, or not? Proposed fix: state the verdict for each of the two skip causes (setup-caused, permitted). If the answer is FAIL with an environmental fail line, name the task id the line carries for a batch run. Also add `commands/manage.md` ~1543 to Scope if its routing changes.
- Scope (`agents/suite.md` Run step 3, `agents/acceptance-test.md` Run, `agents/implementer.md` acceptance paragraph) - The ticket assumes `commands.acceptanceSetup` exports reach the test run. Today each is a separate `run.sh` call (suite step 3 then step 4; acceptance-test Run says "setup, then the tests"). Exports from one call do not persist into the next, so the env-gated skip this ticket targets would still occur after the setup runs. Neither the ticket nor `run.sh` says how the exports carry. An implementer would guess whether to chain `<setup> && <test>` in one command or to source it some other way. Proposed fix: Scope states that setup and test run in a single `run.sh` command (setup first), in all three agents. Alternatively list the persistence behavior under `Unverified assumptions` instead of `none`.

## Verdict

verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=0
