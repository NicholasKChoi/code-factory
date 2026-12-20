# ENG-246 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-246-state-py-shared-state-reader.md`
Branch to use: `eng-246-state-py-shared-state-reader`; base `main`.

Summary: "Add scripts/state.py, one reader of the graph, checkpoint, and run logs". Type Feature (not Chore: `allow.sh --print` gains seven owner-visible rules), Component scripts, Milestone M6 (M6.2, M6.5), Risk standard, no dependencies, about 130 logic lines. Scope: new import-only `scripts/state.py` per the design contract (`graph`, `deps`, `checkpoint`, `recorded_head`, `update_checkpoint`, `run_logs`, `StateError`); switch `scripts/next.py` and `scripts/refresh.py` to it with no behavior change; add the seven base-group allow rules (not `automerge.py`). Nine criteria: one per state function, `next.py` and `merge.sh refresh` unchanged, and the allow rules.

Choices that are not in the design and that I made explicit in Scope:
- DQ1 default applied: `next.py` keeps reading malformed JSON as empty. A JSON non-object still fails in both `next.py` and `refresh.py`, so `state.checkpoint` also raises `StateError` for a non-object root. The design says only "malformed JSON".
- `state.graph` keeps `next.py`'s rule: the first id-headed table, and rows with a non-empty id. A missing file gives `([], [])`.
- `refresh.py` keeps its own `openPRs` shape checks and its `graph.sh`-based `graph_row`.
- No migration (no state format change).

Diagrams: none (single-component).

Open questions: none.

Overlap: lint warns `sibling-overlap` with ENG-249 on `scripts/next.py` and `test_allow_coverage.py`. It stands. ENG-249 is a prose-only ticket that points to `next.py`'s docstring and does not edit `next.py` code. It only requires `test_allow_coverage.py` to pass and edits no test. This ticket edits `next.py` code and the docstring stays true. No dependency is needed.

Checks: `ticket-lint.py --graph --spec` exits 0 with only that warning. Self-check items 1 to 17 not run (standard risk, spec-gate runs them). The test, doc, and rule searches found no test pinning the allow rule count except `test_allow.py`'s `> 30` bounds, and no doc listing the base-group rules.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-246-state-py-shared-state-reader.md
risk: standard
questions: 0
