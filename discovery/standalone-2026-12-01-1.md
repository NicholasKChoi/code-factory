# Discovery: standalone, 2026-12-01

Window: after SHA f305711 (origin/main now 3abbd8d). Watermarks in: ci=46565618820, issue=264, alerts=none.

## Checked

- CI on main: 30 most recent runs, all `success` (newest 46723471092 at 3abbd8d). No item.
- Issues: `discovery.sh uncovered` (exit 0) listed #289-#294. All six are open, written by the owner, and none is a duplicate, a question, or done work. Each is an item, except #294, which `maxItems` (5) cuts.
- Dependencies: dependabot alerts disabled (HTTP 403), skipped. No outdated-package check, since the repo has no package manifest to check.
- New debt: no TODO/FIXME/HACK/XXX line is named in this report. I did not sweep for them.
- Lint drift: not run. `commands.lint` is bash -n, py_compile, and shellcheck, and CI already runs them green on the base.

## Items (strongest first)

1. GitHub issue #291: agent scratch files are committed to the state branch (repeat after the scratch-subdirectory fix).
   - Pipeline: standalone bug. Priority: high. Confidence: high.
   - Evidence: 15 scratch files (`projects/game-mvp/scratch/...`, `scratch-implementer-5/`) tracked at state commit 9a9c545. The state `.gitignore` lists only `worktrees/`, and `references/common.md` Shell commands has the "dir in your checkout" fallback.
   - Fix: ignore rules plus a migration (stateVersion bump) and a common.md wording fix.
   - Why: it pollutes shared state on every pass, and it already recurred after one fix.
2. GitHub issue #293: the question bot mismatches after every commit to `bot/`, and each pass logs the same issue.
   - Pipeline: standalone bug. Priority: medium. Confidence: standard.
   - Evidence: `scripts/question-bot.sh` `boards_list` signs the bot with the `HEAD:bot` tree. About 16 refusals and two owner handoffs (Q60, Q63) in one window. The fix is a distinct exit code and a `needs-you` line for the enable command, plus a manage.md change.
   - Why: it burns owner attention on a repeated handoff.
3. GitHub issue #292: reports handed back without a `## Verdict` heading. Resume the agent instead of rerunning it in full.
   - Pipeline: standalone chore. Priority: medium. Confidence: standard.
   - Evidence: seven unparsed reports. Three review reruns were full reruns, and one ticket lost a drive pass. Edits go in the eight verdict agents' Report sections plus the manage.md unparsed-report bullet.
   - Why: it saves repeated review runs. Pipeline judgment: it changes manager behavior but no owner-visible output.
4. GitHub issue #290: the mutation record lists each claim a test's name makes, one break per claim.
   - Pipeline: standalone chore. Priority: medium. Confidence: standard.
   - Evidence: four review bounces on test-name claims (SCH-060, SCH-061, SCH-062, SCH-064). Prose edits to `agents/implementer.md` and `agents/review.md`.
   - Why: it prevents the rework cycles.
5. GitHub issue #289: check that the mutation record has one own-line row per `mutation-items.sh` item before review sees it.
   - Pipeline: milestone. Priority: medium. Confidence: standard.
   - Evidence: five of twelve rework sections were mutation-record findings. The fix adds a `mutation-items.sh check` mode and wires it into implementer.md, manage.md, and review.md.
   - Why: it saves about five review runs per window. It adds a new script mode and a new manager route (rerun without review, not counted as rework), so it needs design. Counts as one ask.

## Cut by maxItems

- GitHub issue #294: ticket criteria about a visual state name the computed property a test reads.
  - Pipeline: standalone chore. Confidence: standard. Evidence: five spec-gate re-specs. The edit is to `agents/ticket.md` Write and "Check criteria you can run".
  - It comes back next run.

## Not reported

- No issue was dropped as not work.

## Watermarks

ci=46723471092 issue=293 alerts=none

The issue watermark is one below the cut #294.
