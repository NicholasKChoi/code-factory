# ENG-156-research-6 (frame)

**Question**: Drop the one ENG-156 follow-up (a possible duplicate `manager` row in the cost report)?

**Options**
- A) Keep defects only - keep only real defects in the backlog - this item is not a defect, so it is dropped anyway - none.
- B) Triage each - decide the single item on its own - one more decision for the owner for a nit - none.
- C) Drop all - delete the item - if agent names ever collide, a duplicate `manager` row appears in cost output, cosmetic only - none.

**Recommendation**: C. No wrong behavior today; the source calls it a nit unless agent names can collide. Owner attention is expensive (memory note), so do not spend it on a nit.

**Unknowns**: whether agent names can collide in practice (frame depth, not checked; `scripts/drive-cost.py` not read).

**Sources**: the manager's triage table and the BACKLOG.md item text passed in. No repo files read. `/home/choin/git/code-factory/templates/QUESTIONS.md` for the board shape.

**Board item**

    ## Q1: Delete the one leftover cost-report nit from the last ticket? Yes: it is removed from the backlog
    kind: confirmation
    blocks: backlog
    options: A) Drop it: nothing changes today, you lose a note about a rare cosmetic issue | B) Keep it in the backlog: it stays listed and may be triaged again later
    recommendation: A: no wrong behavior now, only a cosmetic risk if agent names collide
    research: reports/ENG-156-research-6.md
    priority: low

    Only you can say whether a cosmetic nit is worth keeping; nothing waits on this.
    - The cost report would print a second "manager" row if another agent were named "manager". Nothing prints wrongly today. Nit; recommend drop.
