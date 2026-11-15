# Discovery: standalone, 2026-11-15 (run 2)

Window: 9caa17e..origin/main (2060a3a, 3 commits). Last marks: ci=43759391792, issue=39, alerts=none.

## Checked
- CI on main: 13 runs listed, all `success`, including 2060a3a. No failures, no flakes. ci watermark moves to 43771202260.
- Issues above 39: open #40-#50 (11 issues, all retro-derived proposals, none with a ticket except #43 -> ENG-020 and #44 -> ENG-021 via BACKLOG lines). Open #29 and #39 were seen earlier.
- Dependabot: alerts disabled (403, `admin:repo_hook` scope needed). No package manifest, so no outdated check.
- New debt: no TODO/FIXME/HACK/XXX added in 9caa17e..origin/main.
- Lint drift: skipped. Lint is `bash -n`, `py_compile`, `shellcheck -S warning` (when installed); CI already runs it on every base commit and passed, so no scratch checkout was made.
- Overlap: skipped #43 (ENG-020 in_review) and #44 (ENG-021 in_review). BACKLOG.md and QUESTIONS.md (only Q32, a merge handoff) cover none of the items below.

## Items (strongest first)
1. Suite writes its unit log to the scratchpad, not worktreeRoot (#47). Evidence: `$FACTORY_DIR/worktrees/suite-ENG-00{2,3,4,5}*.log` exist; agents/suite.md step 4 says "teeing output to a log" with no location. Pipeline: standalone chore, Priority low. Confidence: high. Why: stray logs sit next to checkouts that checkout.sh clean must not touch.
2. Backlog triage step is skipped silently in drive passes (#49). Evidence: commands/manage.md:631 requires one triage question per untagged item; none of 23 run logs mentions triage and 18 items piled up. Pipeline: standalone bug, Priority standard. Confidence: standard (fix shape, a logged checked step, is a design choice; interacts with #50).
3. Close source GitHub issues when the fix merges (#46). Evidence: #27 still open after ENG-007 merged; #28 open after M1; no PR body has `Fixes #`. Pipeline: standalone chore, Priority standard. Confidence: standard (touches tech-lead and ticket template).
4. Backlog intake: match existing items by file and symbol (#48). Evidence: BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Pipeline: standalone chore, Priority standard. Confidence: standard.
5. init: warn when autoMerge requires checks and the repo has no CI (#45). Evidence: Q6 / PR #30 could not auto-merge ("no CI checks exist, requireChecks true"); fixed only after the owner added ci.yml. Pipeline: standalone chore, Priority low. Confidence: standard.

Not reported (maxItems 5): #50 (triage cap; depends on #49, likely a milestone-sized design), #40, #41, #42 (designer and implementer prompt rules from the retro; standard chores, low priority), #39 and #29 (Discord bot features, owner proposals).

## Watermarks
ci=43771202260 issue=50 alerts=none
