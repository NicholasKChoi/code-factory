# Discovery: standalone, 2026-12-01 (run 2)

Window: after SHA 3abbd8d (origin/main now 8c473fc, 3 new commits). Watermarks in: ci=46723471092, issue=293, alerts=none.

## Checked

- CI on main: 30 most recent runs, all `success` (newest 46810246907 at 8c473fc). No item.
- Issues: `discovery.sh uncovered "$FACTORY_DIR" 293` exited 0 and listed #294 and #300. Both are open, written by the owner, and not a question, duplicate, or done work. Highest open issue is #301, which the script counts as covered.
- Dependencies: dependabot alerts disabled (HTTP 403), skipped. No package manifest, so no outdated check.
- New debt: no TODO/FIXME/HACK/XXX line added in 3abbd8d..origin/main.
- Lint drift: not run. `commands.lint` is bash -n, py_compile, and shellcheck, and CI runs them green on the base.
- QUESTIONS.md and BACKLOG.md compared; neither names #294 or #300.

## Items (strongest first)

1. GitHub issue #294: a ticket criterion about a visual state names the computed property a test reads, checked against the mechanism Scope names.
   - Pipeline: standalone chore. Priority: medium. Confidence: standard.
   - Evidence: five spec-gate re-specs in game-mvp (SCH-061, 062, 063, 064, 071), one cause. Edit is prose in `agents/ticket.md` Write and "Check criteria you can run".
   - Why: saves a ticket run plus a spec-gate run per occurrence. Pipeline judgment: manager/agent behavior only, no owner-visible output.
2. GitHub issue #300: a reproduced defect in code the diff adds is a blocking finding, not a follow-up.
   - Pipeline: standalone chore. Priority: medium. Confidence: standard.
   - Evidence: seven follow-up Bug tickets (ENG-191, 202, 203, 204, 207, 208, 209) and triage items Q178-Q180, Q188, about $45. Edits to `agents/review.md` Bar and `agents/implementer.md` Out-of-scope findings (line 174 area).
   - Why: stops follow-up pipelines and owner questions for defects found in the ticket's own code. Pipeline judgment: it changes review's blocking rule (more bounces), no owner-visible output.

Both items are owner-written issues with concrete edits, so each is likely to be filed as an ask only if `autoFile` does not take standard; standalone autoFile includes standard, so both file without asking.

## Watermarks

ci=46810246907 issue=301 alerts=none
(Every listed issue was reported; none cut.)
