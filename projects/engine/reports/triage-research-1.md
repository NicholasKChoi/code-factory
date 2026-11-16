# Triage research 1: CI does not install discord.py (depth frame)

Question: how to triage the untagged BACKLOG.md item "CI does not install discord.py" (BACKLOG.md:11). What changes: which ticket type it becomes, or whether it is dropped.

Facts (from the backlog entry only, no new gathering): `.github/workflows/ci.yml` has no discord.py install; the 21 `bot/tests` discord tests (including ENG-059 BootDriveTest) skip in CI and locally; suite ENG-059 report shows `OK (skipped=21)`. Source: ENG-059 tech-lead report. Unverified here: whether skipping is deliberate, and whether the tests pass once discord.py is installed.

## Board item draft

## Q?: Triage "CI skips 21 Discord bot tests": how should it be filed?
kind: decision
blocks: backlog
options: A) Standalone bug: ticket now, treated as a defect | B) Standalone chore: small CI ticket, standard priority | C) Debug: cause unknown, investigate first | D) Milestone: part of a larger planned effort | E) Docs: documentation change only | F) Drop: leave tests skipping
recommendation: B: it is a CI setup gap with no user-visible behavior change, and the cause is already known

Only you decide how much review time this gets; nothing else waits on it.
- CI never installs the Discord library, so 21 Discord bot tests are skipped on every CI run and locally. Seen as `OK (skipped=21)` in the last suite run.
- That includes the test for the bot's boot-and-drive behavior, so changes there merge with no test coverage.
- Fix is small: add the install to the CI workflow. Risk: tests that never ran may fail once enabled and need their own fixes.
- Recommended filing: standalone chore, Priority standard.

### Answer

## Report notes
- Option wording follows the manager's fixed list A-F; button text is cut at 80 characters, so each option leads with the choice.
- Research path for the item: `reports/triage-research-1.md`.
