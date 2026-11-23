# ENG-152 spec-gate report 3

Verdict: NEEDS_SPEC

Read at origin/main (fetched). Lint: `ticket-lint.py --graph ... --spec` exit 0, one warning (LOC 600 above ~400; the
estimate gives its one-unit reason, accepted in rounds 1 and 2, and still holds). No scratch checkout; judged from file reads.
Siblings read: ENG-151 (end state), 153, 154, 155. Also read: manage.md Graph, Rework in place, Re-spec route, Cap, Risk and
model choice; `next.sh` (gaps, report, board and BACKLOG tag rule); `lock.sh`, `graph.sh`, `drive-loop.sh` `limit_reset`.

Round 2 gaps are closed: the ENG-151-unreachable criteria, the `passed tips:` rule (each gate once, latest pass, heading gate
dropped; the multi-bounce criterion pins it), the hotspot criteria (lint after Rework, BLOCKER and implementer handoffs, commit
contents), the exception before the first change, risk-drift status, `openPRs` having no branch. Consistent with ENG-151's
cross-field rules, and with ENG-153 (suite Rework, `tested` handoff line), ENG-154 (allow rule, caller of the driver) and
ENG-155 (handoff line grammar).

## Gaps

1. **Row status after a lint error on a driver-written Rework (item 13, 16)** - unmarked. Scope 10 says a `ticket-lint.py` error
   "goes to the handoff (the edits stay)", and Scope 9 says "write the Rework section, set `rework`, and bump `reworkCount`".
   Neither says whether the row is set `rework` (and `reworkCount` bumped) when lint fails, or stays at its gate status. The
   criterion asserts only that the section and edits stay and an `error` handoff line exists. This is a hotspot on a
   state-changing order of operations: the two outcomes differ on `reworkCount` (a cap) and on what the manager finds. An
   implementer guesses. Fix: state the order (write, lint, then set/bump, or set/bump then lint) and the resulting row status and
   `reworkCount`; extend the criterion to assert the row's status and `reworkCount` after the lint failure.

2. **Stage 3 on a stacked `needs_review` or `reviewed` row (item 1/13)** - unmarked. Scope 8 hands a `ready`/`rework` row with a
   non-`integrated` `dependsOn` to the handoff, but Scope 9 has no such rule. A manager-left stacked row at `needs_review`
   reaches the review launch, and manage.md Files gives a stacked review its dependency branch checkout, which the driver's
   `LAUNCH_INPUTS` and cwd do not carry. Fix: add the rule to Scope 9 (a `needs_review` or `reviewed` row with a non-`integrated`
   dependency goes to the handoff as kind `state`, no launch) and a criterion for it.

3. **False cross-reference in Scope 6 (item 13, 17)** - mechanical (c). Scope 6 says the opus-at-any-non-text-rework rule is
   "deliberately above manage.md's rule, which ENG-155's note states". ENG-155 Scope 4 (the Rework in place note) covers the
   driver-written Rework form only; no ENG-155 text states the model rule. Fix: delete the clause, or reword it to the true
   basis (manage.md Risk and model choice, "Unsure means the higher tier", covers an unclassifiable bounce); do not point at an
   ENG-155 statement that does not exist. (If the owner wants it stated in manage.md, it is a new ENG-155 item, not this one.)

4. **Derived branch name has no criterion (item 2, 16)** - mechanical (b). Scope 8 derives `<branchPrefix>-<nnn>-<slug>` from the
   ticket file name for a `ready` row without a `branch`. The criterion "gets a task checkout" does not pin the name, so a wrong
   derivation (case of the prefix, which part of the file name is the slug) passes every test and creates a pushed branch name
   the factory keeps. Fix: add a criterion that the checkout path and the row's `branch` column equal the rule's output for a
   fixture ticket file, with a mixed-case id and a multi-word slug. (Note: real branches here are sometimes hand-shortened, for
   example `eng-142-allow-coverage-every-call-on-a-line` from ticket file `ENG-142-allow-coverage-checks-every-...`, so the rule is
   the driver's own; Scope states it, which is enough.)

## Notes (non-blocking)

- Scope 4 says the QUESTIONS.md read goes through `board.py ... list`; say the file is `PROJECT_DIR/QUESTIONS.md` and that a
  missing file or a failing `board.py` follows the "failing read is exit 10" rule (next.sh swallows the failure, the driver should
  not).
- Scope 3 reads `babysit` but nothing in this ticket uses it (ENG-153 does); harmless.
- Timeout (Scope 5): say the kill covers the session's process group, so a killed `claude` leaves no child holding a port or the
  report file (common.md Processes). The criterion only asserts the rerun.
- Stage 3 as two groups (reviews, then acceptance-tests for approved rows) versus per row is unstated; either is fine, but pin
  the choice if a parallel-limit test depends on it.
- Item 14: the `tested, awaiting Batch gate` handoff line is removed by ENG-153; accepted as sequenced.
- Item 9: On merge `none` is right. The allow rule for `run-pass.py` is ENG-154's (its Scope 7).
- Item 12: hand readers for REPO.md, PROJECT.md, checkpoint.json are covered by the PROJECT.md Decisions line (stdlib-only).
