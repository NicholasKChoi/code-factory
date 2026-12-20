# ENG-246 spec-gate report (3)

Read at origin/main. ticket-lint: 0 errors, 5 sibling-overlap warnings (ENG-248, ENG-249). Judged below.

## Notes

- Sibling-overlap: ENG-248 and ENG-249 are prose pointer tickets (`commands/manage.md` and docs). ENG-246 names `bot/board.py`, `driver-handoff.py` and `test_allow_coverage.py` only as no-edit context, and it edits the code of `scripts/next.py`. The sets do not collide, so they can run in parallel.
- `scripts/next.py` uses `state` as a local name: `read_state` assigns `state = State(...)` and `read_graph(state, ...)` takes it as a parameter. A plain `import state` is shadowed in both. The implementer should import it under an alias.
- `next.py` consumers (`merge_candidates`, `read_graph`) index rows as lists. `state.graph` returns dicts, so `next.py`'s `graph_rows` stays as a thin adapter that turns them back into lists. This is consistent with "keep their results".
- A missing checkpoint now gives `{"openPRs": {}}` instead of `{}`. The only consumer, `if s.open_prs:`, is falsy for both, so behavior is the same.
- Criterion 10 says no `scripts/automerge.py` equals a `bot/*.py` module name, but that file does not exist yet. The test can only cover the allow rules and `state.py`. Harmless; the collision check over rule basenames is the real guard.
- The other items checked, with no gap found:
  - Every named file and function exists: `graph_rows`, `recorded_head`, `read_state`, `read_checkpoint`, `write_head`, `declines.HEX`, `mdtable.rows`. The quoted `refresh.py` messages and the `next.py` Failure message match the code.
  - The current `allow.sh` base rules do not collide with any `bot/` module name.
  - `test_allow.py` pins only `assertGreater(len(printed), 30)`, so the seven new rules break no existing assertion.
  - Risk `standard` is right: no `criticalPaths` symbol is touched.
  - Unverified assumptions, On merge, Diagrams and Decisions are fine.

## Spec gaps

- Acceptance criteria 1 and Scope `graph` - "rows of a second id-headed table are not returned" contradicts "the rule `next.py` `graph_rows` applies today" - Today `next.py` keeps the rows of every id-headed table whose header equals the first's (`list(r) == cols`). Its strict `mdtable.rows` call also raises on a malformed row in any id-headed table. An implementer using `first=True` would change both, and one copying today's rule would fail the criterion's test as worded - Reword criterion 1 so the dropped rows are those of an id-headed table with a different header, and state that a malformed row in any id-headed table still raises `TableError`. This matches "no behavior change" for `next.py`. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
