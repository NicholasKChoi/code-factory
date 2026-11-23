# ENG-152 spec-gate report 2

Verdict: NEEDS_SPEC

Read at origin/main (fetched). Lint: `ticket-lint.py --graph ... --spec` exit 0, one warning (LOC 600 above ~400; the
estimate gives its one-unit reason, accepted again, see Notes). Dependency read: ENG-151 ticket (its end state).
Siblings read: ENG-153, 154, 155. No scratch checkout; judged from file reads.

Round 1 gaps are closed: unknown/`reviewed`/`spec_ready` handling, re-spec to `rework`, delta tip home (the `bounced tip:`
field), re-spec model, risk drift, config fields and `models` forms, rework on an open PR, `CLAUDE_BIN`, lock renewal,
concurrent writes, input validation (PROJECT.md Decisions 2026-11-23 and design (j)), and unverified assumptions.
The gaps below are new or left over.

## Gaps

1. **Contract mismatch with ENG-151 (item 5/13)** - mechanical. ENG-151 Scope 2a requires `tip` for acceptance-test `PASS`
   and `IMPL_DEFECT`, and requires fixes for REQUEST_CHANGES and IMPL_DEFECT. So:
   - the criterion "acceptance PASS with no `tip:` writes a `return` handoff line" cannot hold: that report is `Unparsed`,
     so the driver reruns and then writes an `error` line;
   - Scope 9 "a PASS with a missing or unknown tip" and Scope 10 "a REQUEST_CHANGES or IMPL_DEFECT report with no fixes goes to
     the handoff" name states `verdict.parse` never returns.
   Fix: Scope 9 and the criterion say a PASS whose `tip:` is not a commit in the checkout (`cat-file -e` fails) gives the `return`
   line; a PASS with no tip is the unparsed path already covered by the rerun criterion. Drop the no-fixes sentence from Scope 10,
   or state it as a defensive case with no criterion.

2. **`passed tips:` accumulation is ambiguous and untested (items 2, 16)** - unmarked. Scope 10 says `<list>` holds the gate that
   passed this pass "plus every gate the previous Source line listed". With repeated bounces this gives wrong or contradictory
   lists: acceptance-test bounces (Source lists `review=A`), review runs in delta from A, approves B, acceptance bounces again:
   is the list `review=B` or `review=A, review=B`? And when review itself bounces a later rework, the previous line's `review=A`
   is stale (that gate did not pass at the new tip), and Scope 9 would run review in delta from A and "in full" at once.
   An implementer guesses; a wrong tip means a gate checks only a delta over code it never approved (delta review is where a
   defect gets through). Fix: state the rule: each gate appears once with the tip of its latest pass, a new pass replaces the older
   entry, and the gate named in the heading (the one bouncing now) is dropped from the list; add a criterion over a three-bounce
   sequence (acceptance bounce, review passes at a new tip, acceptance bounces again, then a review bounce) asserting each Source
   line and the delta/full launches that follow.

3. **Hotspot criteria missing (item 16, `high`)** - mechanical (cases Scope already states; add a criterion for each):
   a. Rework section written, then `ticket-lint.py <ticket>` reports an error (Scope 10): handoff line, the edits stay, the row's
      status is as Scope says. No criterion today.
   b. State commit contents (Scope 14): the commit holds every path the pass changed (graph, ticket, run log, handoff file) and
      the state tree is clean after; today only the commit message is asserted, so a pass that leaves the ticket edit or handoff
      uncommitted passes every test (and a commit is not undone by a revert).
   c. A review `BLOCKER`, an implementer `blocked` or `needs_spec`, and an unknown word (Scope 8, 9 "any other word") each go
      to the handoff with the row's status unchanged (`in_progress` for the implementer); only `bounced` and a spec-gate owner
      gap have criteria.

4. **Exception before the first change (item 13)** - mechanical. Scope 14 covers an exception after the first change. ENG-154
   relies on the driver's end state being "an uncaught exception prints `result: error` and exits 1". Scope 14 should state it for
   an exception before the first change too (`result: error`, `reason: <text>`, exit 1, no run log, no commit, lock released);
   add a case to the exception criterion.

5. **Risk-drift status is ambiguous (item 13)** - mechanical. Scope 7 sets `needs_spec` before launching the ticket agent, then
   says that on a `risk:` change the item goes to the handoff "and the row is not changed". The criterion says "leaves the
   row's risk and status unchanged". Fix: say the row stays `needs_spec` with its `risk` column as before (a `draft` row is
   already `needs_spec` by then), and the criterion asserts `needs_spec`.

## Notes (non-blocking)

- LOC 600 is over ~400 (warning, estimate gives its one-unit reason; round 1 was 500). Accepted; if the implementer finds it grows
  past ~800 (lint error), split the prescan from the stages.
- Scope 4 "QUESTIONS.md has an answered item": say the file is `PROJECT_DIR/QUESTIONS.md` read through `bot/board.py ... list`
  (state column 3), as `next.sh` does, so the implementer does not parse the file by hand.
- Scope 3 reads `babysit` but nothing in this ticket uses it (ENG-153 does); harmless, or move it to ENG-153.
- Scope 7/9 `needs_spec` prescan test uses `next.sh gaps`, which prints nothing for a row with no spec-gate report at all; such a
  row passes the prescan and gets spec-gate. Fine, but no criterion pins it.
- The respec threshold check (non-text, non-rebase Rework sections reaching `respecThreshold`) hands off more often than
  manage.md Re-spec route (same criterion or two gates); conservative and stated, so accepted.
- `--model` receives aliases `sonnet`/`opus`/`haiku` from `models` or the table; add to Unverified assumptions that `claude -p
  --model` accepts them (drive-loop passes the same kind of value).
- The tests import a function from `run-pass.py` (hyphenated name): use `importlib` by path, as ENG-151's tests do.
- Item 17: no exception clause against a rule stated elsewhere; the deviations from manage.md (Scope not edited, rework on opus
  at any non-text rework, acceptance-test not skipped after text-only) are named and ENG-155 owns the manage.md note.
- Item 14: the `tested awaiting Batch gate` handoff line is removed by ENG-153; accepted as sequenced.
- Item 9: On merge `none` is right; ENG-152 adds no command the factory uses until ENG-154 wires it.
