# ENG-152 spec-gate report 4

Verdict: READY

Read at origin/main (fetched). Lint: `ticket-lint.py --graph ... --spec` exit 0, one warning (LOC 600 above ~400; the estimate states why it is one unit, accepted in rounds 1-3, still holds). No scratch checkout; judged from file reads. Read ENG-151 (dependency, end state), ENG-153 and ENG-155 (handoff id), design/M4.md decisions (g)-(j), manage.md Rework in place, tests/acceptance/test_allow_coverage.py.

## Round 3 gaps, closed

1. Row status after a Rework lint error: Scope 9 now says set `rework` and bump `reworkCount` only on a clean lint; on error the row keeps its status and count, the section stays, an `error` line goes to the handoff. The criterion asserts `needs_review` and unchanged `reworkCount`.
2. Stacked `needs_review` or `reviewed` row: Scope 9 hands it off as kind `state`, no launch; a criterion covers it.
3. False ENG-155 cross-reference: Scope 6 now rests on manage.md "unsure means the higher tier".
4. Derived branch name: new criterion pins the checkout path and `branch` column for `ENG-7-add-widget.md` with `branchPrefix` `eng`.

## Scope 13 batch-level id rule

Consistent. Scope 13 says a batch-level item carries the row's task id (one-row batches only, decision (i)) and a reader accepts `<first id>-<last id>`. ENG-153 Scope 2 says every handoff line of its stage carries the row's task id, and ENG-155 and its `list` criterion accept both forms. No conflict.

## Other checks

- Items 2, 11: the ticket only adds new files. No existing test enumerates `scripts/`; `test_allow_coverage.py` scans prompt text for `${CLAUDE_PLUGIN_ROOT}/scripts/` calls, and nothing calls `run-pass.py` until ENG-154, which adds its allow rule. No stale doc.
- Item 17: the deviations from manage.md (opus on non-text rework, chore-budget count, acceptance-test not skipped after a text-only rework) all run the driver more conservatively and each states its basis. They are not exception clauses against a prompt-stated rule that a reader could miss.
- Item 16: hotspots all have failing-test criteria (lint after Rework with row status and count, BLOCKER and implementer handoffs, tip mismatch, cap and threshold, criterion edits, concurrent graph writes, commit coverage, exception before and after the first change, lock release and renewal, usage limit, timeout kill).
- Items 9, 12, 15: On merge `none` is right (allow rule is ENG-154's); stdlib-only hand readers are covered by the PROJECT.md Decisions line; the unverified-assumptions list covers the claude, gh and usage-limit behavior the stubs fake.

## Notes (non-blocking)

- Scope 4: say the QUESTIONS.md read is `PROJECT_DIR/QUESTIONS.md` and that a missing file or failing `board.py` follows the "failing read is exit 10" rule (next.sh swallows the failure).
- Stage 3 as two groups (reviews, then acceptance-tests) versus per row is unpinned; fine unless a parallel-limit test depends on it.
- The `tested, awaiting Batch gate` handoff line is removed by ENG-153; accepted as sequenced.
