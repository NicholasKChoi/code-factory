# ENG-068 spec-gate report 1

**Verdict: NEEDS_SPEC**

## Gaps

1. Scope 1 and criterion 3 (owner) - the spec-gate item offers an "owner gap asking to waive the test", but
   tech-lead (unchanged, the stated backstop) says "Do not drop the entry" and returns
   `NEEDS_SPEC - no PRs opened` for any Review focus entry without a pinning test. It has no waiver
   mechanism. A waived ticket would pass spec-gate, get built, and bounce at tech-lead, which is exactly the
   late bounce this ticket removes. The implementer would have to guess how a waiver is recorded and
   honored. Fix: drop the waiver option; the only proposed fix is to move the decision into code with a test
   on that code. Or the owner decides tech-lead honors a recorded waiver and puts that change in Scope
   (tech-lead is currently Out of scope).

2. Scope 1 and criterion 2 - the item defines "the logic tech-lead would put under Review focus" as three
   classes (a `criticalPaths` symbol, an order of operations, an unwatched irreversible action). The
   tech-lead.md Review focus template has no such definition ("how this could break in production"), so
   spec-gate's set can differ from tech-lead's, and criterion 5 asks the two to agree. Fix: define the set
   as every entry tech-lead would write under Review focus, with the three classes as examples. Or state the
   classes' source (design, Decision, or owner answer) in the ticket.

## Checks that passed

- Files exist at origin/main: `agents/spec-gate.md` Check (items 1-15), `agents/ticket.md` Write ("Logic a
  reviewer would have to check by eye" bullet, line 128), `agents/tech-lead.md` Untested hotspots.
- No test depends on the prose: grep of tests/ finds only report filenames in `tests/acceptance/test_next.py`.
- No doc enumerates the gate's checks (README and docs/guide.md only list spec-gate as a readiness gate).
- Risk `standard` is right: agent prompts are not in `criticalPaths`.
- Open questions none; On merge `none`; Unverified assumptions `none` is right for prose-only change.

## Notes

- ENG-067 also edits `agents/ticket.md` (Explore first, a different section from Write), so there is no
  throwaway overlap. The two tickets could still collide on rebase, and an order is not stated.
- Criterion 6 (the implementer's report quotes base prose) is a report requirement, not a repo-visible
  outcome; keep it, but it is review-checkable only from the report.
