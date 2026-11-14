# ENG-005 spec gate 2

Verdict: NEEDS_SPEC

Read at origin/main (d0b15a2) plus the ticket, design/M1.md (Contracts, `convert` and migration rows, Defaults), the ENG-003 and ENG-004 tickets, TASK-GRAPH.md, and the local branch tip `eng-001-acceptance-harness-fixture` for the fixture. ENG-003 is still `needs_spec` with no branch, so checkout.sh helper names cannot be spot-checked; the ticket says they are the implementer's choice, which is fine.

All four gaps from gate 1 are closed (lint command, stateVersion rule, `allow.sh` stdout, exit 2 in the header). The respec 2 rows (judging order, operation in progress, branch differs from path, skips leave exit code alone, exit 5 message) match design/M1.md word for word. ENG-003's ticket does state the exit 5 message naming both remedies. `allow.sh`, `state-version.sh` (reads `required: yes` in the first 5 lines), `migrations/001-state-clone.sh`, and the opt-in regexes against the rule strings `allow.sh` writes were checked and match. The fixture's `legacy_worktree(branch|None)` exists and handles nested branch names. Only one test line on the ENG-001 branch pins the template (`worktreeRoot: worktrees ` followed by a space) and it survives the comment change. No `bot/tests` test depends on `stateVersion`/`worktreeRoot` in a way the change breaks.

## Gaps

1. Acceptance criteria, "After conversion, `checkout.sh task ... reused or updated`" criterion, last sentence - "`<code repo>/.git/worktrees` does not exist when the test has converted every worktree it made" contradicts what Scope requires. Scope and the design remove only `<common>/worktrees/<name>` with `rm -rf`; I confirmed in a scratch repo that `rm -rf .git/worktrees/<name>` leaves the empty `.git/worktrees` directory in place (only `git worktree prune/remove` rmdirs it). An implementer following the design fails this criterion, or adds an unspecified `rmdir` to satisfy it. Proposed fix: reword to "`<code repo>/.git/worktrees` holds no entry for any worktree the test converted or removed (the empty directory itself may remain)". Criterion 1 already covers the specific `worktrees/<name>` removal.

## Notes (non-blocking)

- The fixture's detached `legacy_worktree(None)` always lands at `<root>/scratch-legacy`, so one `Scratch` holds one detached worktree. Tests that need a detached removal and a detached mid-operation worktree together need two `Scratch` instances or a hand-made worktree; acceptance-test should know.
- A worktree whose `.git` file has no parseable `gitdir:` line is not covered by the design; treating it as `broken worktree link` is the natural choice and keeps the closed reason list.
- Exit 5 handoff: ticket conditionally adds the `convert` rerun to the message "if at this ticket's base it does not name it". ENG-003's ticket requires it, so this should be a no-op; fine as written.
- Size (~200 LOC), risk `high` (criticalPaths-class swap, order-sensitive), Invariants, diagrams, On merge `none`, Depends-on, unverified assumptions, open questions (none), docs scope (`templates/REPO.md` comment, CHANGELOG; ENG-006 owns prompts), and no throwaway overlap with ENG-004/006 are in order.
