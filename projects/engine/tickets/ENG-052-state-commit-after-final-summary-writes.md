# ENG-052: Place the mode-end state commit after the Final summary's state writes

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 10 (prose in commands/manage.md Run log, Final summary, Commits; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "commands/manage.md:219 and Commits: the state commit at mode end is not placed before or after the Final summary" (found by the ENG-048 review)

## Context

Prompt-only change: the fix is prose in `commands/manage.md`, so no test can read it; a base reading
replaces the regression test (agents/ticket.md, For a bug).

The mode's state (run log, `resolved:` lines, board routing) must be on disk in a commit when the mode
returns, so the next session and teammates see it.

### Cause

`commands/manage.md`, Run log: "When the mode ends, append `ended <HH:MM> <terminal condition>` and
commit the log with the state." `commands/manage.md`, Commits: "After each wave or mode, commit the
state dir." Neither says where the mode-end commit sits relative to the steps that end a mode: the
closing board check (Question board), the run-log sweep for deleted stale-body files that appends
`resolved:` lines (Stale PR body, Batch gate; run in Final summary), the summary, and `$L release`
(the phase-recording paragraph, Run log). The Final summary sweep and the closing board check both write state (run log,
QUESTIONS.md routing). A commit made at the `ended` line, as Run log reads, precedes those writes, so
they stay uncommitted until the next commit.

Why the gates missed it: no test exercises manage.md prose, and ENG-048 added a state-writing step to
the Final summary without checking the commit rule that precedes it. Same defect elsewhere: every mode
that ends in a Final summary (`run`, `drive`, `babysit`, a `drive once` pass, a milestone close) shares
this ordering; searched `commit`, `ended`, `Final summary`, `final summary` across `commands/`,
`agents/`, `pipelines/`, `references/`, and `scripts/drive-loop.sh`.

## Scope

- `commands/manage.md`, Run log, Final summary, Commits (and the phase-recording paragraph, which orders the
  closing board check and `$L release`): state once, in one place, the mode-end order, and have every
  other statement agree with it without restating it: closing board check (Question board), the
  stale-body sweep, build the message from the run log, append the `ended` line, the mode-end state
  commit, `$L release`, then return the message to the user. The `ended` line follows the sweep, so it is the
  last line of the log; the message is built before `ended` and the commit, so it does not depend on an
  uncommitted write; the commit sits between the `ended` line and `$L release`, and the message is
  returned after release.
- Other statements of when the mode ends get the same order: the Run log `ended` sentence, the drive
  text that ends a pass with the `ended` line, final summary, and retro handoff, the milestone-close
  End step, and the closing-board-check sentence in the phase-recording paragraph. Examples, not a closed list.
- When the mode-end state commit fails (the Read-only-file-system rule in Commits), the message already
  built still gets the Needs you item and the Factory issues bullet for that failure, and the `issue:`
  line it appends is the allowed exception to "`ended` is the last line of the log".
- Keep the Read-only-file-system rule in Commits and the "never a PR number" rule unchanged.

**Out of scope:** the per-wave state commit (the `On merge` updates in a wave's commit), and the commit
after deleting a stale `checkpoint.json` `milestone` record at pick time: both are mid-session commits,
not the mode-end commit, and neither contradicts the order above. Also out: the sweep and board-check
behavior itself, the push rules, scripts, and tests.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) `commands/manage.md` states the order closing board check, stale-body sweep, build the
  message, `ended` line, state commit, `$L release`, then return the message, so a `resolved:` line
  written by the sweep is in the commit.
- [ ] Base reading for the implementer's report (quote the base prose, file and base SHA): at the base,
  a session whose Final summary sweep appends a `resolved:` line after the `ended` commit leaves that
  line uncommitted; the changed text commits it.
- [ ] (respec 1) Every statement in `commands/` of when the mode-end commit happens agrees with the one
  place that states it: none places the commit before the closing board check or the stale-body sweep,
  and none has the `ended` line before the sweep. A search of `commands/` for `commit` and `ended`
  finds no such statement.
- [ ] (respec 2) On a mode-end state-commit failure, the text says the built message gets the Needs you
  item and the Factory issues bullet, and that the `issue:` line is an allowed exception to `ended`
  being the last log line.
- [ ] The Read-only-file-system handling and the no-PR-number rule in Commits are unchanged.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: message-build order, `ended` placement against the sweep, and whether the milestone-close
  and wave commits move.
- Changed: dictated the full order, put both other commits out of scope, rewrote the consistency criterion
  as a rule.
- Stands: no branch work existed.

## Re-spec 2 - 2026-11-16

- Underspecified: the state-commit failure path (message items, `issue:` after `ended`); "Files phase text" misnamed the phase-recording paragraph.
- Changed: Scope sentence and a criterion for the failure path; corrected the paragraph name.
- Stands: the mode-end order and the out-of-scope commits.

## Rework 1 - 2026-11-16 (review, text)

Findings:
- commands/manage.md:64-65 - invariant "Rules agree across agents" - (text). The rewrite limits the lock-release sentence to `run`, `drive` and `babysit`, so no text tells `milestone`, `debug`, `retro`, `discover` or `next` to release the lock; docs/guide.md:241 says an idle session holds its lock until the session ends.

Required fixes:
- [ ] (text) Replace the last sentence of that paragraph with exactly: "A `run`, `drive`, or `babysit` ends in the order Final summary gives, and `$L release $PROJECT_DIR` is its last command before the message returns. Every other mode that takes the lock does the closing board check (Question board) before its final summary, then `$L release $PROJECT_DIR` as the mode's last command."

Earlier gate record: review bounced at tip 086a44d5d671b597656c46ef7ba628a07587af99; no other gate had run.
