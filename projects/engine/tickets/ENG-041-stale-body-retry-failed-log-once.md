# ENG-041: Log a stale-body retry failure once per file, not at every check point

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 8 (prose in commands/manage.md Stale PR body; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "commands/manage.md Stale PR body (after ENG-039): when the head matches but the PATCH fails, a new `needs-you:` line is logged at every check point" (found by the ENG-039 implementer)

## Context

`commands/manage.md` Stale PR body has the manager retry a saved body at every check point (each Batch
gate entry, each Auto-merge consideration of the PR, a tech-lead failed-rewrite return). It
logs two kinds of `needs-you:` line for a stale-body file.

### Cause

In the "Equal" bullet, a failed retry PATCH logs `needs-you: PR #<n> body retry failed for <file>: <that
command>` with no condition, and the file stays, so the next check point retries, fails again, and logs
another line. The "Different" (head-moved) bullet is conditioned: it logs only when no run log holds an
open head-moved line for that PR and file (the Open rule). That condition was added in ENG-039 for the
head-moved line only; the retry-failed line was left unconditioned. The Open rule already covers both
line kinds ("retry failed or head moved"), so the repeated lines stack under Needs you and in the run
logs while one open line already blocks Auto-merge.

Why the gates missed it: this is a prompt rule in `commands/manage.md`, which no test exercises, and
ENG-039's review read the once-per-file rule against the head-moved case only. Same defect elsewhere:
the head-moved bullet is the only other stale-body `needs-you:` line; no other text in `agents/`,
`pipelines/`, or `docs/guide.md` states the retry-failed logging rule (searched for `retry failed` and
`body retry`).

## Scope

Prompt-only change; the retry itself, the file's lifetime, and which `needs-you:` lines exist are
unchanged. Only how often the retry-failed line is logged changes.

- `commands/manage.md`, Stale PR body, "Equal" bullet: log the retry-failed `needs-you:` line only when
  no run log of the project holds an open retry-failed line for that PR and file (the Open rule),
  the same condition the head-moved bullet states. The failed retry still leaves the file in place and
  is still retried at later check points. State the once-per-file condition in one place, so both
  bullets share it instead of repeating it.
- Consider the case where the retry fails, the line is open, and a later retry succeeds: success closes the
  item and logs the `resolved:` line as today; a retry failing after that (a new file) logs a new line.
  Check that the paragraph reads correctly for this sequence and for a head-moved line followed by a
  retry-failed line on the same file (a file whose head later matches cannot occur, since the recorded
  SHA never changes, so the two kinds do not mix on one file; do not add handling for it).
- Check docs: the Final summary and Auto-merge statements that a stale-body `needs-you:` line is open
  per the Open rule stay true; fix any statement of the retry-failed line that implies it is logged
  at every attempt.

**Out of scope:** the BACKLOG item about `resolved:` lines for owner-deleted files being added only at
check points; any change to the head-moved behavior; code, scripts, or tests.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The Stale PR body text states that a failed retry for a file logs its `needs-you:` line only when no
  run log of the project holds an open retry-failed line for that PR and file, and that a failed
  retry otherwise logs nothing and leaves the file for the next check point.
- [ ] A retry-failed line and a head-moved line follow one stated once-per-file condition, so the
  two bullets agree and the Open rule still names both kinds.
- [ ] A retry that fails again after the file's `resolved:` line exists (a new file or a new failure
  after a closure) is stated to log a new line; no text makes a resolved line suppress later lines.
- [ ] The failed retry still keeps the file and still blocks Auto-merge; no text weakens either.
- [ ] No other statement in `agents/`, `commands/`, `pipelines/`, `references/`, or `docs/guide.md`
  says the retry-failed line is logged at every failed attempt.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-15 (review, text)

Findings: commands/manage.md:958-960 (text): "A `resolved:` line closes only the line it follows" contradicts the Open rule at manage.md:950-954, which closes every earlier needs-you line for the same PR and file in any run log. Details in reports/ENG-041-review-1.md. Prior gates passed tip d28c18bd1af6e6f57c56f0f1ba1f8f424dc9ed5a (spec-gate on the ticket only).

### Required fixes
- [ ] (text) At commands/manage.md:958-960 replace that sentence with: "A `resolved:` line closes every earlier line for its PR and file (open rule above), never a later one: a failure after it (a new file, or a new failure of a file after a closure) logs a new line."
- [ ] (text, non-blocking) Reword manage.md:926-928 so it is clear what "logs" refers to ("...the next check point retries it and logs the line only under the once-per-file rule below").
