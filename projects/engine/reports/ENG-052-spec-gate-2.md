# ENG-052 spec gate 2

Verdict: NEEDS_SPEC

Base: origin/main after `git fetch origin`; commands/manage.md lines 40-72, 196-258, 338-347, 620-630, 722-740, 800-812, 1028-1038.

Gate 1's gaps are closed. Scope now dictates the order, the wave commit and the pick-time milestone commit are out of scope, and criterion 3 is a rule. One new gap comes from the dictated order.

## Gaps

1. Scope / criteria (Read-only rule) - the order builds the message before the state commit, but the unchanged Read-only rule in Commits says a failed commit logs an `issue:` line and puts the conversion command under Needs you. The ticket keeps that rule unchanged, and Final summary says Factory issues lists the `issue:` lines. With the message built before the commit, the commit-failure result cannot be in it, so the implementer must guess. Options: the message gains the Needs you item and Factory issues bullet after the failed commit, or the failure is only logged. The `issue:` line would also land after `ended`, which contradicts "`ended` is the last line of the log". Proposed fix: add one sentence to Scope stating that when the mode-end commit fails with Read-only file system, the already-built message gets the Needs you item and the `issue:` bullet added before it is returned, and that the `issue:` line is appended after `ended` (or is the one allowed exception to "last line"). Alternatively build the message after the commit and drop "message does not depend on an uncommitted write", but then the `ended` line is not in the message's source run log. Pick one.

## Notes

- Scope says "Files phase text" for the closing-board-check/`$L release` sentence. That sentence is manage.md lines 64-65, under the phase-recording text after Manager lock, not under `### Files` (line 66). The implementer will find it by the quoted wording, so this is not blocking. Say "the phase-recording paragraph" instead.
- Line 64-65 already puts `$L release` as "the mode's last command" before the final summary. The new order (commit, release, return message) agrees, but that sentence must be reworded so "before the final summary" does not conflict with "the message is built before `ended`". Covered by the consistency criterion.
- Lines 1031-1034 (Stale PR body: sweep "after the closing board check and before Needs you is built") and 343 (closing board check "before the final summary") already agree with the new order. They need no change beyond what criterion 3 checks.
- scripts/drive-loop.sh, scripts/next.sh, agents/ and pipelines/ have no statement of the mode-end commit or the `ended` ordering (searched `ended `, `release`, `commit`). Scripts are rightly out of scope.
- Risk `standard`, Invariants, Unverified assumptions `none`, On merge `none`, no diagram, CHANGELOG `## Unreleased` exists: all fine.
- Criterion 2 (base reading) is a report requirement, not an outcome of the change; keep it but do not count it as a testable criterion.
