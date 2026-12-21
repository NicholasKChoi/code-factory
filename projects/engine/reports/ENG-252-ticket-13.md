# ENG-252 ticket report 13 (re-spec 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-252-merge-qualify-open-automerge-py.md

## Summary

ENG-252 (scripts, high, ~310 business LOC, depends on ENG-246, which is integrated): the new `scripts/automerge.py`, run as `merge.sh qualify` and `merge.sh open`, makes the Auto-merge qualification decision and lists open decline lines. Re-spec 3 folds in the one gap from spec-gate 12 and tech-lead 3. The `integrated` test in `merge.sh open` read only `TASK-GRAPH.md` rows (`state.graph`). `scripts/graph.sh archive` moves retired rows to `ARCHIVE.md` beside the graph, so a merged PR whose row was archived was listed as an open decline.

What changed:
- The `open` paragraph in Scope (the Final summary rule wording) now says a task row means a row in `TASK-GRAPH.md` or `ARCHIVE.md`.
- A new `(respec 3)` Scope bullet sets out how `ARCHIVE.md` is read:
  - It uses the same `mdtable` parser and row rule as `state.graph`.
  - A missing file gives no rows. An unreadable file is exit 2 with a stderr message naming the file.
  - Only an `integrated` archived row counts.
  - The read lives in `automerge.py`; `state.py` is unchanged.
  - The `stack` check in `qualify` still reads only the graph, since an archived dependency has no graph row and is ignored.
  - The `merge.sh` header (its `open` entry and exit 2 list) and the `automerge.py` docstring must state the rule.
- A new `(respec 3)` criterion covers four cases:
  - an archived `integrated` row with pr 14 and a decline line for #14: exit 0, no `open #14`;
  - an archived row that is not `integrated`: #14 is listed;
  - no `ARCHIVE.md`: listed, exit 0;
  - an unreadable `ARCHIVE.md`: exit 2, nothing on stdout.

  The test fails if `open` reads only `TASK-GRAPH.md`, or if it counts an archived row that is not integrated. At the base, `merge.sh open` does not exist, so the case fails there.
- The diagram gains an `ARCHIVE.md` edge, and the LOC estimate goes from 300 to 310.
- I appended `## Re-spec 3 - 2026-12-20`.

Non-blocking gate note: `stale-body.sh check` has no subprocess timeout in `automerge.py`. I left it out of the ticket; the gate says the implementer may add one and the ticket need not dictate it.

Branch work at 724780bb still stands except `open_declines`, the `open` paragraph of the `automerge.py` docstring, the `open` and exit 2 lines of the `merge.sh` header, and the new `OpenTest` cases.

Searches:
- `ARCHIVE` across `scripts/`, `commands/`, `agents/`, `references/`, `docs/`, `README.md`, and `tests/` at origin/main.
  - `decided.sh` `milestone_of` already reads both files the same way, which this ticket follows.
  - No existing test pins `open`'s graph-only read. The branch `OpenTest` cases keep their assertions.
- The Final summary not-open prose in `commands/manage.md` ("its task row is `integrated`") belongs to ENG-256, which replaces it with the `merge.sh open` call. It stays true because an archived row is still a task row, so I made no edit there.

Diagrams: the component flowchart, updated with an `ARCHIVE.md` edge.

Open questions: none.

## Lint

I ran `ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>`. It printed no errors. These warnings stand:
- sibling-overlap with ENG-251 (`checkpoint.json`, `commands/manage.md`, `docs/guide.md`, `scripts/babysit-start.sh`, `state.py`, `test_allow_coverage.py`) and with ENG-257 (`TASK-GRAPH.md`, `checkpoint.json`, `commands/manage.md`, `scripts/declines.py`, `scripts/merge.sh`). Spec-gates 4, 6 and 12 accepted these: they are shared hub files or files this ticket only reads, and they are in different manage.md sections.
- New this time: the ENG-257 overlap on `ARCHIVE.md`. ENG-257 writes `ARCHIVE.md` through `graph.sh archive`, and this ticket only reads it, so they touch no common code. ENG-257's archiving of integrated rows on a base move is the reason this read is needed.
- review-only on the two prose criteria (manage.md citations; the Stale PR body bullet and guide row). They cover prompt and doc text that no test can run.

Overlap: none beyond the above. No checkout or scratch was created.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-252-merge-qualify-open-automerge-py.md
risk: high
questions: 0
