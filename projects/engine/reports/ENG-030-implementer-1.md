# ENG-030 implementer report 1

Ticket ENG-030, branch eng-030-drive-triage-every-pass, tip 4276c17421edcf14194ee38f86f12b38bf70a999, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-030-drive-triage-every-pass. Status: needs_review.

## Files
- commands/manage.md: Backlog intake gets one "Intake" paragraph (rule, where it runs per mode, terminal picks, no second question at stage 0, run-log line formats); Triage paragraph points at it; Mode `run` step 0 restatement became a pointer; `next` step 3 and `drive` pass definition point at it.
- pipelines/discovery.md: step 4 refers to Backlog intake; "a drive pass leaves them for the next run" removed.
- pipelines/milestone.md: `0 criteria` table row and stage text (only questions intake has not filed; one owner wait); `1b` sentence reworded.
- CHANGELOG.md: Unreleased entry.
- docs/guide.md, README.md: no untrue statement found; unchanged.

## Tests
Prose-only change. `commands.lint` (bash -n and py_compile; shellcheck skipped, absent) passed. `commands.unit`: 71 tests OK, 18 skipped (discord.py). Acceptance not run (no harness change). No tests written or edited, so no mutation checks.

## Doc claims
Each claim is stated in commands/manage.md Backlog intake "Intake" paragraph; it is a new rule the prose itself defines, with no code behind it. The run-log formats (`triage: found <n> untagged, <filed|tagged|left|none to do>`, `triage: <item> -> Q<n> filed`) are my wording.

## Checks
Invariants: no absolute plugin paths added; no merge paths touched; existing rules (never waits, no interactive ask in a drive, milestone items never auto-tagged) retained. manage.md hunks are limited to Backlog intake, Mode next step 3, Mode run step 0, and Mode drive's pass definition. The Run log section itself is not edited; formats live in Backlog intake, as the ticket allows.
Codegen/build: not set. Unverified assumptions added: none.

## Notes
- A few added lines exceed 100 columns (the file already has some); not reflowed.
- Out-of-scope findings: none.
