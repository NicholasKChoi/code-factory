# ENG-058: Place handoff filing in the Final summary order

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 8 (prose in commands/manage.md Final summary and Handoffs; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "commands/manage.md Handoffs: in a drive pass with questionBoard true, handoff items are filed as state writes, but the Final summary order (ENG-052) does not say when that filing happens" (found by the ENG-052 review)

## Context

Prompt-only change: the fix is prose in `commands/manage.md`, so no test can read it; a base reading
replaces the regression test (agents/ticket.md, For a bug).

### Cause

`commands/manage.md`, Mode: `drive`, Handoffs: in a drive pass with `questionBoard` true, everything under
Needs you that the board does not already carry is filed as a `kind=handoff` item. Filing is a write to
the board (`QUESTIONS.md`, state). `commands/manage.md`, Final summary, lists seven ordered steps (closing
board check, stale-body sweep, build the message, `ended` line, state commit, `$L release`, return the
message) and none is the handoff filing. The set of handoff items is the message's Needs you list, so it
is known only once step 3 has built the message. A filing done at step 5 or later is not in the state
commit; a filing done before step 3 cannot know the final Needs you list (the sweep can add or close a
stale-body `needs-you:` item).

Why the gates missed it: no test exercises manage.md prose, and the Final summary order was written for
the log and message writes without checking the board writes Handoffs adds. Same defect elsewhere: the
other drive-pass endings (a terminal pick, milestone close with the Open-PR pass, a `drive once` pass)
all end through this same Final summary order, so one placement covers them; Handoffs is the only
section that files at the end of a pass (the filings elsewhere, "filed on the board when `questionBoard`
is true", happen when the item arises mid-pass).

## Scope

- `commands/manage.md`, Final summary: add the handoff filing to the ordered list, after the message is
  built and before the `ended` line and the state commit, so the filed items are in the commit and
  `ended` stays the last log line. It applies only to a drive pass with `questionBoard` true; other
  modes and `questionBoard` false skip it.
- `commands/manage.md`, Mode: `drive`, Handoffs: refer to that step as the moment of filing rather than
  restating the order; the Handoffs text and the Final summary text agree without duplicating each other.
- A handoff item the closing board check already routed or the board already shows open is skipped as
  Handoffs says today; keep that rule. (respec 1) The message is built before the filing, so after
  filing the message is amended to name each filed handoff's `Q<n>` (Owner questions rule), before the
  `ended` line and the state commit. A filing that fails is logged as an `issue:` line appended before
  `ended` (no exception to `ended` being last: the filing precedes `ended`), the already-built message
  is amended with the Factory issues bullet as the commit-failure paragraph does, and the item stays
  under Needs you without a `Q<n>`.
- Other statements of the mode-end order that list its steps (for example the drive text on a pass
  ending in a terminal pick or milestone close, and the phase-recording paragraph) agree with the
  new step. Examples, not a closed list.

**Out of scope:** the content and format of handoff items, the commit rules, the Read-only-file-system
rule, scripts, and tests.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `commands/manage.md` Final summary places the handoff filing after the message is built and before
  the state commit, and before the `ended` line, so a filed item is in the mode-end commit and `ended`
  stays the last log line.
- [ ] Base reading for the implementer's report (quote the base prose, file and base SHA): at the base,
  the Final summary order has no handoff filing step, so a drive pass with `questionBoard` true files
  its handoff items at an unspecified point, possibly after the state commit, leaving them uncommitted;
  the changed text commits them.
- [ ] The text says the filing applies only to a drive pass with `questionBoard` true, and a skipped
  item (already open on the board) is not filed twice.
- [ ] (respec 1) On a failed filing, the text says the item stays under Needs you in the message, an
  `issue:` line is logged before the `ended` line with no exception to `ended` being last, and the
  built message is amended with the Factory issues bullet.
- [ ] (respec 1) The text says the message is amended after filing to name each filed handoff's `Q<n>`,
  before the `ended` line and the state commit.
- [ ] Every statement in `commands/` of the mode-end order agrees with the Final summary list: none puts
  the handoff filing after the state commit or before the message is built. A search of `commands/` for
  `handoff` finds no such statement.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: the failed-filing rule borrowed the commit-failure `ended` exception though filing precedes `ended`, and the `Q<n>` of filed items was not placed against the already-built message.
- Changed: `issue:` line before `ended` with no exception, message amended with the Factory issues bullet and with each filed `Q<n>` before `ended`; search framing of the order criterion replaced by named candidates.
- Stands: the placement (after message build, before `ended` and the commit), the drive-with-`questionBoard`-only limit, and the Cause.

## Rework 1 - 2026-11-16 (review, text)

Review bounced at tip 8b79e764a346fc9d194d6b6efe57ae0ef9a71ba9 (report reports/ENG-058-review-1.md).

### Findings

- `commands/manage.md:766`: Handoffs says every handoff item is filed "at the step Final summary gives for it", but a required `/code-factory:upgrade` item is filed in Load state (lines 26-29) before the lock, and the pass stops without a Final summary. (text)

### Required fixes

- [x] In Handoffs, replace "is filed as a `kind=handoff` item, at the step Final summary gives for it: a terminal pick" with "is filed as a `kind=handoff` item, at the step Final summary gives for it, or, for a required upgrade found while loading state, at once before the pass stops (Load state): a terminal pick", then rewrap to about 100 columns.
