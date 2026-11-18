# Discovery: standalone, 2026-11-17 (run 5)

Window: since sha 7f40dca, marks alerts=none ci=44152374384 issue=66.

## Checked
- CI on main: last 30 runs, all `success`. No item.
- Issues: `discovery.sh uncovered` listed 67 68 73 76 77 86 87. Read all seven. All are work; none a duplicate or done. maxItems=5 cut #77 and #87 (weakest: #77 is self-graded low confidence, #87 adds a REPO.md field and needs design). They come back next run.
- Dependencies: Dependabot alerts disabled (HTTP 403), skipped. No outdated check run (no package manifest in scope of this scanner pass).
- New debt, lint drift: not run (no new commits of interest; no PROJECT checkout made).

## Items
1. GitHub issue #76: allocate report paths with a script (`scripts/report-path.sh`), not by hand. Evidence: issue body, five ticket reports overwritten in WOTR run-20261112-2038 (fa87714 vs 9311ee9); a repeat of #11. Pipeline: standalone bug, Priority high, confidence standard (script design is a judgment, but the bug is proven). Why: overwritten reports lose history.
2. GitHub issue #73: implementer runs and mutation-checks acceptance specs a ticket makes it write. Evidence: `agents/implementer.md` Unit tests and line ~71/108, `references/common.md` Processes; SGS-137 and SGS-139 reworks. Pipeline: milestone... recommended standalone chore (rule edit across agents), Priority medium, confidence standard. Why: review is currently the first gate to execute the spec, so each defect costs a full rework.
3. GitHub issue #67: batch gate simplify agent did not run /simplify. Evidence: WOTR run-20261115-1308 line 59. Pipeline: standalone chore, Priority medium, confidence standard. Why: the gate's findings do not come from the skill it claims.
4. GitHub issue #68: tech-lead requires a reachability check before reporting a blocker. Evidence: SGS-157 rework to cap 3 from an unreachable NaN path (WOTR run-20261115-1308 lines 79, 83). Pipeline: standalone chore, Priority medium, confidence standard (the respecThreshold exception is a second judgment). Why: false blockers burn rework cap.
5. GitHub issue #86: squash commits for chore/docs PRs get a type badge and context body. Evidence: `commands/manage.md` Auto-merge passes no `--subject`/`--body`; example d8c02d2 (#84). Pipeline: standalone chore, Priority low, confidence standard. Why: main history loses the PR body context.

## Cut by maxItems (return next run)
- #77 ticket.md search criteria (low confidence per its body).
- #87 model escalation ladder with opt-in ceiling (milestone-sized; needs migration).

## Watermarks
ci=44227856115 issue=76 alerts=none
