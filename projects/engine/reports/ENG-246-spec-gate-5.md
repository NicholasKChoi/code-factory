# ENG-246 spec-gate report (5)

Read at origin/main. ticket-lint: 0 errors, 5 sibling-overlap warnings (ENG-248, ENG-249), judged below.

## Notes

- Sibling-overlap: ENG-248 and ENG-249 are prose-pointer tickets. ENG-246 names `bot/board.py`, `driver-handoff.py` and `test_allow_coverage.py` only as no-edit context. Its one shared code file is `scripts/next.py`, and ENG-249 does not change it in code. They can run in parallel.
- The spec-gate-3 gap is closed. Scope `graph` and criterion 1 now match today's `next.py` `graph_rows` rule. That rule is `mdtable.rows(text, {"id"})` in strict mode, which raises on a malformed row in any id-headed table, plus a filter on a non-empty id and `list(r) == cols`. Rows of a different-header table are dropped and rows of a same-header table are kept. `first=True` is ruled out.
- `next.py` uses `state` as a local name in `read_state` and as a parameter of `read_graph`. A plain `import state` is shadowed there, so the implementer should import it under an alias.
- `next.py` consumers index rows as lists. `state.graph` returns dicts, so `graph_rows` stays a thin adapter.
- A missing checkpoint now reads as `{"openPRs": {}}` through `state.checkpoint`, where `next.py` read `{}`. `state.open_prs` is falsy either way, so behavior is the same.
- Checked, no gap:
  - The quoted `refresh.py` `write_head` rule (temp file, chmod to the target's mode or 0o644, `os.replace`, unlink on failure) and the `read_state` Failure message match the code.
  - `mkstemp` gives unique temp names, so a stale temp cannot block a write.
  - The current allow rules and the seven new names do not collide with `bot/` modules (`board`, `discord_transport`, `fake`, `intake`, `run`, `slash`, `sync`).
  - Risk `standard` is right: no `criticalPaths` symbol is touched.
  - Unverified assumptions, On merge, Diagrams, Contracts (matching `design/M6.md`) and Docs need no change.

## Verdict
verdict: READY
