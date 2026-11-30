# Discovery: standalone, 2026-11-29 (run 3)

Window: after SHA 87de9799 to origin/main 0c5015f. Watermarks in: ci=46314153609, issue=262, alerts=none.

## Checked
- Issues: `discovery.sh uncovered ... 262` exited 0 and printed 263. Read #263.
- CI on main (last 30 runs): no failed run. Four newest runs (0c5015f, 3f356b4, 0a923ec, 7981663) were still in progress with no conclusion; the `ci` watermark stays at the highest completed run, 46327247482, so they are rechecked next run.
- Dependencies: not run this pass (no dependency alerts on record; alerts watermark unchanged).
- New debt: no added TODO/FIXME/HACK/XXX lines in the window.
- Lint drift: not run (no scratch checkout made); no new lint signal from CI.

## Items

### 1. GitHub issue #263: ticket-lint `review-only` exception is read too widely; data in a source file is runnable
- Pipeline: standalone chore. Priority: medium. Confidence: high.
- Evidence: `scripts/ticket-lint.py` lines 36-40 and 342-344 say a criterion over "a prompt, a doc, a prose-only Bug's prose" may keep its review-checked form. The issue shows SCH-053 and SCH-054 writers read that as covering "a list covers a real-world set", and spec-gate bounced both. `agents/ticket.md` lines 142 and 181-183 carry the same "text no test can run" wording and have no sentence on data. The issue gives the exact edit: append a sentence to the lint message and to `agents/ticket.md` Write, and add that a completeness criterion fixes set size and boundary cases in Scope.
- Why it matters: it would have saved one re-spec and one spec-gate run per occurrence.

## Not work
None.

## Watermarks
alerts=none
ci=46327247482
issue=263
