# ENG-252 spec-gate report 14

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-252-merge-qualify-open-automerge-py.md (risk high, re-spec 3), read against origin/main.

## Checks

Lint (`ticket-lint.py`): no errors. Warnings are the sibling-overlap warnings with ENG-251 and ENG-257 and the review-only warnings on criteria 91 and 92. Earlier gates accepted these. The overlap is on shared hub files, or on files this ticket only reads (`ARCHIVE.md`, which ENG-257 writes through `graph.sh archive`). The two review-only criteria cover prompt and doc text that no test can run, so they may stay reviewer-confirmed.

Spot-checked at origin/main:
- `state.graph`, `state.deps`, `state.recorded_head`, and `state.StateError` exist as the ticket states.
- `next.max_merge_risk` exists. It raises `Failure` on an unknown value and returns None for an empty one.
- `stale-body.sh check` exits 3 when an item is left and prints `open #<n> stale-body` and `open #<n> unsaved`.
- `checks-evidence.sh` prints `qualified at <sha>` and `no current head`.
- `graph.sh archive` copies the header into `ARCHIVE.md`, so the `state.graph` row rule applies to it.
- The `declines.py` helpers `latest`, `prints`, `carried_head`, and `CLASSES` exist.
- `merge.sh` has no `qualify` or `open` yet. The ticket marks them new.

Items:
- Grounded scope, testable criteria, open questions, invariants, contracts, size, diagrams, decisions, and On merge `none` hold.
- Risk `high` is right: it is the merge gate and the head-pin decision.
- Hotspots each have a failing test: exit order, class order, pin source, repeat rule, detail-drop, `open`'s integrated test including archive, and no `gh pr ready` or `gh pr merge`.
- Docs: the `merge.sh` header, manage.md Auto-merge, the Stale PR body bullet, and the guide `PR` row are in Scope. A grep for `stale-body.sh check` and Auto-merge's labels finds no other stale statement outside ENG-256's Scope.
- Rule exceptions: none added.
- Unverified assumptions lists the happy-path reliances.
- No throwaway work: ENG-256 replaces prose this ticket does not touch.
- The re-spec 3 archive rule is specified (parser, missing file, unreadable file, only `integrated` counts), is placed in the header and docstring, and has a criterion with all four cases.

## Notes

- `stale-body.sh check` is called with no subprocess timeout. The implementer may add one.
- The final summary prose that ENG-256 replaces with `merge.sh open` stays true, since an archived row is still a task row.

## Verdict

verdict: READY
