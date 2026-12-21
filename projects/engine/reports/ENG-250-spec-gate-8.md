# ENG-250 spec-gate report (8)

Base `origin/main`. ENG-246 and ENG-247 are both `integrated` in TASK-GRAPH, so I read them at main. `ticket-lint.py` printed only warnings: sibling-overlap (hub files; ENG-252 to ENG-255 touch other sections, accepted as in report 6), LOC 430 (the estimate says why it is one unit), and review-only on criteria 91 and 92 (prose docs, allowed).

Re-spec 3 closed both gaps of report 6:
- Criterion 88 covers the failed sync-record write (exit 2, empty stdout, zero `gh` calls, later `members` exit 2).
- Criterion 89 is the table-driven membership test: one row per path times its `leave` reason, the shared base-only line, and the base-only `<base>`.

I checked these:
- `scripts/state.py` at main has `graph`, `deps`, `checkpoint`, `recorded_head` and `update_checkpoint(project, fn)`, as the ticket uses them.
- Every quoted `commands/manage.md` sentence in the step 2 to 4 site list exists at main (matched across wrapped lines): "step 1 Risk", "step 1 decides update", "each `skip` member", "simplify: none", "fresh pre-call record", "never a base-only branch", "skipped in step 1", "is not synced here", "contains any base-only", and "the step 1 `tech-lead:`".
- `tests/acceptance/fixture.py` has `add_row` and a fixed-stdout `stub_gh`, so the ticket's test-local recording `gh` stub is needed. `tests/acceptance/test_lock.py` exists as the exemplar.
- `scripts/allow.sh` already mentions `batch.py`, which agrees with the ticket leaving the rule to ENG-246.
- Risk `high` is right: the own-commit check and a push decision are hotspots. Each has a test criterion (85, 86, 88, 93). The two prose-only hand-offs state why no test sees them and what bounds a slip, which I accept under item 16.
- No open questions, and the Diagrams section is present. On merge is `;`-separated items. Unverified assumptions list the `gh` and `git` behavior the tests rely on.
- No rule exception clause is added.

## Notes

- Unverified assumptions could also name that `checkout.sh task` fetches `origin/<branch>` before `members` reads it. The tests simulate it by moving refs, so it is non-blocking.
- Criterion 82 is tagged `(respec 1)` and refers to "the design's sample". Its stdout is asserted exactly, so the implementer should take the sample from `design/M6.md`, not guess it.

## Verdict

verdict: READY
