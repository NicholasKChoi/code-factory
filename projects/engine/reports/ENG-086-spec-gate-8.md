# ENG-086 spec gate 8

Base: origin/main 1d2460b (manage.md Batch gate / Stale PR body / Auto-merge / Final summary, agents/tech-lead.md step 3, scripts/next.sh, tests/acceptance/test_manage_next_calls.py read).

**Verdict: READY**

Spec gate 6's one gap (no check point read the PR for an `unsaved` line, so `merged`/`closed` could not be reached) is closed by re-spec 2: the `gh pr view <n> --json state` read at every check point (Batch gate entry included, file or not), the read-only Final summary sweep, a `## Batch gate` required-text row, a scenario criterion, and the failed-call criterion now names the `TECH_LEAD_REQUIRED` row.

## Checks

- Grounded: quoted texts ("Its first line is", "next free number (never overwrite", "The file, not a run-log line, is the record", "Tech-lead saves one when a body rewrite fails") match the base. Stale PR body is a paragraph under `## Batch gate`, so the section-keyed rows work. The Final summary step 2 sweep is read-only today, matching Scope.
- `next.sh report pr-<n> stale-body` is a valid call (id without `/`, agent lowercase letters and `-`). The counter regex means `pr-12-stale-body-k.md` does not count for id `pr-1`. The `drive-loop.sh` glob `pr-*-stale-body-*.md` and `test_drive_loop.py` fixtures are unaffected.
- No existing test or doc depends on "next free number" or "Its first line" (grep of tests, scripts, references, docs, README). Only `agents/tech-lead.md` states `<k>` as tech-lead-picked.
- Auto-merge's existing "no `needs-you:` line is open" condition blocks the PR; `gate` is the right decline class.
- Invariants named match INVARIANTS.md. Risk `standard` is right (no criticalPaths symbol, prose plus test rows). No open questions, no migration or state-format change, On merge `none` is correct.
- The criteria hold in the end state; the "no sentence says ... always leaves a file" and `<k>` criteria are doc-wording searches, which is allowed. No throwaway overlap.

## Notes

- Row for the sweep skipping `unsaved` lines and the state-read row should each use text distinct from the other rows so the moved-text test fails exactly one row.
- Owner-answer closure (`replaced by owner`) relies on the manager noticing the message or board answer, the same route as other owner-answer closures.
