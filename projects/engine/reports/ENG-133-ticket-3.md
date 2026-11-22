# ENG-133 ticket report 3 (Re-spec 1)

**File:** `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-133-drive-loop-run-claude-cap.md`

## Summary

"Launch drive-loop sessions through run_claude with plugin-only flags and a context cap". Feature, M3, scripts, risk high, about 135 LOC. Depends on ENG-131, which is now integrated. I folded in all three gaps from spec-gate-2. Nothing needed an owner decision.

1. **Stub check command.** Scope 2 now says the stub runs `pass-context.sh check gate`. I checked at origin/main that the script needs a unit and exits 2 without one. Unverified assumptions now say `pass-context.sh check <unit>`.
2. **Marker hotspots.**
   - Criterion 8 now covers three cases: a directory, a symlink to a regular file holding `<tokens> <cap>`, and a FIFO (run under a timeout). Each must log the `issue:` line, log no `cap:` line, and leave the path in place. For the symlink, the target must be unchanged. A test fails if the loop follows the symlink or blocks on the FIFO.
   - A new criterion covers a malformed regular-file marker that the stub writes directly. It must log a `cap:` line with the pass's `context=` peak and the loop's cap, and show `changed=yes`.
   - Scope now says that only a regular file that is not a symlink counts as a hit. It also says that a path found non-regular before the session is never a hit.
   - Scope adds a stub option to write a raw marker, and notes that tests assert the `cap:` and `issue:` lines are present, not their order.
3. **`capped` counter.** Scope now says the fingerprint result is computed on its own and kept in its own variable, before either override of `changed`. Criterion 5 gains a case: two cap passes that each also leave an unfinished agent and do not move the fingerprint still stop the loop. A test fails if `capped` is computed from `changed`.

Other edits:
- The Overlap line marks ENG-131 as `integrated`.
- I added `## Re-spec 1 - 2026-11-22`. The ticket had no earlier Re-spec sections.

**ticket-lint:** no errors and no warnings (rc 0).

## Diagrams
I kept the existing flowchart, which covers both the control loop and the components the change crosses. It did not need changes.

## Open questions
none

## Overlap
Unchanged: ENG-123, ENG-128, ENG-129, and ENG-130 touch other sections of `commands/manage.md`, `docs/guide.md`, and `CHANGELOG.md`. No in-flight ticket touches `scripts/drive-loop.sh` or its test.

## Lint checklist
This is a high-risk ticket, so I skipped the self-check and spec-gate runs on it.
