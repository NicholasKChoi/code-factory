# ENG-052 implementer 1

Status: needs_review
Branch: eng-052-state-commit-after-final-summary-writes, tip 086a44d5d671b597656c46ef7ba628a07587af99, base f774eaf
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-052-state-commit-after-final-summary-writes

## Files
- commands/manage.md: Final summary now holds the numbered mode-end order (board check, sweep, build message, `ended`, commit+push, `$L release`, return message) and the commit-failure rule; Run log, Commits, phase-recording paragraph, Closing board check, drive terminal-pick text, and milestone-close End step reworded to point at it.
- CHANGELOG.md: Unreleased entry.

## Base reading (prose-only Bug; no scratch checkout)
Base f774eaf, Run log: "When the mode ends, append `ended <HH:MM> <terminal condition>` and commit the log with the state." Commits: "After each wave or mode, commit the state dir". Final summary then runs the sweep that appends `resolved:` lines after that commit, so they stay uncommitted. Changed text: Final summary steps 2-5 sweep, build, append `ended`, commit+push; the `resolved:` line is written before the commit.

## Doc claims (all in commands/manage.md)
- Phase paragraph: "A `run`, `drive`, or `babysit` ends in the order Final summary gives, and `$L release $PROJECT_DIR` is its last command before the message returns." Matches Final summary steps 6-7 (release, then return).
- Run log: "append `ended ...` at the step Final summary gives."
- Final summary steps 1-7 and "If the commit at step 5 fails ... Needs you item and a Factory issues bullet ... the one allowed exception to `ended` being the last line."
- Commits: "After each wave, and at the end of a `run`, `drive`, or `babysit` (Final summary), commit the state dir". Read-only-file-system rule and no-PR-number sentence untouched.
- Closing board check: "as the first step of the Final summary order" (step 1).
- Drive and milestone-close text point at the Final summary order. Lines ~1031-1034 (sweep after the closing board check) left as is; they agree.
- Spec-gate notes: push kept with the commit before release (step 5); order worded only for run/drive/babysit; old lines 64-65 rewritten, 343 (now ~356) reworded.

## Tests / checks
Prose only: no unit tests, no mutation checks, no codegen/build/lint stage touched (no scripts changed; lint not run). Searched `commit` and `ended` in commands/manage.md after the edit: no statement places the commit before the sweep or `ended` before it.

## Invariants
Rules agree across agents: remaining mentions of `ended` (fresh-session resume check at "no `ended` line") agree with `ended` as the last log line.

## Out-of-scope findings
None. Unverified assumptions added: none.
