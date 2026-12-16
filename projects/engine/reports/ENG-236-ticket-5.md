# ENG-236 ticket (report 5, re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-236-refresh-checks-failed-prs-after-base-moves.md

Both [mechanical] gaps from spec-gate report 4 are folded in. I applied the stated fixes and did not re-explore.

- Gap 1: added two criteria, each tagged (respec 2).
  - A pushed refresh creates a missing `checkpoint.json`, `openPRs`, or PR entry and keeps the other keys.
  - A write that fails after a successful PUT prints `failed` naming the pushed head, exits 1, and sends one PUT.
- Gap 2: the Scope `test_next.py` bullet now says that any `MergePickTest` row ENG-234 adds with a carried head and a different recorded head moves to the firing expectation. Rows with the same head, no recorded head, or no carried head keep non-firing.
- I appended a `## Re-spec 2` section. The ENG-234 references are unchanged.

ticket-lint reports no errors. It still warns `sibling-overlap` against ENG-225, 226, 227, 228, and 233 and `review-only` on criterion 106.

- `sibling-overlap`: the ticket's Ordering bullet answers it. Those tickets edit other sections of the shared files, and the no-growth byte rule on `commands/manage.md` holds the shared budget in any merge order.
- `review-only`: criterion 106 is on doc and prompt text, which a reviewer may confirm.

I did not run the pattern search for the mechanical fixes beyond the two sites named. I ran no scratch checkout.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-236-refresh-checks-failed-prs-after-base-moves.md
risk: high
questions: 0
