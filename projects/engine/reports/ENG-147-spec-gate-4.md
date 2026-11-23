# ENG-147 spec gate (report 4)

Verdict: READY

Lint (ticket-lint.py) printed no errors or warnings. Checked at origin/main.

Verified:
- bot_pid (scripts/question-bot.sh:41-47), state-version.sh:20, upgrade-plan.sh:63 match the ticket's quotes. The audit is right: no other pipe into `grep -q` in scripts/.
- Criteria are observable; no stale-number or code-name pins; existing tests are covered by "keep their assertions".
- Docs: no doc describes the changed internals; the ticket's "no change" to docs/guide.md holds.
- Risk standard is right: none of bot_pid, state-version.sh, upgrade-plan.sh is a criticalPaths entry.

Notes (non-blocking):
- A `head` shim on PATH also intercepts `head -1` at state-version.sh:10, and upgrade-plan.sh runs state-version.sh, so the shim must pass through any call other than `head -5 <file>` (or the test must account for it).
- fixture.py already puts `<root>/bin` first on PATH (line 46), so shims can go there.
