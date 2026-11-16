# ENG-060 ticket, 1

**File**: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-060-batch-gate-recheck-simplify-rewrite.md

**Summary**: "Batch gate step 4 re-check treats a simplify-rewritten branch with unmoved origin as no move" (Bug, standalone, component commands, about 25 LOC of prose in commands/manage.md plus a CHANGELOG entry, no dependencies). Risk high: it changes the Batch gate control loop.

Cause: step 4's re-check detects a move only by calling `checkout.sh task`. The script's replay guard cannot tell a simplify rewrite (step 2's `rebase --onto`) from a real origin move, so it exits 4. Step 4 makes that a human-stop. The fix is prose only (Q56 A). Before calling `checkout.sh task` for an update task, the manager compares the branch's head on origin with the PR's recorded `headSha`. Equal means no move and the call is skipped. Different or unreadable means the call runs as today, so real moves and guard stops stay human-stops. `scripts/checkout.sh` is untouched (the guard is correct).

Criteria are prose-only per the bug rule: two concrete scenarios (unmoved origin gives no stop and tech-lead launches; moved origin still goes through `checkout.sh` and stays a human-stop), the unreadable-origin case, doc agreement across steps 1, 2, 4 and agents, and `checkout.sh` unchanged. The implementer picks the exact origin-head command and checks it against the checkout's origin remote.

**Diagrams**: Mermaid flowchart in read, act, record phases.

**Open questions**: none.

**Overlap**: builds on ENG-046 (merged), which documented the stop as expected; this ticket rewrites that prose. No open ticket overlaps. No scratch checkout was made.

**Lint**: `ticket-lint.py` passes with no output.
