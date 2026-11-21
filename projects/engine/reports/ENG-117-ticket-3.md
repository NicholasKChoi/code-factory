# ENG-117 ticket re-spec (report 3)

**Verdict: re-specced, ready for spec-gate**

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-117-lock-sh-wait.md

## Summary

"Add `lock.sh wait` so an interactive mode can wait for a held manager lock". Chore, component scripts, Milestone none, Risk high (`scripts/lock.sh` is a criticalPaths file), LOC estimate 50 (up from 40), Depends on none. All gaps in spec-gate report 2 are folded in, along with the manager's decisions:
- `wait` branches in the shell before the top-level `exec 8>` / `flock 8`. Each attempt is a fresh `lock.sh acquire` child process with the same env, so each attempt gets a fresh `epoch` and repo resolution. Each attempt is decided by the child's exit code, never its output.
- At the deadline, one final attempt is made, so a timeout of 0 is one attempt.
- Timeout is a non-negative integer in seconds. A decimal, non-numeric, or negative value exits 2.
- A child exit other than 0 or 3 stops the wait at once. The wait then exits non-zero (not 0 and not 3), the child's error reaches the caller, and `ACQUIRED` is not printed.
- Invariants now also lists "Merging stays gated" and "Plugin paths stay portable". The manage.md example must use `$L`.
- manage.md must state which timeout the session passes and that the Bash call timeout is set above it. This comes from the non-blocking note. The Bash tool's default timeout is shorter than any useful wait.
- Criteria tagged `(respec 1)`:
  - The release test and the lapse test synchronize on the first-refusal stderr line.
  - The lapse test fails if attempts share one lease clock.
  - New: a final attempt at the deadline.
  - New: a child non-0/3 exit (the untested hotspot).
  - A decimal-timeout row is added to the exit-code table.
  - The manage.md prose criterion is extended.
- The README note was added to Scope 3: there is no `lock.sh` mention at the base.

Appended `## Re-spec 1 - 2026-11-21`.

## Diagrams

The flowchart was updated. It now shows the child acquire process, an exit-code branch that includes the "other exit" path, and the final attempt at the deadline.

## Lint

`ticket-lint.py --graph ... --spec <code repo> origin/main` printed nothing and exited 0. I skipped the spec-gate items 1-15 self-check because the ticket is `high` risk and spec-gate runs on it.

## Open questions

none

## Overlap

None with code. ENG-116 also edits CHANGELOG `## Unreleased`, and Scope 4 already handles that. I made no scratch checkout and ran no tests. No new mutation criterion targets existing code.
