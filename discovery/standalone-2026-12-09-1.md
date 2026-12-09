# Standalone discovery 2026-12-09-1

Window: ee92991..origin/main (no new commits). Last run marks: alerts=none, ci=46821534849, issue=301.

## Checked
- CI on main: latest 30 runs all success; none after watermark 46821534849 failed. No items.
- Issues: `discovery.sh uncovered` printed 308 and 309; both read and reported below.
- Dependencies: Dependabot alerts disabled (403); no stack outdated check applies. No items.
- New debt: no commits since last SHA. No items.
- Lint drift: no commits since last SHA, so nothing new; check skipped.

## Items

1. GitHub issue #308: add a drive-pass load budget and split `commands/manage.md` (milestone, Priority high, confidence standard)
   - Evidence: `commands/manage.md` is 175,146 bytes, `references/common.md` 23,448; issue cites game-mvp drive logs with fixed load 78k to 102k tokens against the 120k cap, with overshoots. No existing size test in `tests/acceptance`.
   - Why: every drive pass reads the whole command, so each fix reduces working headroom and passes end at the cap.
   - Pipeline note: step 2 (splitting manage.md) is a design change, so milestone, not standalone chore; step 1 (budget test) alone could be a chore.

2. GitHub issue #309: ticket-lint `structure-claim` warning (standalone chore, Priority medium, confidence standard)
   - Evidence: `scripts/ticket-lint.py` `review-only` (line ~369) matches only literal reviewer phrases; issue shows SCH-075 criterion 46 and SCH-076 criterion 9 passing lint and bouncing at spec-gate. Plus an `agents/ticket.md` bullet.
   - Why: saves a re-spec plus spec-gate run per occurrence. It adds a new lint warning (owner-visible script output), so a `milestone` call is possible; graded standard for that reason.

## Watermarks
alerts=none, ci=46821534849, issue=309
