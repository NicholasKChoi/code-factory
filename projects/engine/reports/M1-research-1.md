# M1-research-1: confirm M1 exit criteria (frame depth)

Source: `## M1` in MILESTONES.md (lines 5-36). Nothing new gathered.

**Question**: approve M1's six exit criteria as written so the designer can start?

**Options**
- A) Approve as written - designer starts on M1 - risk: criteria are fixed; later changes cost a rework.
- B) Approve with changes - owner replies with the change - small delay.
- C) Rework - owner says what M1 should be - redesign of the milestone.

**Recommendation**: A. The sequence puts the script harness first so the clone change is tested by it, and M1.5 (migration) and M1.6 (end-to-end drive pass) cover the main risks (losing in-flight branches, unproven real use).

**Unknowns**: whether the owner wants other scripts in the harness (M1.2 lists init-state, locate, lock, graph, discovery, and checkout steps); M1.1-M1.6 "covered by" is empty until planning.

**Sources**: MILESTONES.md:5-36; templates/QUESTIONS.md (item shape).

**Board item**

## Q?: Approve M1 (safe task checkouts plus a script test harness) as scoped? Yes: design starts
kind: confirmation
blocks: M1
options: A) Approve as written: design starts now | B) Approve with changes: you reply with the change | C) Rework: you reply with what M1 should be instead
recommendation: A: tests come first so the checkout change is verified, and migration and a real end-to-end run are included
research: reports/M1-research-1.md

Only you can say whether this is the right scope; the design of M1 waits on it.
- Goal: sandboxed sessions can make, use and remove task checkouts without writing into the code repo's git worktree data (GitHub issue #28).
- Goal: the plugin's shell scripts get a test harness against a scratch repo, so script changes stop showing "skipped" at the acceptance check.
- Tests cover the setup, locate, lock, graph and discovery scripts plus every script step touching a task checkout.
- Implementer and acceptance checkouts become standalone clones; review, suite, rebase, babysit, ticket and debug follow the same model, and all agent docs agree.
- Existing state with task worktrees upgrades by migration without losing an in-flight branch.
- Proof: one sandboxed run takes a ticket from ready to an opened PR with no worktree lines in its log.
- Order: test harness first, then clone checkouts.

### Answer
