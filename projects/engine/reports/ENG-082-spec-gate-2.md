# ENG-082 spec gate (2)

**Verdict: READY**

## Gaps

none

## Checks run (read at origin/main)

- Grounded scope: `scripts/graph.sh` set path, usage header, `commands/manage.md` "Rework in place" step 2 and "Re-spec route" last sentence ("on READY, set `rework`"), `tests/acceptance/test_graph.py`, and `CHANGELOG.md` all exist. The ticket column holds `tickets/<file>.md`, relative to the graph's directory, as the ticket says.
- Existing tests: `git grep rework tests/acceptance` finds only `test_checkout.py` rows added with `add` (never guarded). `test_graph.py` has no `rework` use. Nothing depends on the change.
- No caller sets `status=rework` through `graph.sh` in scripts or agents; only manage.md prose does.
- The heading formats match `ticket-lint.py` (`REWORK_RE`, `RESPEC_RE`). The implementer ticks the boxes on a corrective pass (implementer.md step 1), so the "unticked means unhandled" rule has a source.
- Invariants: "Merging stays gated" is adjacent (`scripts/**`) and the change adds no gh call. "Rules agree across agents" is not contradicted (implementer ticking, manage.md order).
- Risk: `scripts/graph.sh` is not in `criticalPaths`; `standard` holds. About 40 LOC, under the size limit. Milestone `none` needs no design decision (Open questions: none).
- Input validation: no new trust-boundary input. Unverified assumptions: none is right, since no external service is involved.
- Throwaway work: ENG-083 touches `ticket-lint.py` only; no overlap.

## Notes (non-blocking)

- The babysit path (manage.md ~line 1363) says "append a `## Rework`" with no number or date. The guard's heading match is `## Rework ` followed by more text, so a bare `## Rework` would be refused. The implementer should match the heading as `^## Rework( |$)` or the manage.md babysit sentence should say `## Rework N - <date> (babysit)`. The lint would flag the bare form anyway, so the second option is cleaner.
- Define "unticked" as the same pattern `ticket-lint.py` uses for checklist items (`\s*- \[ \]`, indentation allowed). The ticket writes only `- [ ]`.
- Headings inside fenced code blocks are not real sections. Cheap to ignore in the awk scan; a test is optional.
- The ticket's Source line names a discovery path; ticket files may carry such references, so this is fine.
