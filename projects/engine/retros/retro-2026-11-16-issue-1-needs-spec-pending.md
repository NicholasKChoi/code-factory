# needs_spec rows: decide re-spec or spec-gate from the latest reports, and fold pending gate gaps into an owner-answer re-spec

Confidence: standard. Source: engine retro 2026-11-16, pattern 1.

## Problem

A `needs_spec` row does not record what it waits on. The manager works it out from memory or from a
counter comparison, and both went wrong on one ticket (ENG-051, 7 re-specs, 8 spec-gate runs):

1. **A re-spec ran without the pending gate gaps.** Spec-gate 1 returned five non-owner gaps and two
   owner questions; the row waited on the board. The next session routed the answers under manage.md
   Owner answers ("Affects one ticket: re-spec that ticket with the answer ... on `sonnet`: it
   transcribes a decided answer") and passed only the answers. Spec-gate 2: "It did not touch the five
   gaps from gate 1 ... each is still present in the ticket text". One re-spec and one gate run repeated.
2. **A gate ran on an unchanged ticket.** Spec-gate 6 returned NEEDS_SPEC and the pass ended. The next
   pass treated the row as re-specced, per Mode `next` step 2: "a `needs_spec` row with a
   `reports/<id>-ticket-<n>.md` newer than its last `<id>-spec-gate-<n>.md` was re-specced and is
   gate-eligible". `scripts/next.sh` `last()` returns "the highest `<n>`" of each kind and the rule is
   `last(id, "ticket") > last(id, "spec-gate")`. ENG-051 had ticket report 7 and spec-gate report 6,
   because one re-spec was held for an owner question and never gated. Spec-gate 7: "Both text gaps
   gate 6 reported are still in the ticket body".

The two counters drift apart whenever two re-specs run between gates, which every owner-answer hold
produces. After that the comparison is wrong in one direction or the other for the rest of the ticket.

## Suggested edit

`scripts/next.sh`: compare the newest report of each kind by modification time, not by `<n>`, and read
the newest spec-gate report's verdict:

- newest ticket report is newer than the newest spec-gate report: the row waits on spec-gate (today's
  forced `run` pick);
- newest spec-gate report is newer and says NEEDS_SPEC: the row waits on a re-spec with that report's
  gaps. Print it as its own reason (`re-spec pending: <ids>`), forced unless every gap is marked `owner`
  and its board item is open.

Add both cases to `tests/acceptance/` for next.sh, including the drifted-counter case (ticket-7 older
than spec-gate-6).

`commands/manage.md`:

- Mode `next` step 2: replace the parenthesis with "(a `needs_spec` row whose newest
  `reports/<id>-ticket-*.md` is newer than its newest `<id>-spec-gate-*.md` was re-specced and is
  gate-eligible; one whose newest spec-gate report is newer waits on a re-spec with that report's gaps)".
- Owner answers, "Affects one ticket": after "re-spec that ticket with the answer", add "and with every
  gap of its newest spec-gate report when that report is newer than its newest ticket report. A re-spec
  that carries gate gaps takes the model the Risk table gives for resolving gate findings, not `sonnet`."
- Re-spec route: the same sentence where it says "launch `code-factory:ticket` in re-spec mode with the
  findings".

## Would it have stopped each occurrence

- 10:58: spec-gate report 1 (23:08) was newer than ticket report 1 (23:07), so the answer re-spec would
  have carried the five gaps. Gate 2 would have judged a ticket with them folded.
- 11:34: spec-gate report 6 was newer than ticket report 7, so the row would have gone to re-spec 7
  directly. Gate 7 would not have run.
